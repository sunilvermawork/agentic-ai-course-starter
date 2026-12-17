"""Tool definitions — Day 4.

`get_project(project_id)` reads mock_api/projects.json. It is registered with the LLM via
**Ollama native tool calling** (Path B): agent.py sends GET_PROJECT_SCHEMA in `tools=[...]`
and runs whatever `response.message.tool_calls` asks for (see agent.route_question).

`match_project` is a deterministic backup: if the model did not call the tool but the
question names a known project ("NBFC Alpha", "nbfc-alpha"), the agent calls it anyway.
"""

from __future__ import annotations

import json
import logging
import re
from functools import lru_cache
from pathlib import Path

from app.config import CONFIG

log = logging.getLogger(__name__)

GET_PROJECT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_project",
        "description": (
            "Fetch structured project record by project_id. "
            "Use this ONLY when the user asks about a specific project by id or by name "
            "(e.g., 'NBFC Alpha', 'nbfc-alpha', 'the Alpha project'). "
            "Returns name, client, duration_weeks, team_size, outcomes, status."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "string",
                    "description": "The project id or slug (e.g., 'nbfc-alpha').",
                }
            },
            "required": ["project_id"],
        },
    },
}


def get_project(project_id: str) -> dict:
    """Fetch a project record from the mock JSON API.

    Does fuzzy matching on `id` and on `name` (case-insensitive), so the LLM
    can pass either "nbfc-alpha" or "NBFC Alpha" and get a hit.
    """
    projects = _projects()
    needle = str(project_id).strip().lower()
    if not needle:
        return {"error": "project_not_found", "queried": project_id}
    for p in projects:
        if p["id"].lower() == needle or p["name"].lower() == needle:
            return p
    # Loose contains match as a last resort — helps when the LLM passes a near-miss.
    # (Min length so a stray "a" or "ai" doesn't match every project.)
    if len(needle) < 4:
        return {"error": "project_not_found", "queried": project_id}
    for p in projects:
        if needle in p["id"].lower() or needle in p["name"].lower():
            return p

    return {"error": "project_not_found", "queried": project_id}


@lru_cache(maxsize=1)
def _projects() -> list[dict]:
    path = Path(CONFIG.mock_api_path)
    return json.loads(path.read_text(encoding="utf-8"))["projects"]


def known_projects() -> list[tuple[str, str]]:
    """[(id, name), ...] — shown to the router model so it can pick a valid id."""
    return [(p["id"], p["name"]) for p in _projects()]


def match_project(text: str) -> str | None:
    """Return the id of a project whose id or full name appears in `text`, else None."""
    low = f" {re.sub(r'[^a-z0-9]+', ' ', text.lower())} "
    for pid, name in known_projects():
        for form in (pid, name):
            norm = re.sub(r"[^a-z0-9]+", " ", form.lower()).strip()
            if norm and f" {norm} " in low:
                return pid
    return None


# Words too generic to say which project is meant.
_GENERIC = frozenset({"agent", "agentic", "platform", "project", "the", "and"})


def projects_mentioned(text: str) -> set[str]:
    """Ids of projects whose id, or a distinctive word of whose name, appears in `text`.

    Used to check the router model's tool calls: llama3.1:8b over-calls tools (Day 4 demo:
    it called get_project for "the TRex overview" because of the id account-profiling-trex,
    and with no arguments for a stock-price question). A call is accepted only if the
    conversation actually mentions that project.
    """
    words = set(re.findall(r"[a-z0-9]+", text.lower()))
    found = set()
    for pid, name in known_projects():
        name_words = {w for w in re.findall(r"[a-z0-9]+", name.lower()) if len(w) >= 3}
        if (name_words - _GENERIC) & words or match_project(text) == pid:
            found.add(pid)
    return found


TOOLS = {"get_project": get_project}


def call_tool(name: str, arguments: dict) -> dict:
    """Run a tool the model asked for. Unknown tools / bad arguments return an error dict."""
    fn = TOOLS.get(name)
    if fn is None:
        return {"error": "unknown_tool", "name": name}
    try:
        return fn(**arguments)
    except TypeError as e:
        return {"error": "bad_arguments", "detail": str(e)}
