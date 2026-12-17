"""Single source of truth for runtime config. Reads from env (via .env)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

HERE = Path(__file__).resolve().parent.parent  # RAG Project/


def _env(key: str, default: str) -> str:
    return os.getenv(key, default)


def _env_bool(key: str, default: bool) -> bool:
    val = os.getenv(key)
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(key: str, default: int) -> int:
    try:
        return int(os.getenv(key, str(default)))
    except ValueError:
        return default


def _env_float(key: str, default: float) -> float:
    try:
        return float(os.getenv(key, str(default)))
    except ValueError:
        return default


@dataclass(frozen=True)
class Config:
    # Ollama / LLM
    ollama_base_url: str = _env("OLLAMA_BASE_URL", "http://localhost:11434")
    llm_model: str = _env("LLM_MODEL", "llama3.1:8b")
    # Ollama's num_ctx. 5 chunks x ~500 tokens + rules + history ≈ 3–4k tokens; if this is
    # smaller than the prompt, Ollama silently drops the start of it (i.e. the context).
    llm_num_ctx: int = _env_int("LLM_NUM_CTX", 8192)
    llm_temperature: float = _env_float("LLM_TEMPERATURE", 0.1)  # low = stick to the context
    llm_timeout_s: float = _env_float("LLM_TIMEOUT_S", 300.0)  # CPU-only 8B can be slow
    # Cap on answer length (Ollama num_predict). 150 words ~ 200 tokens; the cap only stops
    # a looping generation from running on (Ollama shifts the context instead of stopping).
    llm_max_tokens: int = _env_int("LLM_MAX_TOKENS", 400)

    # Refusal gate: if the best retrieved chunk scores below this cosine similarity, refuse
    # without calling the LLM. Day 2: real questions scored 0.70–0.82, off-topic ~0.40.
    min_relevance: float = _env_float("MIN_RELEVANCE", 0.55)

    # Embedding
    embed_model: str = _env("EMBED_MODEL", "BAAI/bge-small-en-v1.5")
    embed_device: str = _env("EMBED_DEVICE", "cpu")

    # Reranker
    reranker_model: str = _env("RERANKER_MODEL", "BAAI/bge-reranker-base")
    use_reranker: bool = _env_bool("USE_RERANKER", True)
    # After reranking, drop chunks the cross-encoder scores below this (0..1), keeping at
    # least RERANK_MIN_KEEP. Fewer, better chunks = shorter prompt = faster on CPU.
    # Day 4: off-topic chunks scored ~0.000-0.01, relevant ones 0.1-0.99.
    rerank_min_score: float = _env_float("RERANK_MIN_SCORE", 0.02)
    rerank_min_keep: int = _env_int("RERANK_MIN_KEEP", 2)
    # Add the next chunk (in document order) after each of the top-N chunks, so a list
    # that runs past a chunk boundary reaches the model whole. 0 = off.
    expand_next: int = _env_int("EXPAND_NEXT", 1)

    # Vector store
    chroma_path: str = _env("CHROMA_PATH", str(HERE / "chroma_db"))
    chroma_collection: str = _env("CHROMA_COLLECTION", "ask_habilelabs")

    # Retrieval / chunking
    retriever_topk: int = _env_int("RETRIEVER_TOPK", 20)
    answer_topk: int = _env_int("ANSWER_TOPK", 5)
    chunk_size: int = _env_int("CHUNK_SIZE", 500)
    chunk_overlap: int = _env_int("CHUNK_OVERLAP", 50)

    # Memory
    history_turns: int = _env_int("HISTORY_TURNS", 3)

    # Paths
    corpus_dir: str = _env("CORPUS_DIR", str(HERE / "corpus"))
    # Comma-separated globs, relative to corpus_dir, that the loader skips.
    # e.g. "sample/trex_stack_overview.md" once the real TRex PDF is in corpus/.
    corpus_exclude: tuple[str, ...] = tuple(
        p.strip() for p in _env("CORPUS_EXCLUDE", "").split(",") if p.strip()
    )
    mock_api_path: str = _env("MOCK_API_PATH", str(HERE / "mock_api" / "projects.json"))


CONFIG = Config()
