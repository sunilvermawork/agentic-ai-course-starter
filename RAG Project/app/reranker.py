"""Reranker — Day 4.

Retrieval (BGE bi-encoder) embeds the question and each chunk separately, so it is fast
but coarse. A cross-encoder reads (question, chunk) together and scores the pair — slower,
more accurate. Flow: dense top-20 from Chroma -> rerank -> top-5 to the LLM.

Model: BAAI/bge-reranker-base (~1.1 GB, downloaded on first use, then cached).
"""

from __future__ import annotations

import logging
from dataclasses import replace
from functools import lru_cache

from app.config import CONFIG
from app.vector_store import Hit

log = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_reranker():
    """Return a sentence-transformers CrossEncoder, cached per process."""
    from sentence_transformers import CrossEncoder

    log.info("Loading reranker %s", CONFIG.reranker_model)
    return CrossEncoder(CONFIG.reranker_model, max_length=512, device=CONFIG.embed_device)


def rerank(
    question: str,
    candidates: list[Hit],
    top_n: int | None = None,
    min_score: float | None = None,
    min_keep: int | None = None,
) -> list[Hit]:
    """Re-score `candidates` with the cross-encoder; return the best `top_n`, best first.

    Of those, chunks scoring below `min_score` (default RERANK_MIN_SCORE) are dropped, but
    at least `min_keep` (default RERANK_MIN_KEEP) are always returned.

    Returned Hits are copies whose `score` is the reranker score (0..1, sigmoid of the
    cross-encoder logit). The input Hits keep their cosine scores, so callers can still
    use those for the relevance gate.

    If the reranker can't be loaded (e.g. offline, first run), fall back to the dense
    order instead of failing the whole answer.
    """
    top_n = top_n or CONFIG.answer_topk
    min_score = CONFIG.rerank_min_score if min_score is None else min_score
    min_keep = CONFIG.rerank_min_keep if min_keep is None else min_keep
    if not candidates or not question.strip():
        return []
    try:
        model = get_reranker()
        scores = model.predict(
            [(question, h.text) for h in candidates],
            batch_size=8,
            show_progress_bar=False,
        )
    except Exception as e:  # noqa: BLE001 — any load/inference failure -> dense fallback
        log.warning("Reranker unavailable (%s); using dense order", e)
        return list(candidates[:top_n])

    rescored = [replace(h, score=float(s)) for h, s in zip(candidates, scores, strict=True)]
    rescored.sort(key=lambda h: h.score, reverse=True)
    top = rescored[:top_n]
    keep = max(min_keep, sum(1 for h in top if h.score >= min_score))
    for new_rank, h in enumerate(top[:keep], start=1):
        old_rank = next(i for i, c in enumerate(candidates, 1) if c.chunk_id == h.chunk_id)
        log.debug("rerank #%d (dense #%d) %.3f %s", new_rank, old_rank, h.score, h.citation())
    if keep < len(top):
        log.info("Rerank: kept %d of %d chunks (score >= %.2f)", keep, len(top), min_score)
    return top[:keep]
