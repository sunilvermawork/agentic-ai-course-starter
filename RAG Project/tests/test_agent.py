"""Day 3–4 tests: prompt assembly, citation cleanup, refusal gate, tool routing, memory.
No Ollama or model downloads needed — the LLM calls, reranker and embedder are stubbed,
so these run in CI."""

from __future__ import annotations

import pytest

from app import agent as agent_mod
from app import embedder
from app.agent import AskHabilelabsAgent, Route, clean_citations, is_refusal
from app.prompt import REFUSAL, SYSTEM_PROMPT, TOOL_CITATION, build_prompt
from app.vector_store import Hit

PDF = "TRex - The Agentic AI Stack Quick Overview.pdf"


def _hit(source: str, page: int, text: str = "some text", score: float = 0.8) -> Hit:
    return Hit(
        chunk_id=f"{source}{page}",
        text=text,
        metadata={"source": source, "page": page},
        score=score,
    )


HITS = [
    _hit(PDF, 6, "Langfuse is an observability tool."),
    _hit("sample/case_study_nbfc_alpha.md", 1),
]


# --- prompt -------------------------------------------------------------------------------


def test_prompt_has_context_tags_and_question():
    p = build_prompt("Which tools?", HITS)
    assert p.system == SYSTEM_PROMPT
    assert f"[S1] (source: {PDF}, page 6)\nLangfuse is an observability tool." in p.user
    assert "[S2] (source: sample/case_study_nbfc_alpha.md, page 1)" in p.user
    assert p.user.rstrip().endswith("QUESTION:\nWhich tools?")
    assert "HISTORY" not in p.user and "TOOL_RESULT" not in p.user


def test_prompt_optional_sections_in_order():
    hist = [
        {"role": "user", "content": "What did we do for NBFC Alpha?"},
        {"role": "assistant", "content": "x"},
    ]
    p = build_prompt("How long?", HITS, history=hist, tool_result={"id": "nbfc-alpha"})
    order = [p.user.index(s) for s in ("HISTORY", "CONTEXT:", "QUESTION:")]
    assert order == sorted(order)
    assert "User: What did we do for NBFC Alpha?" in p.user
    # The tool record is the first passage; the chunks follow as [S2], [S3].
    assert "[S1] (source: get_project tool, project record)\nid: nbfc-alpha" in p.user
    assert f"[S2] (source: {PDF}, page 6)" in p.user


def test_refusal_sentence_is_in_system_prompt():
    assert REFUSAL in SYSTEM_PROMPT


# --- citations ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("answer", "expected"),
    [
        ("Langfuse traces calls [S1].", [f"[{PDF}:6]"]),
        ("Both [S1, S2].", [f"[{PDF}:6]", "[sample/case_study_nbfc_alpha.md:1]"]),
        ("Both [S2][S1].", ["[sample/case_study_nbfc_alpha.md:1]", f"[{PDF}:6]"]),
        ("Both [S1 and S2].", [f"[{PDF}:6]", "[sample/case_study_nbfc_alpha.md:1]"]),
        ("Out of range [S9].", []),
    ],
)
def test_short_labels_mapped_to_source_page(answer, expected):
    cleaned, cites = clean_citations(answer, HITS)
    assert cites == expected
    assert "[S" not in cleaned


def test_exact_citations_kept_in_order():
    text = f"Langfuse [{PDF}:6]. NBFC [sample/case_study_nbfc_alpha.md:1]. Again [{PDF}:6]."
    _, cites = clean_citations(text, HITS)
    assert cites == [f"[{PDF}:6]", "[sample/case_study_nbfc_alpha.md:1]"]


@pytest.mark.parametrize(
    "tag",
    [
        f"[{PDF}, page 6]",
        f"[{PDF} : 6]",
        "[case_study_nbfc_alpha.md:1]",
        "[source: case_study_nbfc_alpha.md, page 1]",
    ],
)
def test_near_miss_citations_repaired(tag):
    cleaned, cites = clean_citations(f"Fact {tag}.", HITS)
    assert len(cites) == 1 and cites[0] in cleaned and tag not in cleaned


def test_invented_citation_dropped_but_normal_brackets_kept():
    cleaned, cites = clean_citations("Fact [made_up.pdf:9]. Optional [beta] feature.", HITS)
    assert cites == []
    assert "made_up" not in cleaned and "[beta]" in cleaned
    assert cleaned.startswith("Fact.")


def test_refusal_detection_handles_curly_apostrophe():
    assert is_refusal("I don’t have that in the current corpus.")
    assert not is_refusal("Langfuse is used for tracing.")


# --- agent.answer -------------------------------------------------------------------------


class FakeStore:
    def __init__(self, hits):
        self.hits = hits

    def query(self, question, k=5):
        return self.hits[:k]

    def count(self):
        return len(self.hits)


def _agent(monkeypatch, hits, replies, route=None):
    """Agent with stubbed LLM calls. `route(question, history)` stands in for the router
    (default: no tool call, search with the question as asked); reranking is identity."""
    calls = []

    def fake_chat(system, user):
        calls.append(user)
        return replies[len(calls) - 1]

    monkeypatch.setattr(agent_mod, "chat", fake_chat)
    monkeypatch.setattr(agent_mod, "route", route or (lambda q, h: Route(search_query=q)))
    monkeypatch.setattr(agent_mod, "rerank", lambda q, c, n: list(c[:n]))
    return AskHabilelabsAgent(store=FakeStore(hits)), calls


def test_low_relevance_refuses_without_calling_llm(monkeypatch):
    agent, calls = _agent(monkeypatch, [_hit(PDF, 3, score=0.40)], [])
    r = agent.answer("What is the capital of France?")
    assert r.refused and r.answer == REFUSAL and r.citations == [] and calls == []


def test_cited_answer(monkeypatch):
    agent, calls = _agent(monkeypatch, HITS, [f"Langfuse traces every call [{PDF}:6]."])
    r = agent.answer("Which observability tools?")
    assert not r.refused and r.citations == [f"[{PDF}:6]"] and len(calls) == 1


def _fake_embed(texts):
    # 2-d "embedding": observability-ish text vs. anything else.
    return [[1.0, 0.0] if "langfuse" in t.lower() else [0.0, 1.0] for t in texts]


def test_uncited_answer_gets_attributed_lines(monkeypatch):
    monkeypatch.setattr(embedder, "embed_texts", _fake_embed)
    agent, calls = _agent(monkeypatch, HITS[:1], ["Langfuse records every LLM call."])
    r = agent.answer("Which observability tools?")
    assert not r.refused and len(calls) == 1
    assert r.citations == [f"[{PDF}:6]"] and r.answer.endswith(f"[{PDF}:6]")


def test_uncited_unsupported_answer_is_refused(monkeypatch):
    monkeypatch.setattr(embedder, "embed_texts", _fake_embed)
    agent, _ = _agent(monkeypatch, HITS[:1], ["Paris is the capital of France, obviously."])
    r = agent.answer("Which observability tools?")
    assert r.refused and r.answer == REFUSAL and r.citations == []


def test_model_refusal_is_reported(monkeypatch):
    agent, _ = _agent(monkeypatch, HITS, [REFUSAL])
    r = agent.answer("Who founded Habilelabs?")
    assert r.refused and r.answer == REFUSAL


# --- Day 4: tool call -----------------------------------------------------------------------


def _tool_route(project_id):
    call = {"name": "get_project", "arguments": {"project_id": project_id}}
    return lambda q, h: Route(tool_calls=[call], search_query=q)


def test_tool_call_result_in_prompt_and_citable(monkeypatch):
    agent, calls = _agent(
        monkeypatch,
        HITS,
        ["The engagement took 14 weeks [S1]. Turnaround fell to 6h [S3]."],
        route=_tool_route("nbfc-alpha"),
    )
    r = agent.answer("What did we do for NBFC Alpha?")
    assert not r.refused
    assert r.tool_calls[0]["name"] == "get_project" and r.tool_calls[0]["ok"]
    assert r.tool_calls[0]["via"] == "model"
    assert "[S1] (source: get_project tool" in calls[0] and "duration_weeks: 14" in calls[0]
    assert r.citations == [TOOL_CITATION, "[sample/case_study_nbfc_alpha.md:1]"]


@pytest.mark.parametrize("tag", ["[get_project]", "[tool: get_project]", "[Tool:get_project]"])
def test_tool_tag_variants_normalized(monkeypatch, tag):
    agent, _ = _agent(monkeypatch, HITS, [f"14 weeks {tag}."], route=_tool_route("nbfc-alpha"))
    r = agent.answer("How long was NBFC Alpha?")
    assert r.citations == [TOOL_CITATION]


def test_tool_result_bypasses_relevance_gate(monkeypatch):
    # The corpus has nothing on this project, but the mock API does -> answer, don't refuse.
    agent, calls = _agent(
        monkeypatch,
        [_hit(PDF, 3, score=0.40)],
        [f"It is in progress {TOOL_CITATION}."],
        route=_tool_route("hfc-orchestrator"),
    )
    r = agent.answer("What is the status of the HFC orchestrator project?")
    assert not r.refused and r.citations == [TOOL_CITATION]
    assert "[S2]" not in calls[0]  # weak chunks are not sent, only the tool record


def test_name_match_backup_when_model_skips_tool(monkeypatch):
    agent, calls = _agent(monkeypatch, HITS, [f"14 weeks {TOOL_CITATION}."])
    r = agent.answer("What did we do for NBFC Alpha?")
    assert r.tool_calls and r.tool_calls[0]["via"] == "name_match"
    assert "get_project tool" in calls[0]


def test_unknown_project_is_logged_not_used(monkeypatch):
    agent, calls = _agent(
        monkeypatch, HITS, ["Langfuse traces calls [S1]."], route=_tool_route("x")
    )
    agent.memory.add_turn("hi", "hello")  # history -> router runs
    r = agent.answer("Which observability tools?")
    assert r.tool_calls[0]["ok"] is False and "get_project tool" not in calls[0]


def test_tool_call_for_unmentioned_project_is_rejected(monkeypatch):
    # Day 4 demo: llama3.1:8b called get_project("account-profiling-trex") for a TRex question.
    route = _tool_route("account-profiling-trex")
    agent, calls = _agent(monkeypatch, HITS, ["Langfuse traces calls [S1]."], route=route)
    agent.memory.add_turn("hi", "hello")
    r = agent.answer("Which RAG frameworks does the TRex overview list?")
    assert r.tool_calls[0]["ok"] is False and r.tool_calls[0]["result"]["error"] == "rejected"
    assert "get_project tool" not in calls[0]


def test_router_skipped_without_history_or_project(monkeypatch):
    def router(q, h):
        raise AssertionError("router should not run")

    agent, _ = _agent(monkeypatch, HITS, ["Langfuse traces calls [S1]."], route=router)
    r = agent.answer("Which observability tools?")
    assert r.citations == [f"[{PDF}:6]"] and r.tool_calls == []


def test_echoed_prompt_section_is_cut(monkeypatch):
    agent, _ = _agent(monkeypatch, HITS, ["Langfuse traces calls [S1].\n\nTOOL_RESULT:\n{...}"])
    r = agent.answer("Which observability tools?")
    assert "TOOL_RESULT" not in r.answer and r.citations == [f"[{PDF}:6]"]


def test_uncited_tool_answer_attributed_to_tool(monkeypatch):
    def embed(texts):  # lines/records mentioning weeks are "about the project duration"
        return [[1.0, 0.0] if "week" in t.lower() else [0.0, 1.0] for t in texts]

    monkeypatch.setattr(embedder, "embed_texts", embed)
    agent, _ = _agent(
        monkeypatch, HITS[:1], ["The project ran for 14 weeks."], route=_tool_route("nbfc-alpha")
    )
    r = agent.answer("How long was NBFC Alpha?")
    assert not r.refused and r.citations == [TOOL_CITATION]


# --- Day 4: memory ---------------------------------------------------------------------------


def test_follow_up_uses_history_and_rewritten_query(monkeypatch):
    seen = {}

    def router(q, history):
        seen["history"] = history
        if history:
            return Route(search_query="How long did the NBFC Alpha engagement take?")
        return Route(search_query=q)

    store_queries = []
    agent, calls = _agent(monkeypatch, HITS, ["A [S2].", "14 weeks [S2]."], route=router)
    orig = agent.store.query
    agent.store.query = lambda q, k=5: store_queries.append(q) or orig(q, k)

    agent.answer("What did we do for NBFC Alpha?")
    r = agent.answer("How long did it take?")
    assert seen["history"][0] == {"role": "user", "content": "What did we do for NBFC Alpha?"}
    assert store_queries[-1] == "How long did the NBFC Alpha engagement take?"
    assert "HISTORY" in calls[1] and "User: What did we do for NBFC Alpha?" in calls[1]
    assert r.citations == ["[sample/case_study_nbfc_alpha.md:1]"]


def test_memory_records_refusals_too(monkeypatch):
    agent, _ = _agent(monkeypatch, [_hit(PDF, 3, score=0.40)], [])
    agent.answer("What is the capital of France?")
    assert agent.memory.history()[-1] == {"role": "assistant", "content": REFUSAL}
