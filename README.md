# Textbook QA

Ask questions about terms in a PDF textbook. Answers cite the page they came from.

## First Time Setup
# Asumming Linux
    uv venv --python 3.11 && source .venv/bin/activate
    uv pip install pymupdf rank-bm25 numpy openai streamlit
    ollama pull qwen2.5:7b-instruct

# Asumming Windows with python 3.11  
    rmdir /s /q .venv
    uv venv --python 3.11
    .venv\Scripts\activate
    uv pip install pymupdf rank-bm25 numpy openai streamlit

`sentence-transformers` and `anthropic` are only needed in phase 2.

## Test Before Use
    python -m evals.run_eval --retrieval-only     # check retriever if hit key words
    python -m evals.llm_test                      # llm running test

## Use

Three steps. All tunable settings live in [`config.py`](config.py), laid out
in this same order; command-line flags only override config values.

    python -m scripts.build_index        # 1. PDF -> index/My_words__w40_o1.jsonl
    python -m evals.run_eval             # 2. metrics
    streamlit run app.py                 # 3. demo

**1. Build the index** (`scripts/build_index.py`). Extracts the PDF page by
page, splits it into sentences, packs sentences into chunks of about
`CHUNK_TARGET_WORDS` words (never across a page) with `CHUNK_OVERLAP`
sentences shared between neighbours, and writes them to `index/`. These
settings are frozen into the index, so the file name carries them:
`<pdf>__w<words>_o<overlap>.jsonl`. Indexes for different settings sit side
by side; building the same settings again overwrites that one file.

**2. Evaluate** (`evals/run_eval.py`). Scores retrieval (`--retrieval-only`)
or the whole pipeline (retrieve, then ask the LLM) against
`evals/golden.jsonl`. It derives the index name from config the same way, so
it can only read an index built with matching settings; if none exists it
stops and prints the build command.

**3. Demo** (`app.py`). A Streamlit page: ask a question, get an answer with
cited pages and the source chunks. Uses the config defaults (no flags).
Note: it still hard-codes the BM25 retriever.

Flags shared by steps 1 and 2, each overriding one config value:

| Flag | Config value | Default |
|------|--------------|---------|
| `--pdf` (or build_index's positional arg) | `SOURCE_PDF` | `data/My_words.pdf` |
| `--chunk-words` | `CHUNK_TARGET_WORDS` (0 = one sentence per chunk) | 40 |
| `--overlap` | `CHUNK_OVERLAP` | 1 |

Example: build and score a 80-word index without touching config.

    python -m scripts.build_index --chunk-words 80 --overlap 1
    python -m evals.run_eval --retrieval-only --retriever vector --chunk-words 80 --overlap 1

Layout of `config.py`: shared paths, then **1. build_index** (source PDF,
chunk size, overlap, `chunks_file()`), **2. run_eval** (2a retrieval, also
read by the app; 2b evaluation only; 2c generation, also read by the app),
and **3. app.py** (no settings of its own). Settings marked `(env)` can also
be set as environment variables.

## Recording retrieval baselines

Every `--retrieval-only` run prints a per-type table and appends it to
[`evals/baselines.md`](evals/baselines.md), together with the date, source
PDF, index file and its hash, config (k, chunk size, overlap, tokenizer
hash) and git commit, so each number can be traced to what produced it.

    python -m evals.run_eval --retrieval-only --note "what changed"

| Flag | Default | Meaning |
|------|---------|---------|
| `--retriever` | `bm25` | `bm25` \| `vector` \| `hybrid` |
| `--k` | `TOP_K` (3) | main cutoff |
| `--k-wide` | 10 | second cutoff: recall@k low but recall@k-wide high = ranking problem; both low = recall problem |
| `--rank-depth` | 50 | how deep to search for the correct chunk's rank |
| `--note` | — | written into the record |
| `--no-record` | off | print only |
| `--pdf`, `--chunk-words`, `--overlap` | config | which index to score (see Use) |

Columns: recall@k, recall@k-wide, MRR, page-only count, words@k (total words
in the top k chunks, i.e. how much text the LLM gets), and every question's
rank. A question counts as found when the top-r chunks together contain all
its `expect_keywords`. If they don't (within the search depth), it falls back
to `expect_pages` (optional in `golden.jsonl`). Ranks read `N` = keyword match,
`Np` = page match only, `>50` = neither, `n/a` = no keywords or pages
(abstention). End-to-end runs use the same rule on the k chunks given to the
model, saved as `retrieval_match` in the results JSON.

The page fallback only switches on when the corpus has more pages than
`PAGE_AMOUNT_TRIGGER_PAGE_HIT` in `config.py` (default 50): on a short
document most chunks sit on an "expected" page, so a page match proves
nothing. Each run prints and records whether it was ON or OFF. When ON,
retrieval-only checks keywords across the whole depth before trying pages,
so it can still disagree with end-to-end on the same question.

### Vector retriever settings

- `EMBED_MODEL` (env, default `BAAI/bge-small-en-v1.5`): the embedding model.
- Query/document prefixes: taken from the model's own config if it declares
  non-empty ones, otherwise from `EMBED_PREFIXES` in `config.py`. bge needs
  `Represent this sentence for searching relevant passages: ` on queries;
  leaving it out lowers scores without any error.
- `EMBED_PREFIXES_OFF=1` (env) drops all prefixes, to measure what they're worth.
- Vectors are cached in `index/vectors_<key>.npy`; the key covers the model,
  the prefixes and the chunk texts, so changing any of them re-encodes.

### Hybrid retriever settings

BM25 scores are unbounded and cosine is in [-1, 1], so the two can't be added
directly. Each retriever returns k×3 candidates; they're merged by chunk id
(a chunk missing from one list gets 0 from that side), then re-sorted.

| Env var | Default | Meaning |
|---------|---------|---------|
| `HYBRID_FUSION` | `minmax` | `minmax`: scale each list's scores to [0, 1], then `w·bm25 + (1−w)·vector`. Keeps how far ahead a chunk is. `rrf`: `w/(c+rank_bm25) + (1−w)/(c+rank_vector)`, ranks only, no scale issues. |
| `BM25_WEIGHT` | `0.5` | `w` above; vector gets `1 − w` |
| `RRF_C` | `60` | `c` above (rrf only); smaller = bigger gap between neighbouring ranks |

PowerShell example: `$env:HYBRID_FUSION="rrf"; $env:RRF_C="10"; python -m evals.run_eval --retrieval-only --retriever hybrid`

## Choosing the LLM

Set via environment variables (read in `config.py`; no `.env` file is loaded).
`LLM_BACKEND` picks the backend, default `ollama`.

| Backend  | Variables (default)                                                                 |
|----------|-------------------------------------------------------------------------------------|
| `ollama` | `OLLAMA_MODEL` (`qwen2.5-coder:1.5b`), `OLLAMA_BASE_URL` (`http://localhost:11434/v1`) |
| `claude` | `CLAUDE_MODEL` (`claude-sonnet-5-5`), `ANTHROPIC_API_KEY` (required)                 |
| `openai` | `OPENAI_MODEL` (`gpt-4o-mini`), `OPENAI_BASE_URL` (unset = official OpenAI), `OPENAI_API_KEY` (required) |

- **model**: which model the server should run, e.g. `gpt-4o-mini`, `deepseek-chat`.
- **base URL**: where requests are sent. Point it at any OpenAI-compatible
  server (vLLM, LM Studio, DeepSeek, OpenRouter, a remote Ollama...).
- **API key**: proves who you are to that server and gets billed. Local servers
  that don't check it still need a non-empty string.

Linux / bash (one-off for a single command):

    LLM_BACKEND=openai OPENAI_BASE_URL=https://api.deepseek.com/v1 \
      OPENAI_API_KEY=<key> OPENAI_MODEL=deepseek-chat python -m evals.llm_test

Windows / PowerShell (lasts for the current window):

    $env:LLM_BACKEND="openai"; $env:OPENAI_BASE_URL="https://api.deepseek.com/v1"
    $env:OPENAI_API_KEY="<key>"; $env:OPENAI_MODEL="deepseek-chat"
    python -m evals.llm_test

Run `evals.run_eval` under each backend to compare models on the same golden
set; results are saved as `evals/results_<retriever>_<backend>_<model>.json`.
Pick the retriever with `--retriever bm25|vector|hybrid` (default `bm25`).

## Build order

1. Extraction + chunking, checked by hand on a few pages
2. BM25 retrieval, 30-50 golden questions, **record the baseline**
3. Prompt iteration, measured against that baseline
4. Vector retrieval -> hybrid, report the delta over BM25
5. Local 7B vs hosted model on the same set, report the gap and the cost

Each step's number is the deliverable. A pipeline with no baseline cannot
show improvement, and unmeasured improvement is indistinguishable from none.

## Next steps (in progress)

The point of this project is the evaluation: an empirical look at *why* RAG
retrieval fails, with an eval setup anyone can re-run. Building the RAG is
the easy part. Plan: get the full comparison numbers, put them in this
README, then stop adding features.

**0. Record the baseline first.** (Done for BM25 on `My_words.pdf`, see
`evals/baselines.md`.) Run A and save its numbers before touching
any code. Otherwise, after several changes, there's no telling which one
helped.

**1. Four runs**

| Run | Retrieval | Generation | Command | Status |
|-----|-----------|------------|---------|--------|
| A | BM25   | skipped  | `python -m evals.run_eval --retrieval-only` | ✅ done |
| B | hybrid | skipped  | `--retrieval-only --retriever hybrid` | ✅ done |
| C | hybrid | local 7B | `LLM_BACKEND=ollama` | ⏳ |
| D | hybrid | Claude   | `LLM_BACKEND=claude` | ⏳ |

Done so far:
- `--retriever {bm25,vector,hybrid}` flag, and a logger that appends every
  retrieval-only run to `evals/baselines.md`.
- `VectorRetriever` (bge-small-en-v1.5, query prefix, vector cache), measured
  with and without the query prefix.
- `HybridRetriever` (min-max and RRF fusion). Five configs were fixed before
  running, all recorded; the best became the default.

Results on `My_words.pdf` (37 questions, 33 scorable, page fallback off):

| Retriever | recall@3 | recall@10 | MRR |
|-----------|----------|-----------|-----|
| BM25 (A)                       | 0.45 | 0.67 | 0.48 |
| vector, no prefix              | 0.55 | 0.70 | 0.49 |
| vector, bge query prefix       | 0.55 | **0.79** | 0.51 |
| hybrid RRF w=0.5 c=60          | 0.58 | 0.73 | 0.50 |
| hybrid RRF w=0.5 c=10          | 0.58 | 0.76 | 0.51 |
| hybrid RRF w=0.7 c=60          | 0.55 | 0.70 | 0.50 |
| **hybrid min-max w=0.5 (B, default)** | **0.64** | 0.76 | **0.55** |
| hybrid min-max w=0.7           | 0.61 | 0.73 | 0.52 |
| reference: best of BM25/vector per question | 0.67 | — | — |

Findings:
- **Vector vs BM25:** vector wins on definition (recall@3 0.20 → 1.00) but
  loses on paraphrase (0.29 → 0.14). Each wins different question types,
  which is the case for hybrid. The bge query prefix leaves recall@3 unchanged
  and lifts recall@10 (0.70 → 0.79).
- **Hybrid (B − A = +0.19 recall@3):** min-max w=0.5 nearly reaches the
  best-of-both reference (0.64 vs 0.67). The gaps between configs are 1–2
  questions out of 33, so "min-max slightly ahead" is the honest reading.
- **Equal weights beat 0.7 on BM25** for both fusions; the old 0.7 default
  was a guess.
- **Fusion can beat both retrievers:** paraphrase reached 0.43, above the
  0.29 reference. A chunk that both rank fairly high (e.g. `par02`: 5th in
  BM25, 4th in vector) rises to 1st.
- **Hybrid has a cost:** definition drops from 1.00 (vector alone) to 0.80,
  and recall@10 is lower than vector alone (0.76 vs 0.79). Hybrid puts the
  right chunk higher, but finds slightly fewer of them in the top 10.
- **Some questions no retriever finds** (`num11`, `par03`, `par05`,
  `xsec03` stay near or beyond rank 50 in every config).

**Chunking, step 1: fix sentence splitting (still one sentence per chunk).**
The old splitter deleted line breaks without a space (gluing words, e.g.
`othergreat` in the novel) and cut at every `.`, including decimals and
abbreviations. Now line breaks become spaces, and text is split only where
`.`/`?`/`!` is followed by a space and a capital letter, skipping known
abbreviations (`Dr.`, `Fig.`, `et al.`…). It errs toward not splitting: two
sentences left together lose nothing, a fact cut in half can't be recovered.
Index: 169 → 160 chunks (old one kept as `index/chunks_before_split_fix_c6d96f65.jsonl`).

| Retriever | recall@3 before → after | recall@10 | MRR |
|-----------|-------------------------|-----------|-----|
| BM25                  | 0.45 → 0.48 | 0.67 → 0.67 | 0.48 → 0.48 |
| vector                | 0.55 → 0.58 | 0.79 → 0.76 | 0.51 → 0.54 |
| hybrid min-max w=0.5  | 0.64 → 0.55 | 0.76 → 0.76 | 0.55 → 0.54 |

- The two bugs barely occur in `My_words.pdf`: 255 of its 269 line breaks
  already follow a space, and it has no decimals. The real change is that
  questions now split at `?`. The novel should benefit more.
- BM25 and vector each gain one question.
- **Hybrid loses three**, and with them its lead. The best config was
  picked on a 1–2 question margin out of 33, so that 0.64 was partly luck.
  With this few questions, a small change to the chunks is enough to
  reorder fusion configs.

**Chunking, step 2: pack sentences into larger chunks.** Sizes fixed in
advance: 0 (one sentence), 40 and 80 words, overlap 1. The paper is only
~2,900 words, so 150-word chunks would put a sixth of it in the top 3.
A words@3 column shows how much text each setting hands over.

| Retriever | Chunk size | Chunks | recall@3 | recall@10 | MRR | words@3 |
|-----------|-----------|--------|----------|-----------|-----|---------|
| BM25   | 1 sentence | 160 | 0.48 | 0.67 | 0.48 | 84 |
| BM25   | 40 words   | 105 | 0.55 | 0.73 | 0.55 | 166 |
| BM25   | 80 words   | 54  | 0.64 | 0.79 | 0.61 | 300 |
| vector | 1 sentence | 160 | 0.58 | 0.76 | 0.54 | 94 |
| **vector** | **40 words (default)** | 105 | **0.76** | 0.88 | **0.75** | 170 |
| vector | 80 words   | 54  | 0.79 | 0.91 | 0.74 | 299 |
| hybrid | 1 sentence | 160 | 0.55 | 0.76 | 0.54 | 101 |
| hybrid | 40 words   | 105 | 0.70 | 0.88 | 0.66 | 171 |
| hybrid | 80 words   | 54  | 0.73 | 0.91 | 0.71 | 312 |

- **Not just more text.** Matched by words, one-sentence vector chunks
  need the top 10 (~310 words) to reach 0.76; 40-word chunks reach it in
  the top 3 (170 words), with about half the context.
- **40 words is the sweet spot.** 80 adds one question (0.76 → 0.79) for
  almost twice the text, so 40 words / overlap 1 became the default.
- **Per question** (vector, recall@3, 1 sentence → 40 words): 7 gained
  (`num02`, `num08`, `num11`, `num12`, `par02`, `par04`, `par07`), 1 lost
  (`lex02`, 3rd → 6th).
- **The "unfindable" questions:** `num11` 46th → 1st, `xsec03` 36th → 7th,
  `par05` not found → 25th; `par03` slipped 9th → 14th.
- **Hybrid now trails vector alone** (0.70 vs 0.76 at 40 words). With
  one-sentence chunks BM25 filled vector's gaps; with larger chunks it
  pulls good vector results down. The hybrid default is due for a recheck.

Next: decide the retriever for the demo (vector beats hybrid at 40 words),
then run C and D and add a cost-per-query column.

The findings are the differences between runs:
- **B − A**: what vector retrieval adds. This is the only evidence that hybrid retrieval is worth it.
- **B − C**: loss at the generation step. The answer was in the retrieved text, but the model didn't use it.
- **D − C**: what a stronger model adds.

B is the upper limit for C and D. If C or D scores higher than B, the model
is answering from what it already knew before seeing the document, which is
a bad sign.

**2. What to expect for each question type** (counts from the novel's golden set)

| Type | n | What it tests / what to expect |
|------|---|--------------------------------|
| entity        | 10 | Sanity check: rare names that appear word-for-word in the text. A should be near perfect; if not, fix the pipeline before anything else. B may dip slightly: hybrid has a cost, and that's worth reporting. |
| attribute     | 6  | Facts about entities. If the number is in the passage but the model gets it wrong, it shows up in B − C. |
| paraphrase    | 5  | Questions worded differently from the text (asks "sampled", text says "chose"). Most important cell: expect A low, B much higher. If B doesn't improve, look for a bug in the score merging or a bad embedding model. C/D can exceed B here because keyword matching follows the text's wording, so this is a grading artifact. |
| pronoun       | 3  | The answer passage says "she", not the name. Expect A low, B only slightly better. Still unsolved; fixing it needs resolving who "she" is, or adding the scene's subject to each chunk. Report it as a known limit. |
| cross_section | 4  | Answer spread across distant passages. Changes with TOP_K, not with retrieval method. `xsec01` is expected to fail and kept on purpose to show the upper limit. |
| abstention    | 6  | Questions the document can't answer; the right answer is to decline. Leave A/B as N/A, since this can only be tested end to end. Expect C clearly worse than D. `abs05` (author's comments) tests whether the model answers from prior knowledge instead of the document, i.e. makes things up. |

**3. Cost table**

|   | Retrieval accuracy | Avg latency | Cost per query |
|---|--------------------|-------------|----------------|
| C (local 7B) | | | $0 |
| D (Claude)   | | | |

Target conclusion, if the data supports it: outside abstention and
cross_section, the local 7B model is within a few points of Claude. If so,
sending each question type to the cheaper model when it's good enough would
cut cost by X.

**4. Write up.** Fill the tables above, add one or two sentences on why each
change helped, and rewrite the opening of this README: "A study of why RAG
retrieval fails, with a re-runnable evaluation setup" instead of "a textbook
QA tool".

## Ollama
Runs on the Windows host (not inside WSL).
Requires `networkingMode=mirrored` in `C:\Users\<user>\.wslconfig`.
Verify: `cat /etc/resolv.conf` should show `nameserver 127.0.0.1`.
If localhost:11434 refuses, fully close VSCode, then `wsl --shutdown`, wait 10s.