"""Central config. Everything tunable lives here, not scattered in the code."""
import os
from pathlib import Path

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
INDEX_DIR = ROOT / "index"

# --- retrieval ---
TOP_K = 3              # chunks passed to the LLM

# --- hybrid (HybridRetriever) ---
# All three can be overridden by env vars, so eval runs need no code edits.
# Defaults = best of 5 pre-chosen configs on My_words.pdf (see evals/baselines.md):
# min-max w=0.5 gave recall@3 0.64 vs 0.55-0.61 for the others.
HYBRID_FUSION = os.getenv("HYBRID_FUSION", "minmax")     # "rrf" | "minmax"
# Weight on BM25 in both fusions; vector gets 1 - BM25_WEIGHT. 0.5 = plain RRF.
BM25_WEIGHT = float(os.getenv("BM25_WEIGHT", "0.5"))
# RRF constant: score = w/(c + rank). Larger c flattens rank differences;
# 60 is the usual value, but with ~170 chunks a smaller c may suit better.
RRF_C = int(os.getenv("RRF_C", "60"))
CHUNK_TARGET_TOKENS = 150

# --- embeddings (VectorRetriever) ---
EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5")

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
EMBED_PREFIXES_OFF = os.getenv("EMBED_PREFIXES_OFF", "") == "1"

# --- evals ---
# Page fallback (expect_pages) only switches on when the corpus has MORE pages
# than this. On a short document most chunks sit on an "expected" page, so a
# page match says nothing about whether the chunk holds the answer.
PAGE_AMOUNT_TRIGGER_PAGE_HIT = 50

# --- generation ---
LLM_BACKEND = os.getenv("LLM_BACKEND", "ollama")   # "ollama" | "claude" | "openai"

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:1.5b")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")

CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")   # key: ANTHROPIC_API_KEY

# Any OpenAI-compatible endpoint: OpenAI, vLLM, LM Studio, DeepSeek, OpenRouter...
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL")   # None -> official OpenAI API
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
