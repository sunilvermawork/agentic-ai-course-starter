"""Agent — the glue. Days 3–4.

Wires retriever + reranker + tool call + memory + prompt + LLM into one
`answer(question)` call. This is the single entry point used by the FastAPI route,
the Streamlit UI, the demo and the evals.

Flow:
    1. Router  — short LLM call with tools=[get_project] (Ollama native tool calling) and the
                 last 3 turns. It either calls get_project, or rewrites a follow-up into a
                 standalone search query. Backup: if the question names a known project and
                 the model didn't call the tool, call it anyway.
    2. Retrieve — dense top-20 from Chroma (on the standalone query) -> relevance gate on the
                 best cosine score -> BGE cross-encoder rerank -> top-5.
                 Nothing relevant AND no tool result -> refuse without the answer call.
    3. Answer  — HISTORY + CONTEXT + TOOL_RESULT + QUESTION -> Ollama.
    4. Citations — [S1]-style labels mapped back to [source:page]; [tool:get_project] kept.
                 No valid citation? Match each line to its closest chunk / tool record; if
                 nothing supports the answer, refuse instead of answering uncited.
    5. Memory  — the (question, answer) turn is stored; only the last 3 turns are kept.
"""

from __future__ import annotations

import logging
import re
import time
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import PurePosixPath

from app.config import CONFIG
from app.memory import ConversationMemory
from app.prompt import REFUSAL, TOOL_CITATION, build_prompt, passages, router_system_prompt
from app.reranker import rerank
from app.retriever import expand_next, query_topk
from app.tools import (
    GET_PROJECT_SCHEMA,
    call_tool,
    get_project,
    known_projects,
    match_project,
    projects_mentioned,
)
from app.vector_store import Hit, VectorStore

log = logging.getLogger(__name__)

# A line of the answer counts as supported by a chunk when their BGE cosine similarity is at
# least this. Day 2: a chunk vs. a sentence it contains scores ~0.7+, unrelated text ~0.4.
SUPPORT_MIN_SIM = 0.6


@dataclass
class Route:
    """What the router decided: tool calls to run, and the query to retrieve with."""

    tool_calls: list[dict] = field(default_factory=list)  # [{"name": ..., "arguments": {...}}]
    search_query: str = ""


@dataclass
class AnswerResult:
    answer: str
    citations: list[str]
    hits: list[Hit] = field(default_factory=list)
    tool_calls: list[dict] = field(default_factory=list)
    refused: bool = False
    latency_s: float = 0.0


@lru_cache(maxsize=1)
def get_client():
    """Ollama client, created once per process. Imported lazily so CI doesn't need it.

    We call the official `ollama` client directly instead of llama-index's Ollama wrapper:
    llama-index-llms-ollama 0.3.x crashes on ollama>=0.4 responses ("no field 'usage'"),
    and Day 4's native tool calling uses this same client.
    """
    import ollama

    return ollama.Client(host=CONFIG.ollama_base_url, timeout=CONFIG.llm_timeout_s)


def _llm(
    messages: list[dict],
    tools: list[dict] | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
):
    resp = get_client().chat(
        model=CONFIG.llm_model,
        messages=messages,
        tools=tools,
        options={
            "num_ctx": CONFIG.llm_num_ctx,
            "temperature": CONFIG.llm_temperature if temperature is None else temperature,
            "num_predict": max_tokens or CONFIG.llm_max_tokens,
        },
    )
    log.info(
        "LLM%s: %s prompt tokens, %s answer tokens, %.1fs",
        " (router)" if tools else "",
        resp.get("prompt_eval_count"),
        resp.get("eval_count"),
        (resp.get("total_duration") or 0) / 1e9,
    )
    return resp.message


def chat(system: str, user: str) -> str:
    """The answer call: system rules + one user message (history/context/tool/question)."""
    msg = _llm([{"role": "system", "content": system}, {"role": "user", "content": user}])
    return (msg.content or "").strip()


def route(question: str, history: list[dict]) -> Route:
    """Router call — Ollama native tool calling.

    Sends the question (and the last turns, so "it" can be resolved) with
    tools=[GET_PROJECT_SCHEMA]. Returns the tool calls the model made, or — when it made
    none — its standalone rewrite of the question as the search query.
    """
    messages = [{"role": "system", "content": router_system_prompt(known_projects())}]
    messages += [{"role": t["role"], "content": t["content"]} for t in history]
    messages.append({"role": "user", "content": question})
    try:
        msg = _llm(messages, tools=[GET_PROJECT_SCHEMA], temperature=0.0, max_tokens=80)
    except Exception as e:  # noqa: BLE001 — e.g. a model without tool support
        log.warning("Router call failed (%s); no tool call, searching with the raw question", e)
        return Route(search_query=question)

    calls = [
        {"name": c.function.name, "arguments": dict(c.function.arguments or {})}
        for c in (msg.tool_calls or [])
    ]
    rewrite = (msg.content or "").strip().strip('"').strip()
    # Use the rewrite only for follow-ups, and only if it looks like a query, not an essay.
    usable = history and rewrite and len(rewrite) <= 300 and "\n" not in rewrite
    return Route(tool_calls=calls, search_query=rewrite if usable else question)


class AskHabilelabsAgent:
    """One agent per session. Keeps its own short-term memory."""

    def __init__(self, store: VectorStore | None = None):
        self.store = store or VectorStore()
        self.memory = ConversationMemory()

    def answer(self, question: str) -> AnswerResult:
        result = self._answer(question)
        self.memory.add_turn(question, result.answer)
        return result

    def _answer(self, question: str) -> AnswerResult:
        t0 = time.perf_counter()
        history = self.memory.history()

        # 1) Router: tool call and/or standalone rewrite of a follow-up. Skipped (saves a
        #    ~20-30 s LLM call) when there is nothing to resolve: no history and no project
        #    named in the question.
        conversation = " ".join([question] + [t["content"] for t in history])
        mentioned = projects_mentioned(conversation)
        needs_router = bool(history or mentioned)
        plan = route(question, history) if needs_router else Route(search_query=question)
        tool_calls, tool_result = self._run_tools(question, plan, mentioned)
        search_query = plan.search_query
        if tool_result and not history:
            search_query = question
        elif tool_result and tool_result.get("name", "").lower() not in search_query.lower():
            search_query = f"{search_query} ({tool_result['name']})"
        if search_query != question:
            log.info("Search query: %r", search_query)

        # 2) Retrieve dense top-20, gate on the best cosine score, rerank to top-5.
        candidates = query_topk(search_query, k=CONFIG.retriever_topk, store=self.store)
        top = candidates[0].score if candidates else 0.0
        relevant = top >= CONFIG.min_relevance
        if not relevant and tool_result is None:
            log.info("Refusing: best score %.3f < MIN_RELEVANCE %.2f", top, CONFIG.min_relevance)
            return AnswerResult(
                REFUSAL, [], candidates[: CONFIG.answer_topk], tool_calls, True, _since(t0)
            )
        if not relevant:
            hits = []  # the tool has the answer; weak chunks would only add noise
        elif CONFIG.use_reranker:
            hits = rerank(search_query, candidates, CONFIG.answer_topk)
            hits = expand_next(hits, self.store)
        else:
            hits = candidates[: CONFIG.answer_topk]

        # 3) Ask the LLM. The tool record (if any) is passage [S1], chunks follow.
        prompt = build_prompt(question, hits, history=history, tool_result=tool_result)
        shown = passages(hits, tool_result)
        text = _strip_echo(_normalize_tool_tags(chat(prompt.system, prompt.user)))
        extra = (TOOL_CITATION,) if tool_result else ()
        text, citations = clean_citations(text, shown, extra_allowed=extra)

        if is_refusal(text) and not citations:
            return AnswerResult(REFUSAL, [], hits, tool_calls, True, _since(t0))

        # 4) Safety net: the model answered but cited nothing valid. Attach each line to the
        #    chunk (or tool record) that supports it; if nothing supports any line -> refuse.
        if not citations:
            text, citations = attribute_citations(text, shown)
            if not citations:
                log.info("Answer not supported by any retrieved chunk — refusing")
                return AnswerResult(REFUSAL, [], hits, tool_calls, True, _since(t0))
        return AnswerResult(text, citations, hits, tool_calls, False, _since(t0))

    def _run_tools(
        self, question: str, plan: Route, mentioned: set[str]
    ) -> tuple[list[dict], dict | None]:
        """Run the router's tool calls, after checking them. Returns (call log, first record).

        A model call is accepted only if the project it resolves to is mentioned in the
        question or history (`mentioned`); llama3.1:8b otherwise calls get_project for
        unrelated questions. Backup: if the question names a project and no call was
        accepted, call it for that project (`via: name_match`).
        """
        log_entries: list[dict] = []
        result = None
        for c in plan.tool_calls:
            entry = {"name": c["name"], "arguments": c["arguments"], "via": "model"}
            out = call_tool(c["name"], c["arguments"])
            if "error" not in out and out.get("id") not in mentioned:
                out = {"error": "rejected", "reason": "project not mentioned in the conversation"}
            entry.update(ok="error" not in out, result=out)
            log.info("Tool %s(%s) -> %s", c["name"], c["arguments"], "ok" if entry["ok"] else out)
            log_entries.append(entry)
            if entry["ok"] and result is None:
                result = out

        pid = match_project(question)
        if result is None and pid:
            log.info("No accepted tool call; question names project %r", pid)
            result = get_project(pid)
            log_entries.append(
                {
                    "name": "get_project",
                    "arguments": {"project_id": pid},
                    "via": "name_match",
                    "ok": True,
                    "result": result,
                }
            )
        return log_entries, result


_TOOL_TAG = re.compile(r"\[\s*(?:tool\s*[:/]\s*)?get_project(?:\s*\(\s*[^\]]*\))?\s*\]", re.I)


_ECHO = re.compile(r"^\s*(?:CONTEXT|TOOL_RESULT|QUESTION|HISTORY)\b[^\n]*:\s*$", re.M)


def _strip_echo(text: str) -> str:
    """Cut the answer where the model starts pasting a prompt section ("TOOL_RESULT:" ...)."""
    m = _ECHO.search(text)
    return text[: m.start()].rstrip() if m and m.start() > 0 else text


def _normalize_tool_tags(text: str) -> str:
    """[get_project], [tool: get_project], [tool:get_project("x")] -> [tool:get_project]."""
    return _TOOL_TAG.sub(TOOL_CITATION, text)


def _since(t0: float) -> float:
    return round(time.perf_counter() - t0, 2)


def is_refusal(text: str) -> bool:
    norm = text.replace("’", "'").lower()
    return "don't have that in the current corpus" in norm


_BRACKET = re.compile(r"\[([^\[\]\n]{1,200})\]")
_LABELS = re.compile(r"\s*S\s*\d+(\s*(?:[,;&]|and)\s*(?:and\s+)?S?\s*\d+)*\s*", re.IGNORECASE)


def clean_citations(
    text: str, hits: list[Hit], extra_allowed: tuple[str, ...] = ()
) -> tuple[str, list[str]]:
    """Make every [..] tag in `text` point at a passage the model was actually shown.

    - Short labels from the prompt ("[S2]", "[S1, S3]") become the hits' [source:page] tags;
      a label with no matching passage (e.g. [S9] when 5 were shown) is removed.
    - Exact tags ([source:page] of a hit, or one of `extra_allowed`) are kept.
    - Near-misses are repaired: "[TRex.pdf, page 3]", "[trex.pdf : 3]", or a missing folder
      ("[case_study_nbfc_alpha.md:1]" for "sample/case_study_nbfc_alpha.md") map to the hit
      with that file name and page.
    - Tags that look like citations but match nothing are removed (invented sources).
    Returns (cleaned_text, citations in order of first use, deduplicated).
    """
    allowed = {h.citation(): h for h in hits}
    allowed.update({tag: None for tag in extra_allowed})

    def fix(m: re.Match) -> str:
        tag = m.group(0)
        if tag in allowed:
            return tag
        labels = _LABELS.fullmatch(m.group(1))
        if labels:
            idx = [int(n) - 1 for n in re.findall(r"\d+", m.group(1))]
            tags = [hits[i].citation() for i in idx if 0 <= i < len(hits)]
            if len(tags) < len(idx):
                log.info("Dropping label with no passage: %s", tag)
            return "".join(dict.fromkeys(tags))
        repaired = _repair(m.group(1), hits)
        if repaired:
            return repaired
        if _looks_like_citation(m.group(1)):
            log.info("Dropping citation not in context: %s", tag)
            return ""
        return tag  # ordinary brackets, e.g. "[optional]"

    cleaned = _BRACKET.sub(fix, text)
    cleaned = re.sub(r"[ \t]+([.,;:])", r"\1", cleaned)  # tidy "word ." left by removals
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned).strip()

    cites: list[str] = []
    for m in _BRACKET.finditer(cleaned):
        tag = m.group(0)
        if tag in allowed and tag not in cites:
            cites.append(tag)
    return cleaned, cites


def attribute_citations(text: str, hits: list[Hit]) -> tuple[str, list[str]]:
    """Fallback when the model cited nothing valid: append to each answer line the tag of the
    retrieved chunk it is most similar to (BGE cosine >= SUPPORT_MIN_SIM). Lines that no chunk
    supports stay uncited. Returns (text_with_tags, citations)."""
    from app.embedder import embed_texts

    lines = text.splitlines()
    idx = [i for i, ln in enumerate(lines) if len(re.sub(r"[\W_]+", "", ln)) >= 15]
    if not idx or not hits:
        return text, []
    line_vecs = embed_texts([lines[i] for i in idx])
    hit_vecs = embed_texts([h.text for h in hits])
    cites: list[str] = []
    for i, lv in zip(idx, line_vecs, strict=True):
        sims = [sum(a * b for a, b in zip(lv, hv, strict=True)) for hv in hit_vecs]
        best = max(range(len(hits)), key=sims.__getitem__)
        if sims[best] >= SUPPORT_MIN_SIM:
            tag = hits[best].citation()
            lines[i] = f"{lines[i].rstrip()} {tag}"
            if tag not in cites:
                cites.append(tag)
    if cites:
        log.info("Model gave no valid citation — attributed %d line(s) by similarity", len(cites))
    return "\n".join(lines), cites


def _repair(inner: str, hits: list[Hit]) -> str | None:
    low = inner.lower()
    nums = re.findall(r"\d+", inner.rsplit(".", 1)[-1] if "." in inner else inner)
    candidates = []
    for h in hits:
        src = str(h.metadata.get("source", ""))
        name = PurePosixPath(src).name.lower()
        stem = PurePosixPath(src).stem.lower()
        if name and (name in low or (len(stem) > 6 and stem in low)):
            candidates.append(h)
    if not candidates:
        return None
    if nums:  # prefer the hit whose page matches the number in the tag
        page_match = [h for h in candidates if str(h.metadata.get("page")) == nums[-1]]
        if page_match:
            return page_match[0].citation()
    pages = {h.citation() for h in candidates}
    return candidates[0].citation() if len(pages) == 1 else None


def _looks_like_citation(inner: str) -> bool:
    low = inner.lower()
    return any(ext in low for ext in (".pdf", ".md", ".docx", ".html", ".txt", "source")) or bool(
        re.search(r":\s*\d+\s*$", inner)
    )


def _extract_citations(text: str) -> list[str]:
    """Pull `[source:page]` tokens out of the answer. Order preserved, deduped."""
    seen: list[str] = []
    for m in re.findall(r"\[([^\[\]]+:[^\[\]]+)\]", text):
        tag = f"[{m}]"
        if tag not in seen:
            seen.append(tag)
    return seen
