"""Ingest the corpus: load -> chunk -> embed -> Chroma.

Usage:
    python scripts/ingest.py             # incremental upsert
    python scripts/ingest.py --reset     # drop the collection first
    python scripts/ingest.py --inspect   # print first 20 chunks, don't ingest
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

# Allow running as `python scripts/ingest.py` from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.chunker import chunk_documents  # noqa: E402
from app.loader import load_corpus  # noqa: E402
from app.vector_store import VectorStore  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest corpus into Chroma")
    parser.add_argument("--reset", action="store_true", help="Drop the collection first")
    parser.add_argument(
        "--inspect", action="store_true", help="Print first 20 chunks and exit (no DB writes)"
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    print("Loading corpus...")
    docs = load_corpus()
    print(f"  loaded {len(docs)} document units")

    print("Chunking...")
    try:
        chunks = chunk_documents(docs)
    except NotImplementedError as e:
        print(f"\nTODO: {e}\n  Open app/chunker.py and implement chunk_documents().")
        return 1
    print(f"  produced {len(chunks)} chunks")

    if args.inspect:
        from llama_index.core.utils import get_tokenizer

        tokenize = get_tokenizer()  # same tokenizer SentenceSplitter counts with
        sizes = [len(tokenize(c.text)) for c in chunks]
        if sizes:
            print(
                f"  tokens/chunk: min={min(sizes)} avg={sum(sizes) // len(sizes)} max={max(sizes)}"
            )
        print("\n--- First 20 chunks ---")
        for c, n_tok in list(zip(chunks, sizes, strict=True))[:20]:
            preview = c.text[:120].replace("\n", " ")
            print(
                f"{c.citation()} id={c.chunk_id} #{c.metadata['chunk_index']} {n_tok}tok | {preview}..."
            )
        return 0

    store = VectorStore()
    if args.reset:
        print("Resetting collection...")
        store.reset()

    print("Embedding + upserting...")
    store.upsert(chunks)
    print(f"\nDone. Collection now has {store.count()} chunks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
