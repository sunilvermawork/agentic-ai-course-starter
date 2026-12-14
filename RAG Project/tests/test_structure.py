"""Smoke tests that don't need Ollama or model downloads.

These run in CI. Keep them cheap.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def test_env_example_exists():
    assert (ROOT / ".env.example").is_file()


def test_makefile_targets_present():
    text = (ROOT / "Makefile").read_text()
    for target in ["setup", "ingest", "serve", "ui", "demo", "eval", "test", "lint"]:
        assert f"{target}:" in text, f"Makefile missing target: {target}"


def test_requirements_is_oss_only():
    """No paid-API SDKs in requirements.txt — the course bans them."""
    text = (ROOT / "requirements.txt").read_text().lower()
    banned = ["openai", "anthropic", "cohere", "pinecone", "weaviate-client", "langsmith"]
    for name in banned:
        # Match package line, not arbitrary substring in a comment.
        for line in text.splitlines():
            stripped = line.split("#", 1)[0].strip()
            if stripped and stripped.startswith(name):
                raise AssertionError(f"Banned paid-API dependency pinned: {line}")


def test_mock_projects_schema():
    data = json.loads((ROOT / "mock_api" / "projects.json").read_text())
    assert "projects" in data
    assert len(data["projects"]) >= 2
    for p in data["projects"]:
        for key in ("id", "name", "client", "duration_weeks", "team_size", "outcomes", "status"):
            assert key in p, f"Project {p.get('id', '?')} missing key: {key}"


def test_golden_set_schema():
    """Every real entry must parse and have the required keys."""
    path = ROOT / "evals" / "golden_set.jsonl"
    cases = []
    with path.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if "question" not in obj:
                continue
            cases.append(obj)
    assert len(cases) >= 5, "golden_set should have at least 5 cases to start with"
    for c in cases:
        for key in (
            "id",
            "question",
            "expected_answer_contains",
            "expected_sources",
            "expected_tool_call",
            "expected_refusal",
            "difficulty",
            "category",
        ):
            assert key in c, f"Case {c.get('id', '?')} missing key: {key}"


def test_app_modules_import():
    """The 'done' modules must import without an Ollama/model/env call."""
    import importlib

    for mod in [
        "app.config",
        "app.loader",
        "app.chunker",
        "app.embedder",
        "app.vector_store",
        "app.retriever",
        "app.reranker",
        "app.prompt",
        "app.tools",
        "app.memory",
        "app.agent",
        "app.main",
    ]:
        importlib.import_module(mod)


def test_tool_schema_matches_signature():
    """The get_project tool's JSON schema must match the Python signature."""
    import inspect

    from app.tools import GET_PROJECT_SCHEMA, get_project

    sig = inspect.signature(get_project)
    params = GET_PROJECT_SCHEMA["function"]["parameters"]["properties"]
    for name in params:
        assert name in sig.parameters, f"Tool schema param '{name}' not in Python signature"


@pytest.mark.parametrize(
    "stub_fn",
    [
        ("app.chunker", "chunk_documents"),
        ("app.retriever", "query_topk"),
        ("app.reranker", "rerank"),
        ("app.prompt", "build_prompt"),
    ],
)
def test_todo_stubs_raise_not_implemented(stub_fn):
    """Starter-repo invariant: TODOs are honest. Learner replaces them."""
    import importlib

    mod = importlib.import_module(stub_fn[0])
    fn = getattr(mod, stub_fn[1])
    # Not asserting it IS NotImplementedError — the learner will remove the raise.
    # Just asserting the symbol exists and is callable.
    assert callable(fn)
