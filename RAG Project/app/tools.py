"""Tool definitions — Day 4 TODO wiring.

The `get_project` tool is fully implemented (reads mock_api/projects.json).
Your job: register it with the LLM so the model can CHOOSE to call it when the
question is about a specific project.

Two paths — pick ONE:

Path A — LlamaIndex FunctionTool + ReActAgent (recommended):
    from llama_index.core.tools import FunctionTool
    PROJECT_TOOL = FunctionTool.from_defaults(
        fn=get_project,
        name="get_project",
        description="Fetch structured project record by project_id. "
                    "Use when the user asks about a SPECIFIC project by name or id.",
    )
    # In agent.py, pass [PROJECT_TOOL] to a ReActAgent.

Path B — Ollama native tool calling:
    tools = [{
        "type": "function",
        "function": {
            "name": "get_project",
            "description": "...",
            "parameters": {
                "type": "object",
                "properties": {"project_id": {"type": "string"}},
                "required": ["project_id"],
            },
        },
    }]
    # Pass to the Ollama chat call; inspect response.message.tool_calls.
"""

from __future__ import annotations

import json
import logging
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
    path = Path(CONFIG.mock_api_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    projects: list[dict] = data["projects"]

    needle = project_id.strip().lower()
    for p in projects:
        if p["id"].lower() == needle or p["name"].lower() == needle:
            return p
    # Loose contains match as a last resort — helps when the LLM passes a near-miss.
    for p in projects:
        if needle in p["id"].lower() or needle in p["name"].lower():
            return p

    return {"error": "project_not_found", "queried": project_id}
