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
        print("\n--- First 20 chunks ---")
        for c in chunks[:20]:
            preview = c.text[:120].replace("\n", " ")
            print(f"{c.citation()} {preview}...")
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
