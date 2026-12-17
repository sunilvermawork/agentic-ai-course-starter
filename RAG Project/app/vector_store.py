"""Chroma wrapper — one collection, local persistent client.

Use via:
    store = VectorStore()
    store.upsert(chunks)
    hits = store.query("my question", k=5)
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

import chromadb

from app.chunker import Chunk
from app.config import CONFIG
from app.embedder import embed_query, embed_texts

log = logging.getLogger(__name__)


@dataclass
class Hit:
    chunk_id: str
    text: str
    metadata: dict
    score: float  # similarity, higher = better (Chroma returns distance, we invert)

    def citation(self) -> str:
        src = self.metadata.get("source", "unknown")
        page = self.metadata.get("page", "?")
        return f"[{src}:{page}]"


class VectorStore:
    def __init__(self, path: str | None = None, collection_name: str | None = None):
        self._path = path or CONFIG.chroma_path
        self._collection_name = collection_name or CONFIG.chroma_collection
        self._client = chromadb.PersistentClient(
            path=self._path,
            # Chroma 0.5 sends anonymous usage telemetry by default — keep this fully local.
            settings=chromadb.config.Settings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(
            name=self._collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        log.info(
            "Chroma collection '%s' at %s (count=%d)",
            self._collection_name,
            self._path,
            self._collection.count(),
        )

    def upsert(self, chunks: list[Chunk], batch_size: int = 256) -> None:
        """Embed and upsert. Idempotent on chunk_id."""
        if not chunks:
            return
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]
            self._collection.upsert(
                ids=[c.chunk_id for c in batch],
                documents=[c.text for c in batch],
                metadatas=[c.metadata for c in batch],
                embeddings=embed_texts([c.text for c in batch]),
            )
            log.info(
                "Upserted batch %d/%d (%d chunks)",
                (i // batch_size) + 1,
                (len(chunks) + batch_size - 1) // batch_size,
                len(batch),
            )

    def query(self, question: str, k: int = 5) -> list[Hit]:
        """Return top-k Hits ordered by descending similarity."""
        total = self.count()
        if total == 0 or k <= 0:
            return []
        res = self._collection.query(
            query_embeddings=[embed_query(question)],
            n_results=min(k, total),  # asking for more than exists makes Chroma warn
            include=["documents", "metadatas", "distances"],
        )
        hits: list[Hit] = []
        ids = res["ids"][0]
        docs = res["documents"][0]
        metas = res["metadatas"][0]
        dists = res["distances"][0]
        for cid, text, md, dist in zip(ids, docs, metas, dists, strict=False):
            # Cosine distance in [0, 2]. Convert to similarity in [-1, 1], higher=better.
            similarity = 1.0 - float(dist)
            hits.append(Hit(chunk_id=cid, text=text, metadata=md, score=similarity))
        return hits

    def next_chunk(self, hit: Hit) -> Hit | None:
        """The chunk that follows `hit` in its document: same page, chunk_index + 1, else the
        first chunk of the next page. None at the end of the document."""
        md = hit.metadata
        src, page, idx = md.get("source"), md.get("page"), md.get("chunk_index")
        if src is None or not isinstance(page, int) or not isinstance(idx, int):
            return None
        for p, i in ((page, idx + 1), (page + 1, 0)):
            res = self._collection.get(
                where={"$and": [{"source": src}, {"page": p}, {"chunk_index": i}]},
                include=["documents", "metadatas"],
            )
            if res["ids"]:
                return Hit(res["ids"][0], res["documents"][0], res["metadatas"][0], score=0.0)
        return None

    def count(self) -> int:
        return self._collection.count()

    def reset(self) -> None:
        """Dangerous — drops the collection. Used by scripts/ingest.py --reset."""
        self._client.delete_collection(self._collection_name)
        self._collection = self._client.get_or_create_collection(
            name=self._collection_name,
            metadata={"hnsw:space": "cosine"},
        )
