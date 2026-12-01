"""PDF -> index/<pdf>__w<words>_o<overlap>.jsonl. Run once per PDF and chunk setting.

    python -m scripts.build_index                                  # all settings from config
    python -m scripts.build_index data/My_words.pdf --chunk-words 40 --overlap 1

Command-line flags only override config; the output name comes from
config.chunks_file(), so run_eval/app find it by using the same settings.
"""
import argparse
import config
from src.ingest import build
from src.chunks import save_chunks


def main():
    p = argparse.ArgumentParser()
    p.add_argument("pdf_path", nargs="?", help="same as --pdf")
    config.add_index_args(p)
    args = p.parse_args()
    args.pdf = args.pdf or args.pdf_path
    config.apply_index_args(args)

    config.INDEX_DIR.mkdir(exist_ok=True)
    chunks = build(config.SOURCE_PDF, config.CHUNK_TARGET_WORDS, config.CHUNK_OVERLAP)
    out = config.chunks_file()
    save_chunks(chunks, out)
    words = sorted(len(c.text.split()) for c in chunks)
    print(f"{len(chunks)} chunks -> {out}")
    print(f"words per chunk min/median/max: {words[0]}/{words[len(words)//2]}/{words[-1]}")
    # Sanity-check by hand before trusting anything downstream.
    for c in chunks[:3]:
        print(f"\n--- {c.cite()} ---\n{c.text[:300]}")


if __name__ == "__main__":
    main()
