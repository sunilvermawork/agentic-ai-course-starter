"""Day 4 unit tests: memory buffer, reranker, get_project helpers. No model downloads."""

from __future__ import annotations

import pytest

from app import reranker as reranker_mod
from app.memory import MAX_CHARS, ConversationMemory
from app.tools import call_tool, get_project, match_project
from app.vector_store import Hit

# --- memory -------------------------------------------------------------------------------


def test_memory_keeps_last_three_turns():
    m = ConversationMemory(max_turns=3)
    for i in range(5):
        m.add_turn(f"q{i}", f"a{i}")
    h = m.history()
    assert len(m) == 3 and len(h) == 6
    assert [t["content"] for t in h] == ["q2", "a2", "q3", "a3", "q4", "a4"]
    assert [t["role"] for t in h] == ["user", "assistant"] * 3


def test_memory_clips_long_messages_and_clears():
    m = ConversationMemory(max_turns=3)
    m.add_turn("q", "x" * 5000)
    assert len(m.history()[1]["content"]) == MAX_CHARS
    m.clear()
    assert m.history() == []


# --- reranker -----------------------------------------------------------------------------


def _hits():
    return [
        Hit("a", "unrelated", {"source": "f.pdf", "page": 1}, 0.80),
        Hit("b", "the answer", {"source": "f.pdf", "page": 2}, 0.70),
        Hit("c", "kind of related", {"source": "f.pdf", "page": 3}, 0.60),
    ]


class FakeCrossEncoder:
    def predict(self, pairs, **_):
        return [{"the answer": 0.9, "kind of related": 0.5}.get(t, 0.1) for _, t in pairs]


def test_rerank_reorders_and_keeps_input_scores(monkeypatch):
    monkeypatch.setattr(reranker_mod, "get_reranker", lambda: FakeCrossEncoder())
    cands = _hits()
    out = reranker_mod.rerank("q", cands, top_n=2)
    assert [h.chunk_id for h in out] == ["b", "c"]
    assert out[0].score == pytest.approx(0.9)
    assert [h.score for h in cands] == [0.80, 0.70, 0.60]  # dense scores untouched


def test_rerank_falls_back_to_dense_order(monkeypatch):
    def boom():
        raise OSError("offline")

    monkeypatch.setattr(reranker_mod, "get_reranker", boom)
    assert [h.chunk_id for h in reranker_mod.rerank("q", _hits(), top_n=2)] == ["a", "b"]


def test_rerank_empty():
    assert reranker_mod.rerank("q", [], top_n=5) == []


# --- tools --------------------------------------------------------------------------------


@pytest.mark.parametrize("pid", ["nbfc-alpha", "NBFC Alpha", " nbfc-alpha ", "alpha"])
def test_get_project_matches(pid):
    assert get_project(pid)["id"] == "nbfc-alpha"


@pytest.mark.parametrize("pid", ["nvidia", "", "a"])
def test_get_project_not_found(pid):
    assert get_project(pid)["error"] == "project_not_found"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("What did we do for NBFC Alpha?", "nbfc-alpha"),
        ("status of nbfc-alpha", "nbfc-alpha"),
        ("Tell me about the Account Profiling Agent", "account-profiling-trex"),
        ("Which RAG frameworks does TRex list?", None),
        ("How long did it take?", None),
    ],
)
def test_match_project(text, expected):
    assert match_project(text) == expected


def test_call_tool_errors():
    assert call_tool("delete_everything", {})["error"] == "unknown_tool"
    assert call_tool("get_project", {"id": "x"})["error"] == "bad_arguments"
    assert call_tool("get_project", {"project_id": "nbfc-alpha"})["name"] == "NBFC Alpha"
