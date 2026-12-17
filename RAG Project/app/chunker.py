"""Chunker — Day 1.

Split each Document into chunks of ~CONFIG.chunk_size tokens with CONFIG.chunk_overlap overlap.
Preserve source + page metadata on every chunk. Add a stable `chunk_id`.

The reference implementation uses LlamaIndex's SentenceSplitter (recursive).
You can swap it for SemanticSplitterNodeParser when the eval set catches boundary issues.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from app.config import CONFIG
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


def chunk_documents(
    docs: list[Document],
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> list[Chunk]:
    """Split Documents into Chunks with LlamaIndex's recursive SentenceSplitter.

    - Target ~chunk_size tokens per chunk with ~chunk_overlap tokens of overlap
      (defaults: CONFIG.chunk_size=500, CONFIG.chunk_overlap=50, i.e. ~10%).
    - The splitter tries paragraph breaks first, then sentences, then words, so
      chunks rarely cut mid-sentence.
    - Every chunk keeps its Document's metadata (source, page, doc_type, filename)
      plus `chunk_index` (position within that page/file) and a stable `chunk_id`.
    - Empty / whitespace-only chunks are dropped; output order is deterministic.
    """
    # Imported lazily so `import app.chunker` works without llama-index (CI installs a light set).
    from llama_index.core.node_parser import SentenceSplitter

    splitter = SentenceSplitter(
        chunk_size=chunk_size or CONFIG.chunk_size,
        chunk_overlap=chunk_overlap if chunk_overlap is not None else CONFIG.chunk_overlap,
    )

    chunks: list[Chunk] = []
    seen_ids: set[str] = set()
    for doc in docs:
        page = doc.metadata.get("page", 0)
        pieces = [t.strip() for t in splitter.split_text(doc.text)]
        for i, text in enumerate(p for p in pieces if p):
            # Page is part of the id: two pages of one PDF can hold identical text.
            chunk_id = _hash_id(f"{doc.source}:{page}", i, text)
            if chunk_id in seen_ids:  # exact duplicate — Chroma rejects repeated ids in a batch
                continue
            seen_ids.add(chunk_id)
            md = {**doc.metadata, "chunk_index": i, "chunk_id": chunk_id}
            chunks.append(Chunk(chunk_id=chunk_id, text=text, metadata=md))
    return chunks


def _hash_id(source: str, idx: int, text: str) -> str:
    """Stable id — same input (source, idx, text) always produces the same id.
    This lets `make ingest` be idempotent: re-ingesting doesn't double-insert.
    """
    h = hashlib.sha1(f"{source}|{idx}|{text}".encode()).hexdigest()
    return h[:16]
