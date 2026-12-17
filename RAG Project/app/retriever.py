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


def expand_next(hits: list[Hit], store: VectorStore, n: int | None = None) -> list[Hit]:
    """For the best `n` hits, add the chunk that follows each one (right after it), unless
    it's already there.

    Why: lists in the TRex PDF run across chunk boundaries — the five observability pillars
    start in one chunk and continue in the next (Day 5 eval q009). The reranker ranks the
    first half top-1 but the continuation ~#13, so the model saw half the list and
    "completed" it with other items. Costs one extra chunk (~500 tokens) per question.
    """
    n = CONFIG.expand_next if n is None else n
    next_of = getattr(store, "next_chunk", None)
    if n <= 0 or not hits or next_of is None:
        return hits
    have = {h.chunk_id for h in hits}
    out: list[Hit] = []
    for i, h in enumerate(hits):
        out.append(h)
        if i < n:
            nxt = next_of(h)
            if nxt is not None and nxt.chunk_id not in have:
                out.append(nxt)
                have.add(nxt.chunk_id)
    return out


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
