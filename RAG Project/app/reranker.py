"""Reranker — Day 4 TODO.

Load a cross-encoder (BGE reranker) once, reuse. Takes the top-N candidates from
retrieval and re-scores them with a slower-but-more-accurate model.

Expected quality jump: adding a reranker is usually the single biggest improvement
after basic RAG works. Build the eval set first (Day 5) to prove it.
"""

from __future__ import annotations

import logging
from functools import lru_cache

from app.config import CONFIG
from app.vector_store import Hit

log = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_reranker():
    """Return a sentence-transformers CrossEncoder, cached per process."""
    from sentence_transformers import CrossEncoder

    log.info("Loading reranker %s", CONFIG.reranker_model)
    return CrossEncoder(CONFIG.reranker_model)


def rerank(question: str, candidates: list[Hit], top_n: int | None = None) -> list[Hit]:
    """Rerank candidates and return top-N. Fill this in on Day 4.

    Suggested:
        if not candidates:
            return []
        model = get_reranker()
        pairs = [[question, h.text] for h in candidates]
        scores = model.predict(pairs)
        for h, s in zip(candidates, scores):
            h.score = float(s)
        candidates.sort(key=lambda h: h.score, reverse=True)
        return candidates[: (top_n or CONFIG.answer_topk)]
    """
    raise NotImplementedError("TODO (Day 4): implement rerank(). See the docstring above.")
