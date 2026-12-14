"""Retriever — Day 2 TODO.

Thin wrapper around VectorStore.query. The learner's job:
  1. Call store.query(question, k=CONFIG.retriever_topk) to get candidates.
  2. Return them. (Day 4 will plug the reranker in between.)
"""

from __future__ import annotations

from app.vector_store import Hit, VectorStore


def query_topk(question: str, k: int | None = None, store: VectorStore | None = None) -> list[Hit]:
    """Return top-k candidate chunks for the question. Fill this in on Day 2.

    Suggested:
        store = store or VectorStore()
        return store.query(question, k=k or CONFIG.retriever_topk)

    On Day 4 you will replace the body with:
        from app.reranker import rerank
        candidates = store.query(question, k=CONFIG.retriever_topk)
        return rerank(question, candidates, top_n=CONFIG.answer_topk)
    """
    raise NotImplementedError("TODO (Day 2): implement query_topk(). See the docstring above.")
