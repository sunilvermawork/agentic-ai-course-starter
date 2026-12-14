"""Chunker — Day 1 TODO.

Split each Document into chunks of ~CONFIG.chunk_size tokens with CONFIG.chunk_overlap overlap.
Preserve source + page metadata on every chunk. Add a stable `chunk_id`.

The reference implementation uses LlamaIndex's SentenceSplitter (recursive).
You can swap it for SemanticSplitterNodeParser when the eval set catches boundary issues.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from app.loader import Document


@dataclass
class Chunk:
    chunk_id: str
    text: str
    metadata: dict

    @property
    def source(self) -> str:
        return self.metadata.get("source", "unknown")

    @property
    def page(self) -> int:
        return int(self.metadata.get("page", 0))

    def citation(self) -> str:
        """Format: [source:page] — this exact format is what the prompt asks the LLM to produce."""
        src = self.metadata.get("source", "unknown")
        page = self.metadata.get("page", "?")
        return f"[{src}:{page}]"


def chunk_documents(docs: list[Document]) -> list[Chunk]:
    """Split Documents into Chunks. Fill this in on Day 1.

    Expected behaviour:
    - Target ~CONFIG.chunk_size tokens per chunk, ~CONFIG.chunk_overlap token overlap.
    - Chunks keep the source Document's metadata plus a stable `chunk_id`.
    - No empty chunks.
    - Order is deterministic.

    Suggested approach (LlamaIndex):
        from llama_index.core.node_parser import SentenceSplitter
        splitter = SentenceSplitter(
            chunk_size=CONFIG.chunk_size,
            chunk_overlap=CONFIG.chunk_overlap,
        )

        chunks: list[Chunk] = []
        for doc in docs:
            for i, node_text in enumerate(splitter.split_text(doc.text)):
                md = {**doc.metadata, "chunk_index": i}
                chunks.append(Chunk(chunk_id=_hash_id(doc.source, i, node_text), text=node_text, metadata=md))
        return chunks
    """
    raise NotImplementedError("TODO (Day 1): implement chunk_documents(). See the docstring above.")


def _hash_id(source: str, idx: int, text: str) -> str:
    """Stable id — same input (source, idx, text) always produces the same id.
    This lets `make ingest` be idempotent: re-ingesting doesn't double-insert.
    """
    h = hashlib.sha1(f"{source}|{idx}|{text}".encode()).hexdigest()
    return h[:16]
