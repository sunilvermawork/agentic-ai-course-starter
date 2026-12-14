"""Embedder — BGE via sentence-transformers. One model, loaded once, reused."""

from __future__ import annotations

import logging
from functools import lru_cache

from app.config import CONFIG

log = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_embedder():
    """Return a sentence-transformers SentenceTransformer, cached per process."""
    from sentence_transformers import SentenceTransformer

    log.info("Loading embedder %s on %s", CONFIG.embed_model, CONFIG.embed_device)
    model = SentenceTransformer(CONFIG.embed_model, device=CONFIG.embed_device)
    return model


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a batch of texts. Normalized for cosine similarity."""
    if not texts:
        return []
    model = get_embedder()
    vecs = model.encode(
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False,
    )
    return vecs.tolist()


def embed_query(text: str) -> list[float]:
    """Single-query embed. Same model as docs — do not mix."""
    return embed_texts([text])[0]
