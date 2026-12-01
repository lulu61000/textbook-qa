from src.chunks import load_index
from src.retrieve import BM25Retriever

r = BM25Retriever(load_index())
for q in ["how many pull requests were sampled", #some of the questions in golden.jsonl to test if bm25 hit right key words in pdf chunk run with: python -m evals.run_eval --retrieval-only
          "what is AIdev-pop",
          "how many roles did AI fill"]:
    print(f"\n{q}")
    for c, s in r.search(q, 3):
        print(f"  {s:5.2f}  {c.text[:70]}")