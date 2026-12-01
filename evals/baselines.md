# Retrieval baselines

Appended by `python -m evals.run_eval --retrieval-only`. Newest at the bottom. Ranks: position where the correct chunk is first fully retrieved; `>N` = not found in the top N.

## 2026-11-14 13:26 · bm25 · k=3

- note: BM25 baseline, before any changes
- corpus: My_words.pdf — `index/chunks.jsonl`, 169 chunks, sha1 `c6d96f65`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_tokens=150, tokenizer sha1 `9a889766`
- code: git `d5b823a + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | ranks |
|---|---|---|---|---|---|---|
| numeric | 13 | 0.85 | 0.92 | 0.77 | 2 | num01:10 num02:26 num03:1 num04:1 num05:1 num06:1 num07:1 num08:1 num09:1 num10:1 num11:1p num12:2p num13:3 |
| definition | 5 | 0.40 | 1.00 | 0.50 | 1 | def01:5 def02:1 def03:7 def04:1p def05:7 |
| lexical | 3 | 0.67 | 1.00 | 0.75 | 0 | lex01:1 lex02:1 lex03:4 |
| paraphrase | 7 | 0.57 | 0.71 | 0.62 | 2 | par01:15 par02:5 par03:1p par04:25 par05:1p par06:1 par07:1 |
| cross_section | 4 | 0.50 | 0.75 | 0.42 | 2 | xsec01:2p xsec02:24 xsec03:1p xsec04:7 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.67 | 0.88 | 0.66 | 7 |  |

## 2026-11-16 13:38 · bm25 · k=3

- note: BM25 baseline re-recorded with page fallback OFF (7 pages <= PAGE_AMOUNT_TRIGGER_PAGE_HIT=50); supersedes the previous entry, which counted page-only matches
- corpus: My_words.pdf — `index/chunks.jsonl`, 169 chunks, sha1 `c6d96f65`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_tokens=150, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- code: git `c6d385b + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | ranks |
|---|---|---|---|---|---|---|
| numeric | 13 | 0.69 | 0.77 | 0.65 | 0 | num01:10 num02:26 num03:1 num04:1 num05:1 num06:1 num07:1 num08:1 num09:1 num10:1 num11:>50 num12:>50 num13:3 |
| definition | 5 | 0.20 | 0.80 | 0.30 | 0 | def01:5 def02:1 def03:7 def04:>50 def05:7 |
| lexical | 3 | 0.67 | 1.00 | 0.75 | 0 | lex01:1 lex02:1 lex03:4 |
| paraphrase | 7 | 0.29 | 0.43 | 0.33 | 0 | par01:15 par02:5 par03:>50 par04:25 par05:>50 par06:1 par07:1 |
| cross_section | 4 | 0.00 | 0.25 | 0.05 | 0 | xsec01:>50 xsec02:24 xsec03:>50 xsec04:7 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.45 | 0.67 | 0.48 | 0 |  |

## 2026-11-16 15:20 · vector · k=3

- note: vector (bge-small) WITH query prefix
- corpus: My_words.pdf — `index/chunks.jsonl`, 169 chunks, sha1 `c6d96f65`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_tokens=150, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_76addaf10d.npy`
- code: git `85432b5 + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | ranks |
|---|---|---|---|---|---|---|
| numeric | 13 | 0.62 | 0.85 | 0.60 | 0 | num01:3 num02:9 num03:1 num04:1 num05:1 num06:1 num07:1 num08:6 num09:1 num10:1 num11:>50 num12:6 num13:>50 |
| definition | 5 | 1.00 | 1.00 | 0.80 | 0 | def01:1 def02:1 def03:2 def04:1 def05:2 |
| lexical | 3 | 0.67 | 1.00 | 0.57 | 0 | lex01:1 lex02:5 lex03:2 |
| paraphrase | 7 | 0.14 | 0.57 | 0.22 | 0 | par01:8 par02:4 par03:50 par04:>50 par05:>50 par06:1 par07:7 |
| cross_section | 4 | 0.25 | 0.50 | 0.18 | 0 | xsec01:30 xsec02:7 xsec03:25 xsec04:2 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.55 | 0.79 | 0.51 | 0 |  |

## 2026-11-16 15:20 · vector · k=3

- note: vector (bge-small) WITHOUT prefix (EMBED_PREFIXES_OFF=1), to measure the prefix
- corpus: My_words.pdf — `index/chunks.jsonl`, 169 chunks, sha1 `c6d96f65`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_tokens=150, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- embed: BAAI/bge-small-en-v1.5, prefixes from off (EMBED_PREFIXES_OFF=1), query prefix '', document prefix '', cache `vectors_7631cebb4e.npy`
- code: git `85432b5 + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | ranks |
|---|---|---|---|---|---|---|
| numeric | 13 | 0.62 | 0.77 | 0.60 | 0 | num01:3 num02:7 num03:1 num04:1 num05:1 num06:1 num07:1 num08:14 num09:1 num10:1 num11:48 num12:5 num13:>50 |
| definition | 5 | 1.00 | 1.00 | 0.80 | 0 | def01:1 def02:1 def03:2 def04:1 def05:2 |
| lexical | 3 | 0.67 | 1.00 | 0.58 | 0 | lex01:1 lex02:4 lex03:2 |
| paraphrase | 7 | 0.14 | 0.43 | 0.13 | 0 | par01:7 par02:6 par03:>50 par04:>50 par05:>50 par06:2 par07:11 |
| cross_section | 4 | 0.25 | 0.25 | 0.16 | 0 | xsec01:>50 xsec02:11 xsec03:30 xsec04:2 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.55 | 0.70 | 0.49 | 0 |  |

## 2026-11-20 11:32 · hybrid · k=3

- note: hybrid #1: RRF w=0.5 c=60 (plain RRF)
- corpus: My_words.pdf — `index/chunks.jsonl`, 169 chunks, sha1 `c6d96f65`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_tokens=150, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- fusion rrf, bm25_weight=0.5, c=60, pool=k*3 per retriever
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_76addaf10d.npy`
- code: git `8afda4d + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | ranks |
|---|---|---|---|---|---|---|
| numeric | 13 | 0.62 | 0.85 | 0.62 | 0 | num01:5 num02:11 num03:1 num04:1 num05:1 num06:1 num07:1 num08:2 num09:1 num10:1 num11:>50 num12:6 num13:8 |
| definition | 5 | 0.60 | 0.80 | 0.43 | 0 | def01:3 def02:1 def03:2 def04:12 def05:4 |
| lexical | 3 | 1.00 | 1.00 | 0.78 | 0 | lex01:1 lex02:1 lex03:3 |
| paraphrase | 7 | 0.43 | 0.57 | 0.37 | 0 | par01:10 par02:1 par03:>50 par04:47 par05:>50 par06:1 par07:2 |
| cross_section | 4 | 0.25 | 0.25 | 0.11 | 0 | xsec01:34 xsec02:12 xsec03:>50 xsec04:3 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.58 | 0.73 | 0.50 | 0 |  |

## 2026-11-20 11:32 · hybrid · k=3

- note: hybrid #2: RRF w=0.5 c=10 (sharper ranks for small corpus)
- corpus: My_words.pdf — `index/chunks.jsonl`, 169 chunks, sha1 `c6d96f65`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_tokens=150, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- fusion rrf, bm25_weight=0.5, c=10, pool=k*3 per retriever
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_76addaf10d.npy`
- code: git `8afda4d + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | ranks |
|---|---|---|---|---|---|---|
| numeric | 13 | 0.62 | 0.85 | 0.62 | 0 | num01:8 num02:13 num03:1 num04:1 num05:1 num06:1 num07:1 num08:2 num09:1 num10:1 num11:>50 num12:5 num13:6 |
| definition | 5 | 0.80 | 1.00 | 0.52 | 0 | def01:3 def02:1 def03:2 def04:2 def05:4 |
| lexical | 3 | 0.67 | 1.00 | 0.75 | 0 | lex01:1 lex02:1 lex03:4 |
| paraphrase | 7 | 0.43 | 0.43 | 0.37 | 0 | par01:12 par02:1 par03:>50 par04:46 par05:>50 par06:1 par07:2 |
| cross_section | 4 | 0.25 | 0.50 | 0.12 | 0 | xsec01:44 xsec02:10 xsec03:47 xsec04:3 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.58 | 0.76 | 0.51 | 0 |  |

## 2026-11-20 11:32 · hybrid · k=3

- note: hybrid #3: RRF w=0.7 c=60 (config default weight)
- corpus: My_words.pdf — `index/chunks.jsonl`, 169 chunks, sha1 `c6d96f65`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_tokens=150, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- fusion rrf, bm25_weight=0.7, c=60, pool=k*3 per retriever
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_76addaf10d.npy`
- code: git `8afda4d + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | ranks |
|---|---|---|---|---|---|---|
| numeric | 13 | 0.62 | 0.77 | 0.61 | 0 | num01:8 num02:16 num03:1 num04:1 num05:1 num06:1 num07:1 num08:2 num09:1 num10:1 num11:>50 num12:24 num13:6 |
| definition | 5 | 0.40 | 0.80 | 0.37 | 0 | def01:3 def02:1 def03:4 def04:36 def05:4 |
| lexical | 3 | 1.00 | 1.00 | 0.78 | 0 | lex01:1 lex02:1 lex03:3 |
| paraphrase | 7 | 0.43 | 0.57 | 0.45 | 0 | par01:9 par02:1 par03:>50 par04:34 par05:>50 par06:1 par07:1 |
| cross_section | 4 | 0.25 | 0.25 | 0.11 | 0 | xsec01:35 xsec02:14 xsec03:>50 xsec04:3 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.55 | 0.70 | 0.50 | 0 |  |

## 2026-11-20 11:33 · hybrid · k=3

- note: hybrid #4: min-max w=0.5
- corpus: My_words.pdf — `index/chunks.jsonl`, 169 chunks, sha1 `c6d96f65`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_tokens=150, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- fusion minmax, bm25_weight=0.5, pool=k*3 per retriever
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_76addaf10d.npy`
- code: git `8afda4d + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | ranks |
|---|---|---|---|---|---|---|
| numeric | 13 | 0.69 | 0.85 | 0.67 | 0 | num01:7 num02:13 num03:1 num04:1 num05:1 num06:1 num07:1 num08:1 num09:1 num10:1 num11:>50 num12:5 num13:3 |
| definition | 5 | 0.80 | 1.00 | 0.52 | 0 | def01:3 def02:1 def03:2 def04:2 def05:4 |
| lexical | 3 | 1.00 | 1.00 | 0.78 | 0 | lex01:1 lex02:1 lex03:3 |
| paraphrase | 7 | 0.43 | 0.57 | 0.45 | 0 | par01:10 par02:1 par03:41 par04:30 par05:>50 par06:1 par07:1 |
| cross_section | 4 | 0.25 | 0.25 | 0.11 | 0 | xsec01:33 xsec02:14 xsec03:50 xsec04:3 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.64 | 0.76 | 0.55 | 0 |  |

## 2026-11-20 11:33 · hybrid · k=3

- note: hybrid #5: min-max w=0.7
- corpus: My_words.pdf — `index/chunks.jsonl`, 169 chunks, sha1 `c6d96f65`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_tokens=150, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- fusion minmax, bm25_weight=0.7, pool=k*3 per retriever
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_76addaf10d.npy`
- code: git `8afda4d + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | ranks |
|---|---|---|---|---|---|---|
| numeric | 13 | 0.69 | 0.77 | 0.66 | 0 | num01:7 num02:16 num03:1 num04:1 num05:1 num06:1 num07:1 num08:1 num09:1 num10:1 num11:>50 num12:18 num13:3 |
| definition | 5 | 0.60 | 1.00 | 0.43 | 0 | def01:3 def02:1 def03:2 def04:10 def05:5 |
| lexical | 3 | 1.00 | 1.00 | 0.78 | 0 | lex01:1 lex02:1 lex03:3 |
| paraphrase | 7 | 0.43 | 0.57 | 0.36 | 0 | par01:9 par02:3 par03:42 par04:27 par05:>50 par06:1 par07:1 |
| cross_section | 4 | 0.25 | 0.25 | 0.11 | 0 | xsec01:33 xsec02:14 xsec03:>50 xsec04:3 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.61 | 0.73 | 0.52 | 0 |  |

## 2026-11-23 14:02 · bm25 · k=3

- note: chunking step 1: sentence split fixed (newline->space, split only at real sentence ends + abbrev list), still 1 sentence/chunk
- corpus: My_words.pdf — `index/chunks.jsonl`, 160 chunks, sha1 `1ee00144`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_tokens=150, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- code: git `83c780c + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | ranks |
|---|---|---|---|---|---|---|
| numeric | 13 | 0.69 | 0.77 | 0.66 | 0 | num01:6 num02:20 num03:1 num04:1 num05:1 num06:1 num07:1 num08:1 num09:1 num10:1 num11:>50 num12:48 num13:3 |
| definition | 5 | 0.20 | 0.80 | 0.30 | 0 | def01:5 def02:1 def03:9 def04:>50 def05:6 |
| lexical | 3 | 1.00 | 1.00 | 0.78 | 0 | lex01:1 lex02:1 lex03:3 |
| paraphrase | 7 | 0.29 | 0.43 | 0.33 | 0 | par01:12 par02:6 par03:>50 par04:21 par05:>50 par06:1 par07:1 |
| cross_section | 4 | 0.00 | 0.25 | 0.04 | 0 | xsec01:>50 xsec02:>50 xsec03:>50 xsec04:6 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.48 | 0.67 | 0.48 | 0 |  |

## 2026-11-23 14:03 · vector · k=3

- note: chunking step 1: sentence split fixed (newline->space, split only at real sentence ends + abbrev list), still 1 sentence/chunk
- corpus: My_words.pdf — `index/chunks.jsonl`, 160 chunks, sha1 `1ee00144`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_tokens=150, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_147dc3e11c.npy`
- code: git `83c780c + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | ranks |
|---|---|---|---|---|---|---|
| numeric | 13 | 0.62 | 0.77 | 0.64 | 0 | num01:1 num02:8 num03:1 num04:1 num05:1 num06:1 num07:1 num08:19 num09:1 num10:1 num11:46 num12:9 num13:49 |
| definition | 5 | 1.00 | 1.00 | 0.80 | 0 | def01:1 def02:1 def03:2 def04:1 def05:2 |
| lexical | 3 | 1.00 | 1.00 | 0.78 | 0 | lex01:1 lex02:3 lex03:1 |
| paraphrase | 7 | 0.14 | 0.71 | 0.22 | 0 | par01:6 par02:6 par03:9 par04:>50 par05:>50 par06:1 par07:9 |
| cross_section | 4 | 0.25 | 0.25 | 0.15 | 0 | xsec01:18 xsec02:34 xsec03:36 xsec04:2 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.58 | 0.76 | 0.54 | 0 |  |

## 2026-11-23 14:04 · hybrid · k=3

- note: chunking step 1: sentence split fixed (newline->space, split only at real sentence ends + abbrev list), still 1 sentence/chunk
- corpus: My_words.pdf — `index/chunks.jsonl`, 160 chunks, sha1 `1ee00144`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_tokens=150, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- fusion minmax, bm25_weight=0.5, pool=k*3 per retriever
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_147dc3e11c.npy`
- code: git `83c780c + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | ranks |
|---|---|---|---|---|---|---|
| numeric | 13 | 0.69 | 0.85 | 0.68 | 0 | num01:4 num02:12 num03:1 num04:1 num05:1 num06:1 num07:1 num08:1 num09:1 num10:1 num11:>50 num12:8 num13:3 |
| definition | 5 | 0.60 | 1.00 | 0.47 | 0 | def01:3 def02:1 def03:2 def04:4 def05:4 |
| lexical | 3 | 1.00 | 1.00 | 1.00 | 0 | lex01:1 lex02:1 lex03:1 |
| paraphrase | 7 | 0.29 | 0.57 | 0.34 | 0 | par01:8 par02:4 par03:>50 par04:41 par05:>50 par06:1 par07:1 |
| cross_section | 4 | 0.00 | 0.25 | 0.07 | 0 | xsec01:41 xsec02:50 xsec03:>50 xsec04:4 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.55 | 0.76 | 0.54 | 0 |  |

## 2026-11-30 19:24 · bm25 · k=3

- note: chunking step 2: w0 o0 (sizes fixed in advance: 0/40/80 words)
- corpus: My_words.pdf — `index/My_words__w0_o0.jsonl`, 160 chunks, sha1 `1ee00144`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_words=0, chunk_overlap=0, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- code: git `4093e7c + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | words@3 | ranks |
|---|---|---|---|---|---|---|---|
| numeric | 13 | 0.69 | 0.77 | 0.66 | 0 | 73 | num01:6 num02:20 num03:1 num04:1 num05:1 num06:1 num07:1 num08:1 num09:1 num10:1 num11:>50 num12:48 num13:3 |
| definition | 5 | 0.20 | 0.80 | 0.30 | 0 | 81 | def01:5 def02:1 def03:9 def04:>50 def05:6 |
| lexical | 3 | 1.00 | 1.00 | 0.78 | 0 | 83 | lex01:1 lex02:1 lex03:3 |
| paraphrase | 7 | 0.29 | 0.43 | 0.33 | 0 | 83 | par01:12 par02:6 par03:>50 par04:21 par05:>50 par06:1 par07:1 |
| cross_section | 4 | 0.00 | 0.25 | 0.04 | 0 | 105 | xsec01:>50 xsec02:>50 xsec03:>50 xsec04:6 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | 103 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.48 | 0.67 | 0.48 | 0 | 84 |  |

## 2026-11-30 19:26 · vector · k=3

- note: chunking step 2: w0 o0 (sizes fixed in advance: 0/40/80 words)
- corpus: My_words.pdf — `index/My_words__w0_o0.jsonl`, 160 chunks, sha1 `1ee00144`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_words=0, chunk_overlap=0, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_147dc3e11c.npy`
- code: git `4093e7c + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | words@3 | ranks |
|---|---|---|---|---|---|---|---|
| numeric | 13 | 0.62 | 0.77 | 0.64 | 0 | 76 | num01:1 num02:8 num03:1 num04:1 num05:1 num06:1 num07:1 num08:19 num09:1 num10:1 num11:46 num12:9 num13:49 |
| definition | 5 | 1.00 | 1.00 | 0.80 | 0 | 121 | def01:1 def02:1 def03:2 def04:1 def05:2 |
| lexical | 3 | 1.00 | 1.00 | 0.78 | 0 | 90 | lex01:1 lex02:3 lex03:1 |
| paraphrase | 7 | 0.14 | 0.71 | 0.22 | 0 | 105 | par01:6 par02:6 par03:9 par04:>50 par05:>50 par06:1 par07:9 |
| cross_section | 4 | 0.25 | 0.25 | 0.15 | 0 | 69 | xsec01:18 xsec02:34 xsec03:36 xsec04:2 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | 123 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.58 | 0.76 | 0.54 | 0 | 94 |  |

## 2026-11-30 19:26 · hybrid · k=3

- note: chunking step 2: w0 o0 (sizes fixed in advance: 0/40/80 words)
- corpus: My_words.pdf — `index/My_words__w0_o0.jsonl`, 160 chunks, sha1 `1ee00144`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_words=0, chunk_overlap=0, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- fusion minmax, bm25_weight=0.5, pool=k*3 per retriever
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_147dc3e11c.npy`
- code: git `4093e7c + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | words@3 | ranks |
|---|---|---|---|---|---|---|---|
| numeric | 13 | 0.69 | 0.85 | 0.68 | 0 | 92 | num01:4 num02:12 num03:1 num04:1 num05:1 num06:1 num07:1 num08:1 num09:1 num10:1 num11:>50 num12:8 num13:3 |
| definition | 5 | 0.60 | 1.00 | 0.47 | 0 | 111 | def01:3 def02:1 def03:2 def04:4 def05:4 |
| lexical | 3 | 1.00 | 1.00 | 1.00 | 0 | 100 | lex01:1 lex02:1 lex03:1 |
| paraphrase | 7 | 0.29 | 0.57 | 0.34 | 0 | 107 | par01:8 par02:4 par03:>50 par04:41 par05:>50 par06:1 par07:1 |
| cross_section | 4 | 0.00 | 0.25 | 0.07 | 0 | 72 | xsec01:41 xsec02:50 xsec03:>50 xsec04:4 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | 120 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.55 | 0.76 | 0.54 | 0 | 101 |  |

## 2026-11-30 19:26 · bm25 · k=3

- note: chunking step 2: w40 o1 (sizes fixed in advance: 0/40/80 words)
- corpus: My_words.pdf — `index/My_words__w40_o1.jsonl`, 105 chunks, sha1 `ba8d74a3`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_words=40, chunk_overlap=1, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- code: git `4093e7c + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | words@3 | ranks |
|---|---|---|---|---|---|---|---|
| numeric | 13 | 0.69 | 0.85 | 0.74 | 0 | 162 | num01:1 num02:5 num03:1 num04:1 num05:1 num06:1 num07:1 num08:1 num09:1 num10:1 num11:11 num12:18 num13:4 |
| definition | 5 | 0.60 | 0.80 | 0.52 | 0 | 183 | def01:3 def02:1 def03:1 def04:>50 def05:4 |
| lexical | 3 | 0.67 | 0.67 | 0.69 | 0 | 159 | lex01:1 lex02:1 lex03:12 |
| paraphrase | 7 | 0.29 | 0.57 | 0.30 | 0 | 162 | par01:4 par02:4 par03:22 par04:21 par05:>50 par06:2 par07:1 |
| cross_section | 4 | 0.25 | 0.50 | 0.21 | 0 | 185 | xsec01:13 xsec02:19 xsec03:5 xsec04:2 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | 182 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.55 | 0.73 | 0.55 | 0 | 166 |  |

## 2026-11-30 19:26 · vector · k=3

- note: chunking step 2: w40 o1 (sizes fixed in advance: 0/40/80 words)
- corpus: My_words.pdf — `index/My_words__w40_o1.jsonl`, 105 chunks, sha1 `ba8d74a3`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_words=40, chunk_overlap=1, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_a60dc55e2e.npy`
- code: git `4093e7c + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | words@3 | ranks |
|---|---|---|---|---|---|---|---|
| numeric | 13 | 0.92 | 0.92 | 0.92 | 0 | 160 | num01:1 num02:1 num03:1 num04:1 num05:1 num06:1 num07:1 num08:1 num09:1 num10:1 num11:1 num12:1 num13:>50 |
| definition | 5 | 1.00 | 1.00 | 1.00 | 0 | 173 | def01:1 def02:1 def03:1 def04:1 def05:1 |
| lexical | 3 | 0.67 | 1.00 | 0.72 | 0 | 154 | lex01:1 lex02:6 lex03:1 |
| paraphrase | 7 | 0.57 | 0.71 | 0.45 | 0 | 174 | par01:5 par02:2 par03:14 par04:1 par05:25 par06:1 par07:3 |
| cross_section | 4 | 0.25 | 0.75 | 0.32 | 0 | 184 | xsec01:27 xsec02:10 xsec03:7 xsec04:1 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | 182 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.76 | 0.88 | 0.75 | 0 | 170 |  |

## 2026-11-30 19:27 · hybrid · k=3

- note: chunking step 2: w40 o1 (sizes fixed in advance: 0/40/80 words)
- corpus: My_words.pdf — `index/My_words__w40_o1.jsonl`, 105 chunks, sha1 `ba8d74a3`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_words=40, chunk_overlap=1, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- fusion minmax, bm25_weight=0.5, pool=k*3 per retriever
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_a60dc55e2e.npy`
- code: git `4093e7c + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | words@3 | ranks |
|---|---|---|---|---|---|---|---|
| numeric | 13 | 0.85 | 1.00 | 0.82 | 0 | 166 | num01:1 num02:5 num03:1 num04:1 num05:1 num06:1 num07:1 num08:1 num09:1 num10:1 num11:3 num12:1 num13:7 |
| definition | 5 | 0.60 | 1.00 | 0.68 | 0 | 194 | def01:1 def02:1 def03:1 def04:6 def05:4 |
| lexical | 3 | 0.67 | 1.00 | 0.72 | 0 | 154 | lex01:1 lex02:1 lex03:6 |
| paraphrase | 7 | 0.57 | 0.71 | 0.53 | 0 | 167 | par01:2 par02:1 par03:16 par04:8 par05:>50 par06:1 par07:1 |
| cross_section | 4 | 0.50 | 0.50 | 0.24 | 0 | 166 | xsec01:22 xsec02:15 xsec03:3 xsec04:2 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | 182 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.70 | 0.88 | 0.66 | 0 | 171 |  |

## 2026-11-30 19:27 · bm25 · k=3

- note: chunking step 2: w80 o1 (sizes fixed in advance: 0/40/80 words)
- corpus: My_words.pdf — `index/My_words__w80_o1.jsonl`, 54 chunks, sha1 `f7d929e9`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_words=80, chunk_overlap=1, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- code: git `4093e7c + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | words@3 | ranks |
|---|---|---|---|---|---|---|---|
| numeric | 13 | 0.77 | 0.92 | 0.71 | 0 | 295 | num01:1 num02:8 num03:1 num04:1 num05:2 num06:1 num07:1 num08:1 num09:1 num10:1 num11:10 num12:17 num13:2 |
| definition | 5 | 0.60 | 1.00 | 0.70 | 0 | 318 | def01:1 def02:1 def03:1 def04:4 def05:4 |
| lexical | 3 | 0.67 | 0.67 | 0.69 | 0 | 309 | lex01:1 lex02:1 lex03:12 |
| paraphrase | 7 | 0.43 | 0.57 | 0.39 | 0 | 289 | par01:7 par02:1 par03:43 par04:15 par05:47 par06:2 par07:1 |
| cross_section | 4 | 0.50 | 0.50 | 0.36 | 0 | 326 | xsec01:16 xsec02:30 xsec03:3 xsec04:1 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | 304 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.64 | 0.79 | 0.61 | 0 | 300 |  |

## 2026-11-30 19:27 · vector · k=3

- note: chunking step 2: w80 o1 (sizes fixed in advance: 0/40/80 words)
- corpus: My_words.pdf — `index/My_words__w80_o1.jsonl`, 54 chunks, sha1 `f7d929e9`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_words=80, chunk_overlap=1, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_cbe3ad994b.npy`
- code: git `4093e7c + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | words@3 | ranks |
|---|---|---|---|---|---|---|---|
| numeric | 13 | 0.92 | 0.92 | 0.87 | 0 | 304 | num01:1 num02:3 num03:1 num04:1 num05:1 num06:1 num07:1 num08:1 num09:1 num10:1 num11:1 num12:1 num13:28 |
| definition | 5 | 1.00 | 1.00 | 0.90 | 0 | 317 | def01:1 def02:1 def03:1 def04:1 def05:2 |
| lexical | 3 | 0.33 | 1.00 | 0.47 | 0 | 253 | lex01:5 lex02:5 lex03:1 |
| paraphrase | 7 | 0.71 | 0.86 | 0.54 | 0 | 301 | par01:3 par02:3 par03:10 par04:1 par05:26 par06:1 par07:1 |
| cross_section | 4 | 0.50 | 0.75 | 0.59 | 0 | 278 | xsec01:4 xsec02:11 xsec03:1 xsec04:1 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | 290 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.79 | 0.91 | 0.74 | 0 | 299 |  |

## 2026-11-30 19:27 · hybrid · k=3

- note: chunking step 2: w80 o1 (sizes fixed in advance: 0/40/80 words)
- corpus: My_words.pdf — `index/My_words__w80_o1.jsonl`, 54 chunks, sha1 `f7d929e9`
- config: k=3, k_wide=10, rank_depth=50, chunk_target_words=80, chunk_overlap=1, tokenizer sha1 `9a889766`
- page fallback OFF (7 pages <= 50)
- fusion minmax, bm25_weight=0.5, pool=k*3 per retriever
- embed: BAAI/bge-small-en-v1.5, prefixes from config.EMBED_PREFIXES, query prefix 'Represent this sentence for searching relevant passages: ', document prefix '', cache `vectors_cbe3ad994b.npy`
- code: git `4093e7c + uncommitted changes`
- ranks: `N` keyword match, `Np` page match only (keywords missed), `>50` neither, `n/a` untestable (no keywords or pages)

| type | n | recall@3 | recall@10 | MRR | page-only | words@3 | ranks |
|---|---|---|---|---|---|---|---|
| numeric | 13 | 0.77 | 1.00 | 0.83 | 0 | 309 | num01:1 num02:4 num03:1 num04:1 num05:1 num06:1 num07:1 num08:1 num09:1 num10:1 num11:4 num12:1 num13:4 |
| definition | 5 | 1.00 | 1.00 | 0.87 | 0 | 311 | def01:1 def02:1 def03:1 def04:1 def05:3 |
| lexical | 3 | 0.67 | 1.00 | 0.70 | 0 | 320 | lex01:1 lex02:1 lex03:10 |
| paraphrase | 7 | 0.57 | 0.71 | 0.52 | 0 | 302 | par01:4 par02:1 par03:21 par04:3 par05:37 par06:1 par07:1 |
| cross_section | 4 | 0.50 | 0.75 | 0.38 | 0 | 316 | xsec01:8 xsec02:17 xsec03:3 xsec04:1 |
| conflict | 1 | 1.00 | 1.00 | 1.00 | 0 | 290 | conf01:1 |
| abstention | 4 | n/a | n/a | n/a | n/a | n/a | abs01:n/a abs02:n/a abs03:n/a abs04:n/a |
| **all** | 37 | 0.73 | 0.91 | 0.71 | 0 | 312 |  |

