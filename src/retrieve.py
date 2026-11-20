"""Retrieval. Swappable by design so you can measure each stage's contribution.

Build order matters: get BM25 working and evaluated first, then add vectors
and measure the delta. A hybrid you never compared against a baseline is a
hybrid you cannot justify.
"""
from typing import Protocol
import numpy as np
from rank_bm25 import BM25Okapi
from .chunks import Chunk


class Retriever(Protocol):
    def search(self, query: str, k: int) -> list[tuple[Chunk, float]]: ...


def tokenize(text: str) -> list[str]:
    """TODO: lowercase, strip punctuation, split. Do NOT stem aggressively --
    technical terms are precisely what you must not mangle."""
    return text.lower().split()


class BM25Retriever:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.bm25 = BM25Okapi([tokenize(c.text) for c in chunks])

    def search(self, query: str, k: int) -> list[tuple[Chunk, float]]:
        scores = self.bm25.get_scores(tokenize(query))
        top = np.argsort(scores)[::-1][:k]
        return [(self.chunks[i], float(scores[i])) for i in top]


# Models name their prompts differently in their own config; map to our two kinds.
_PROMPT_ALIASES = {
    "query": ("query", "queries", "search_query"),
    "document": ("document", "documents", "passage", "passages", "corpus", "search_document"),
}


def _normalize_prompts(raw: dict) -> dict:
    out = {}
    for kind, names in _PROMPT_ALIASES.items():
        for n in names:
            if raw.get(n):
                out[kind] = raw[n]
                break
    return out


def resolve_prompts(model_prompts: dict | None, model_name: str) -> tuple[dict, str]:
    """Pick the query/document prefixes. Returns (prompts, source).

    Order: EMBED_PREFIXES_OFF -> nothing; model's own NON-EMPTY prompts;
    config.EMBED_PREFIXES; else no prefix. "Non-empty" matters: bge-small
    ships {'query': '', 'document': ''}, so a plain `model.prompts or ...`
    would pick the empty strings and silently drop the query prefix.
    """
    import config
    if config.EMBED_PREFIXES_OFF:
        return {}, "off (EMBED_PREFIXES_OFF=1)"
    own = _normalize_prompts(model_prompts or {})
    if own:
        return own, "model config"
    if model_name in config.EMBED_PREFIXES:
        return _normalize_prompts(config.EMBED_PREFIXES[model_name]), "config.EMBED_PREFIXES"
    return {}, "none (unknown model, no prefixes)"


class VectorRetriever:
    def __init__(self, chunks: list[Chunk], model_name: str = None):
        import config
        from sentence_transformers import SentenceTransformer
        self.model_name = model_name or config.EMBED_MODEL
        self.model = SentenceTransformer(self.model_name)
        self.prompts, self.prompt_source = resolve_prompts(self.model.prompts, self.model_name)
        self.chunks = chunks
        self.matrix = self._load_or_encode(chunks, config.INDEX_DIR)

    def _encode(self, texts: list[str], kind: str, progress: bool = False) -> np.ndarray:
        p = self.prompts.get(kind, "")
        return self.model.encode([p + t for t in texts], normalize_embeddings=True,
                                 batch_size=32, show_progress_bar=progress)

    def cache_key(self, chunks: list[Chunk]) -> str:
        """Vectors depend on model, prefixes AND chunk contents. Hashing the
        texts (not just the count) also catches re-chunking that happens to
        keep the same number of chunks."""
        import hashlib, json
        h = hashlib.sha1()
        h.update(self.model_name.encode())
        h.update(json.dumps(self.prompts, sort_keys=True).encode())
        for c in chunks:
            h.update(c.text.encode("utf-8"))
            h.update(b"\0")
        return h.hexdigest()[:10]

    def _load_or_encode(self, chunks: list[Chunk], cache_dir) -> np.ndarray:
        self.cache_path = cache_dir / f"vectors_{self.cache_key(chunks)}.npy"
        if self.cache_path.exists():
            m = np.load(self.cache_path)
            if m.shape[0] == len(chunks):
                return m
        m = self._encode([c.text for c in chunks], "document", progress=True)
        np.save(self.cache_path, m)
        return m

    def search(self, query: str, k: int) -> list[tuple[Chunk, float]]:
        q = self._encode([query], "query")[0]
        scores = self.matrix @ q          # cosine, since both are normalized
        top = np.argsort(scores)[::-1][:k]
        return [(self.chunks[i], float(scores[i])) for i in top]


FUSIONS = ("rrf", "minmax")


class HybridRetriever:
    """Fuse BM25 and vector rankings.

    BM25 scores are unbounded, cosine is [-1,1] -- they cannot be added
    directly. Two ways around it, picked by `fusion`:

    - "rrf": Reciprocal Rank Fusion, score = w/(c + rank_bm25) + (1-w)/(c + rank_vec).
      Uses ranks only, so scale never matters. Loses how FAR ahead a chunk was.
    - "minmax": scale each list's scores to [0,1], then w*bm25 + (1-w)*vec.
      Keeps the size of a lead (e.g. an exact rare-name BM25 match), but one
      outlier score squashes the rest of that list.

    A chunk missing from one list gets 0 from that side.
    Each retriever returns k*3 candidates before fusing; fusing two lists
    already cut to k would lose recall.
    """

    def __init__(self, bm25: BM25Retriever, vector: VectorRetriever,
                 bm25_weight: float, fusion: str = "rrf", rrf_c: int = 60):
        if fusion not in FUSIONS:
            raise ValueError(f"unknown fusion {fusion!r}; choose from {list(FUSIONS)}")
        if not 0 <= bm25_weight <= 1:
            raise ValueError(f"bm25_weight must be in [0, 1], got {bm25_weight}")
        self.bm25, self.vector = bm25, vector
        self.w, self.fusion, self.c = bm25_weight, fusion, rrf_c
        self.n_chunks = len(bm25.chunks)

    def describe(self) -> str:
        c = f", c={self.c}" if self.fusion == "rrf" else ""
        return f"fusion {self.fusion}, bm25_weight={self.w}{c}, pool=k*3 per retriever"

    def search(self, query: str, k: int) -> list[tuple[Chunk, float]]:
        pool = min(k * 3, self.n_chunks)
        lists = [(self.w, self.bm25.search(query, pool)),
                 (1 - self.w, self.vector.search(query, pool))]

        fused: dict[str, float] = {}
        by_id: dict[str, Chunk] = {}
        for weight, hits in lists:
            for c, part in zip((c for c, _ in hits), self._parts(hits)):
                by_id[c.id] = c
                fused[c.id] = fused.get(c.id, 0.0) + weight * part

        top = sorted(fused, key=fused.get, reverse=True)[:k]
        return [(by_id[i], fused[i]) for i in top]

    def _parts(self, hits: list[tuple[Chunk, float]]) -> list[float]:
        """Each hit's contribution before weighting, in hit order."""
        if self.fusion == "rrf":
            return [1 / (self.c + r) for r in range(1, len(hits) + 1)]
        scores = [s for _, s in hits]
        lo, hi = min(scores, default=0.0), max(scores, default=0.0)
        if hi == lo:               # all tied (e.g. no query term in any chunk)
            return [0.0] * len(hits)
        return [(s - lo) / (hi - lo) for s in scores]


RETRIEVERS = ("bm25", "vector", "hybrid")


def get_retriever(name: str, chunks: list[Chunk]) -> Retriever:
    """Build a retriever by name. Mirrors llm.get_llm so evals can swap stages."""
    if name == "bm25":
        return BM25Retriever(chunks)
    if name == "vector":
        return VectorRetriever(chunks)
    if name == "hybrid":
        import config
        return HybridRetriever(BM25Retriever(chunks), VectorRetriever(chunks),
                               config.BM25_WEIGHT, config.HYBRID_FUSION, config.RRF_C)
    raise ValueError(f"unknown retriever {name!r}; choose from {list(RETRIEVERS)}")
