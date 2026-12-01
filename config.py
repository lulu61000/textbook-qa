import os
from pathlib import Path


# ============================================================================
# Shared paths  (read by: all three steps)
# ============================================================================
ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"     # source PDFs
INDEX_DIR = ROOT / "index"   # chunks.jsonl + cached vectors; one index at a time


# ============================================================================
# 1. build_index  --  PDF -> index/chunks.jsonl
#    Settings here are FROZEN into chunks.jsonl when the index is built.
#    Changing them later does nothing until you rebuild the index.
# ============================================================================

# Which PDF the index is built from. build_index's positional argument
# overrides it. Read by: build_index, run_eval (record), app (via chunks_file).
SOURCE_PDF = DATA_DIR / "My_words.pdf"

# Chunk size in WORDS (~1.3 tokens each). Sentences on a page are packed into
# one chunk until it reaches this many words; a chunk never crosses a page,
# so citations stay exact. 0 = one sentence per chunk.
# build_index/run_eval/app --chunk-words overrides it.
# Default 40 = best value per word of context among 0/40/80 on My_words.pdf:
# vector recall@3 0.58 -> 0.76 at 170 words in the top 3; 80 words adds one
# question for ~2x the text (see evals/baselines.md).
CHUNK_TARGET_WORDS = 40

# Sentences shared by neighbouring chunks, so a fact spanning a boundary is
# whole in at least one of them. --overlap overrides it.
CHUNK_OVERLAP = 1


def chunks_file() -> Path:
    """The index file for the CURRENT settings, e.g. index/My_words__w40_o1.jsonl.

    Every build-time setting that changes chunk contents is in the name, so
    each command derives the same name from config: an eval whose settings
    don't match any built index fails with "file not found" instead of
    silently reading the wrong one. Indexes for different settings coexist.
    Read at call time (not import time) so CLI overrides take effect.
    """
    return INDEX_DIR / f"{Path(SOURCE_PDF).stem}__w{CHUNK_TARGET_WORDS}_o{CHUNK_OVERLAP}.jsonl"


def add_index_args(parser) -> None:
    """CLI flags shared by build_index, run_eval and app: they only change config."""
    parser.add_argument("--pdf", help=f"override SOURCE_PDF ({Path(SOURCE_PDF).name})")
    parser.add_argument("--chunk-words", type=int, help=f"override CHUNK_TARGET_WORDS ({CHUNK_TARGET_WORDS})")
    parser.add_argument("--overlap", type=int, help=f"override CHUNK_OVERLAP ({CHUNK_OVERLAP})")


def apply_index_args(args) -> None:
    global SOURCE_PDF, CHUNK_TARGET_WORDS, CHUNK_OVERLAP
    if args.pdf:
        SOURCE_PDF = Path(args.pdf)
    if args.chunk_words is not None:
        CHUNK_TARGET_WORDS = args.chunk_words
    if args.overlap is not None:
        CHUNK_OVERLAP = args.overlap


# ============================================================================
# 2. run_eval  --  retrieval, evaluation, and (end-to-end mode) generation
# ============================================================================

# --- 2a. Retrieval  (read by: run_eval, app) ---------------------------------

# Chunks handed to the LLM; also the main cutoff for recall@k in evals.
TOP_K = 3

# Vector retriever (also used inside hybrid).
EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5")      # (env)

# Asymmetric retrieval: short questions vs long statements. These models were
# trained with a prefix telling them "this is a query, place it where its
# answer would be". Forgetting it costs points silently -- no error.
# Used only when the model's own config declares no non-empty prompts
# (bge-small-en-v1.5 ships {'query': '', 'document': ''}, i.e. empty).
EMBED_PREFIXES = {
    "BAAI/bge-small-en-v1.5": {"query": "Represent this sentence for searching relevant passages: ", "document": ""},
    "BAAI/bge-base-en-v1.5":  {"query": "Represent this sentence for searching relevant passages: ", "document": ""},
    "BAAI/bge-m3":            {"query": "", "document": ""},      # m3 needs no prefix
    "intfloat/e5-base-v2":    {"query": "query: ", "document": "passage: "},
}

# EMBED_PREFIXES_OFF=1 drops all prefixes, to measure what they are worth.
EMBED_PREFIXES_OFF = os.getenv("EMBED_PREFIXES_OFF", "") == "1"      # (env)

# Hybrid retriever: fuse BM25 and vector rankings.
# Defaults = best of 5 pre-chosen configs on My_words.pdf (see evals/baselines.md):
# min-max w=0.5 gave recall@3 0.64 vs 0.55-0.61 for the others. That lead
# shrank after the chunking fix (0.55), so treat it as provisional.
HYBRID_FUSION = os.getenv("HYBRID_FUSION", "minmax")                 # (env) "rrf" | "minmax"
# Weight on BM25 in both fusions; vector gets 1 - BM25_WEIGHT. 0.5 = plain RRF.
BM25_WEIGHT = float(os.getenv("BM25_WEIGHT", "0.5"))                 # (env)
# RRF constant: score = w/(c + rank). Larger c flattens rank differences;
# 60 is the usual value, but with ~170 chunks a smaller c may suit better.
RRF_C = int(os.getenv("RRF_C", "60"))                                # (env)

# --- 2b. Evaluation only  (read by: run_eval) --------------------------------

# Page fallback (expect_pages) only switches on when the corpus has MORE pages
# than this. On a short document most chunks sit on an "expected" page, so a
# page match says nothing about whether the chunk holds the answer.
PAGE_AMOUNT_TRIGGER_PAGE_HIT = 50

# --- 2c. Generation  (read by: run_eval end-to-end mode, app) ----------------

LLM_BACKEND = os.getenv("LLM_BACKEND", "ollama")                     # (env) "ollama" | "claude" | "openai"

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:1.5b")       # (env)
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")  # (env)

CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")        # (env) key: ANTHROPIC_API_KEY

# Any OpenAI-compatible endpoint: OpenAI, vLLM, LM Studio, DeepSeek, OpenRouter...
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL")                       # (env) None -> official OpenAI API
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")                         # (env)
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")              # (env)


# ============================================================================
# 3. app.py  --  Streamlit demo
#    Has no settings of its own: reuses INDEX_DIR, TOP_K (2a) and the
#    generation settings (2c).
#    NOTE: app.py hard-codes BM25Retriever, so EMBED_* and HYBRID_* above do
#    not reach the demo yet.
# ============================================================================
