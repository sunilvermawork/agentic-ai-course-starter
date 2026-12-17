"""Day 5: the eval set and the runner's scoring helpers. No Ollama needed."""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))

import run_evals  # noqa: E402


def test_golden_set_has_20_cases_with_target_mix():
    cases = run_evals.load_golden(ROOT / "evals" / "golden_set.jsonl")
    assert len(cases) == 20
    assert len({c["id"] for c in cases}) == 20
    cats = Counter(c["category"] for c in cases)
    assert cats["refusal"] >= 2 and cats["followup"] >= 2 and cats["tool"] >= 3
    for c in cases:
        if c["category"] == "followup":
            assert c.get("setup_turns"), f"{c['id']} needs a prior turn"


def test_rejected_tool_calls_do_not_count():
    raw = [
        {"name": "get_project", "ok": False, "via": "model"},
        {"name": "get_project", "ok": True, "via": "name_match"},
    ]
    assert run_evals._normalize_tool_calls(raw) == ["get_project"]
    assert run_evals._tool_pass(run_evals._normalize_tool_calls(raw[:1]), None)


def test_contains_and_source_checks():
    assert run_evals._contains_pass("LangGraph is popular", ["langgraph"])
    assert not run_evals._contains_pass("CrewAI", ["LangGraph"])
    assert run_evals._source_pass(["[x.pdf:3]"], ["x.pdf:3", "y.md"])
    assert not run_evals._source_pass(["[x.pdf:2]"], ["x.pdf:3"])
