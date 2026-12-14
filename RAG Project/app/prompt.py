"""Prompt assembly — Day 3 TODO.

The prompt is code. Version it, test it, review it.

Rules the SYSTEM prompt must enforce:
  1. Answer ONLY from the provided context.
  2. Cite every claim as [source:page].
  3. If the answer is not in the context, refuse politely and say so.
  4. Keep answers concise — this is a tool, not a chatbot.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.vector_store import Hit

SYSTEM_PROMPT = """\
You are "Ask Habilelabs", an internal Q&A assistant for Habilelabs engineers.

Rules — follow all of them:
1. Answer ONLY from the CONTEXT block below. Do not use outside knowledge.
2. Cite every factual claim as [source:page] using the exact source paths shown in the context.
3. If the answer is not in the context, reply exactly: "I don't have that in the current corpus." and stop.
4. Keep answers under 150 words. Prefer bullet points for lists.
5. Never invent project names, dates, metrics, or client names.

When you receive tool results in a `TOOL_RESULT` block, treat that structured data as ground truth and cite it as [tool:get_project].
"""


@dataclass
class PromptParts:
    system: str
    user: str


def build_prompt(
    question: str,
    hits: list[Hit],
    history: list[dict] | None = None,
    tool_result: dict | None = None,
) -> PromptParts:
    """Assemble the final prompt. Fill this in on Day 3.

    Suggested shape of `user` message:

        HISTORY (last 3 turns, newest last):
        <role>: <text>
        ...

        CONTEXT:
        [source:page] <chunk text>
        [source:page] <chunk text>
        ...

        TOOL_RESULT (if a tool ran):
        <pretty-printed JSON>

        QUESTION:
        <the user's current question>

    Return PromptParts(system=SYSTEM_PROMPT, user=<assembled text>).

    Hints:
    - History: format as "User: ..." / "Assistant: ..." lines.
    - Context: include EVERY hit the retriever returned; let the LLM pick.
    - Tool result: only include when non-None.
    """
    raise NotImplementedError("TODO (Day 3): implement build_prompt(). See the docstring above.")
