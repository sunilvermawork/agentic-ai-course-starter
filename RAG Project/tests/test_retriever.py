"""Retriever tests against a real (temporary) Chroma, with a tiny fake embedder.

No model download: we swap BGE for a bag-of-words vector, so these run in CI too.
"""

from __future__ import annotations

import math

import pytest

from app import vector_store as vs
from app.chunker import Chunk
from app.retriever import query_topk

VOCAB = ["nbfc", "alpha", "lending", "observability", "langfuse", "memory", "france"]


def _fake_embed(text: str) -> list[float]:
    low = text.lower()
    vec = [float(low.count(w)) for w in VOCAB] + [0.01]  # tiny constant avoids zero vectors
    norm = math.sqrt(sum(x * x for x in vec))
    return [x / norm for x in vec]


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(vs, "embed_texts", lambda texts: [_fake_embed(t) for t in texts])
    monkeypatch.setattr(vs, "embed_query", _fake_embed)
    s = vs.VectorStore(path=str(tmp_path / "chroma"), collection_name="test")
    s.upsert(
        [
            Chunk("c1", "NBFC Alpha lending case study.", {"source": "nbfc.md", "page": 1}),
            Chunk("c2", "Observability with Langfuse traces.", {"source": "trex.pdf", "page": 6}),
            Chunk(
                "c3", "Short-term memory keeps the last turns.", {"source": "trex.pdf", "page": 3}
            ),
        ]
    )
    return s


def test_best_match_first_with_metadata(store):
    hits = query_topk("What did we do for NBFC Alpha lending?", k=2, store=store)
    assert [h.chunk_id for h in hits][0] == "c1"
    assert hits[0].citation() == "[nbfc.md:1]"
    assert hits[0].score >= hits[1].score


def test_k_larger_than_store_returns_all(store):
    assert len(query_topk("langfuse observability", k=50, store=store)) == 3


def test_blank_question_returns_nothing(store):
    assert query_topk("   ", store=store) == []


def test_upsert_is_idempotent(store):
    store.upsert([Chunk("c1", "NBFC Alpha lending case study.", {"source": "nbfc.md", "page": 1})])
    assert store.count() == 3


# --- Day 5: neighbour expansion ------------------------------------------------------------


def test_expand_next_adds_following_chunk_once():
    from app.retriever import expand_next
    from app.vector_store import Hit

    def h(cid, page, idx):
        return Hit(cid, cid, {"source": "f.pdf", "page": page, "chunk_index": idx}, 0.5)

    a, b, c = h("a", 5, 0), h("b", 5, 1), h("c", 6, 0)

    class Store:
        def next_chunk(self, hit):
            return {"a": b, "b": c}.get(hit.chunk_id)

    assert [x.chunk_id for x in expand_next([a], Store(), 1)] == ["a", "b"]
    assert [x.chunk_id for x in expand_next([a, b], Store(), 1)] == ["a", "b"]  # no dupes
    assert [x.chunk_id for x in expand_next([a], Store(), 0)] == ["a"]
    assert [x.chunk_id for x in expand_next([a], object(), 1)] == ["a"]  # store w/o support
