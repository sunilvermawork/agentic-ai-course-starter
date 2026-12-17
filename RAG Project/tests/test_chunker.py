"""Chunker tests. Skipped automatically when llama-index isn't installed (CI-light)."""

from __future__ import annotations

import pytest

pytest.importorskip("llama_index.core")

from app.chunker import chunk_documents  # noqa: E402
from app.loader import Document  # noqa: E402


def _doc(text: str, source: str = "a.md", page: int = 1) -> Document:
    return Document(text=text, metadata={"source": source, "page": page, "doc_type": "md"})


def test_metadata_and_citation_preserved():
    chunks = chunk_documents([_doc("Hello world. " * 10, source="sample/x.pdf", page=3)])
    assert chunks
    for c in chunks:
        assert c.metadata["source"] == "sample/x.pdf"
        assert c.metadata["page"] == 3
        assert c.metadata["chunk_id"] == c.chunk_id
        assert c.citation() == "[sample/x.pdf:3]"


def test_long_text_splits_with_overlap_and_size_limit():
    from llama_index.core.utils import get_tokenizer

    tok = get_tokenizer()
    text = " ".join(f"Sentence number {i} talks about lending." for i in range(400))
    chunks = chunk_documents([_doc(text)], chunk_size=100, chunk_overlap=10)
    assert len(chunks) > 1
    assert all(len(tok(c.text)) <= 100 for c in chunks)
    # Overlap: the end of one chunk reappears at the start of the next.
    assert chunks[0].text.split()[-1] in chunks[1].text


def test_ids_stable_and_unique_across_pages():
    docs = [_doc("Same footer text.", page=1), _doc("Same footer text.", page=2)]
    first = chunk_documents(docs)
    second = chunk_documents(docs)
    assert [c.chunk_id for c in first] == [c.chunk_id for c in second]
    assert len({c.chunk_id for c in first}) == 2


def test_empty_documents_produce_no_chunks():
    assert chunk_documents([_doc("   \n  ")]) == []
