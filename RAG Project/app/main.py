"""FastAPI entry point. Single /ask endpoint, single global agent instance.

Run locally:
    make serve
    # or: uvicorn app.main:app --reload --port 8000

Try it:
    curl -X POST http://localhost:8000/ask -H 'content-type: application/json' \
         -d '{"question": "What did we do for NBFC Alpha?"}'
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.agent import AskHabilelabsAgent
from app.vector_store import VectorStore

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger(__name__)

# One agent per process keeps memory across /ask calls.
# For multi-user you'd key by session_id — out of scope for Week 3.
_agent: AskHabilelabsAgent | None = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    global _agent
    store = VectorStore()
    if store.count() == 0:
        log.warning("Vector store is empty — run `make ingest` before asking questions.")
    _agent = AskHabilelabsAgent(store=store)
    yield
    _agent = None


app = FastAPI(
    title="Ask Habilelabs",
    version="0.1.0",
    description="Week 3 — RAG Q&A bot over Habilelabs corpus.",
    lifespan=lifespan,
)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class AskResponse(BaseModel):
    answer: str
    citations: list[str]
    refused: bool = False
    tool_calls: list[dict] = Field(default_factory=list)


@app.get("/health")
def health() -> dict:
    assert _agent is not None
    return {"ok": True, "chunks": _agent.store.count()}


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest) -> AskResponse:
    if _agent is None:
        raise HTTPException(503, "Agent not ready")
    try:
        result = _agent.answer(req.question)
    except NotImplementedError as e:
        raise HTTPException(501, f"Not implemented yet — {e}") from e
    return AskResponse(
        answer=result.answer,
        citations=result.citations,
        refused=result.refused,
        tool_calls=result.tool_calls,
    )


@app.post("/reset")
def reset_memory() -> dict:
    """Clear short-term memory. Useful for eval runs."""
    if _agent is None:
        raise HTTPException(503, "Agent not ready")
    _agent.memory.clear()
    return {"ok": True}
