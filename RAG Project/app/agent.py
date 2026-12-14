"""Agent — the glue. Days 3–4.

Wires retriever + reranker + prompt + LLM + tool call + memory into one
`answer(question)` call. This is the single entry point used by both the
FastAPI route and the Streamlit UI.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

from app.memory import ConversationMemory
from app.vector_store import Hit, VectorStore

log = logging.getLogger(__name__)


@dataclass
class AnswerResult:
    answer: str
    citations: list[str]
    hits: list[Hit] = field(default_factory=list)
    tool_calls: list[dict] = field(default_factory=list)
    refused: bool = False


class AskHabilelabsAgent:
    """One agent per session. Keeps its own short-term memory."""

    def __init__(self, store: VectorStore | None = None):
        self.store = store or VectorStore()
        self.memory = ConversationMemory()

    def answer(self, question: str) -> AnswerResult:
        """Produce a cited answer for `question`. TODO (Day 3+4): fill this in.

        Suggested shape — Day 3 version (no tool, no rerank):

            from app.retriever import query_topk
            from app.prompt import build_prompt, SYSTEM_PROMPT
            from llama_index.llms.ollama import Ollama

            hits = query_topk(question, k=CONFIG.answer_topk, store=self.store)
            prompt = build_prompt(question, hits, history=self.memory.history())
            llm = Ollama(model=CONFIG.llm_model, base_url=CONFIG.ollama_base_url, request_timeout=120.0)
            resp = llm.complete(f"{prompt.system}\\n\\n{prompt.user}")
            text = str(resp).strip()

            self.memory.add_user(question)
            self.memory.add_assistant(text)

            return AnswerResult(answer=text, citations=_extract_citations(text), hits=hits)

        Day 4 additions:
        - Swap query_topk for the reranker-aware version.
        - Give the LLM the `get_project` tool. If it emits a tool_call, execute it,
          put the result in `tool_result`, call build_prompt again with it,
          then ask the LLM to answer.
        - Detect refusal (model answered "I don't have that in the current corpus.")
          and set `refused=True`; skip memory add on refusal if you prefer.
        """
        raise NotImplementedError(
            "TODO (Day 3+4): wire retriever -> prompt -> Ollama -> (tool) -> response."
        )


def _extract_citations(text: str) -> list[str]:
    """Pull `[source:page]` tokens out of the answer. Order preserved, deduped."""
    import re

    seen: list[str] = []
    for m in re.findall(r"\[([^\[\]]+:[^\[\]]+)\]", text):
        tag = f"[{m}]"
        if tag not in seen:
            seen.append(tag)
    return seen
