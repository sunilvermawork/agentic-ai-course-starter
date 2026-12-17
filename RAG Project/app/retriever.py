"""Retriever — Day 2.

Thin wrapper around VectorStore.query: embed the question with the same BGE model
used at ingest, ask Chroma for the k nearest chunks (cosine), return them as Hits.
Day 4 plugs the reranker in between (retrieve top-20, rerank to top-5).
"""

from __future__ import annotations

from functools import lru_cache

from app.config import CONFIG
from app.vector_store import Hit, VectorStore


@lru_cache(maxsize=1)
def _default_store() -> VectorStore:
    """One Chroma client per process — opening it per query is slow."""
    return VectorStore()


def query_topk(question: str, k: int | None = None, store: VectorStore | None = None) -> list[Hit]:
    """Return the top-k chunks for `question`, best first.

    - k defaults to CONFIG.answer_topk (5).
    - Each Hit carries chunk_id, text, metadata (source, page, ...) and `score`:
      cosine similarity in [-1, 1], higher = closer.
    - Returns [] for a blank question or an empty store.
    """
    if not question or not question.strip():
        return []
    store = store or _default_store()
    return store.query(question.strip(), k=k or CONFIG.answer_topk)
