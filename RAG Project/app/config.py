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


@dataclass(frozen=True)
class Config:
    # Ollama / LLM
    ollama_base_url: str = _env("OLLAMA_BASE_URL", "http://localhost:11434")
    llm_model: str = _env("LLM_MODEL", "llama3.1:8b")

    # Embedding
    embed_model: str = _env("EMBED_MODEL", "BAAI/bge-small-en-v1.5")
    embed_device: str = _env("EMBED_DEVICE", "cpu")

    # Reranker
    reranker_model: str = _env("RERANKER_MODEL", "BAAI/bge-reranker-base")
    use_reranker: bool = _env_bool("USE_RERANKER", True)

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
    mock_api_path: str = _env("MOCK_API_PATH", str(HERE / "mock_api" / "projects.json"))


CONFIG = Config()
