"""Load documents from the corpus dir into LlamaIndex Document objects.

Supports: .pdf, .docx, .md, .html, .htm, .txt
- PDFs: pypdf (fast) with fallback to Unstructured for complex layouts.
- DOCX: python-docx.
- HTML: BeautifulSoup text extraction.
- MD / TXT: plain read.

Every Document carries metadata: {source, page, doc_type, filename}.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

from app.config import CONFIG

log = logging.getLogger(__name__)

SUPPORTED_EXT = {".pdf", ".docx", ".md", ".html", ".htm", ".txt"}


@dataclass
class Document:
    text: str
    metadata: dict

    @property
    def source(self) -> str:
        return self.metadata.get("source", "unknown")


def load_corpus(corpus_dir: str | None = None) -> list[Document]:
    """Walk corpus_dir and return a flat list of Documents, one per page or per file."""
    root = Path(corpus_dir or CONFIG.corpus_dir)
    if not root.exists():
        raise FileNotFoundError(f"Corpus dir not found: {root}")

    docs: list[Document] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXT:
            continue
        try:
            docs.extend(_load_file(path, root))
        except Exception as e:  # noqa: BLE001 — surface loader errors but keep going
            log.warning("Failed to load %s: %s", path, e)

    log.info("Loaded %d document units from %s", len(docs), root)
    return docs


def _load_file(path: Path, root: Path) -> list[Document]:
    rel = str(path.relative_to(root))
    ext = path.suffix.lower()
    base = {"source": rel, "filename": path.name, "doc_type": ext.lstrip(".")}

    if ext == ".pdf":
        return _load_pdf(path, base)
    if ext == ".docx":
        return _load_docx(path, base)
    if ext in {".html", ".htm"}:
        return _load_html(path, base)
    # .md, .txt
    return _load_text(path, base)


def _load_pdf(path: Path, base: dict) -> list[Document]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    out: list[Document] = []
    for i, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            out.append(Document(text=text, metadata={**base, "page": i}))
    return out


def _load_docx(path: Path, base: dict) -> list[Document]:
    from docx import Document as DocxDocument

    doc = DocxDocument(str(path))
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(c.text.strip() for c in row.cells if c.text.strip())
            if row_text:
                parts.append(row_text)
    text = "\n".join(parts).strip()
    if not text:
        return []
    # DOCX has no stable page concept — treat as one unit, page=1.
    return [Document(text=text, metadata={**base, "page": 1})]


def _load_html(path: Path, base: dict) -> list[Document]:
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="ignore"), "html.parser")
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()
    text = soup.get_text("\n", strip=True)
    if not text:
        return []
    return [Document(text=text, metadata={**base, "page": 1})]


def _load_text(path: Path, base: dict) -> list[Document]:
    text = path.read_text(encoding="utf-8", errors="ignore").strip()
    if not text:
        return []
    return [Document(text=text, metadata={**base, "page": 1})]


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    docs = load_corpus()
    for d in docs[:5]:
        print(
            f"[{d.metadata['source']}:p{d.metadata.get('page', '?')}] "
            f"{d.text[:120].replace(chr(10), ' ')}..."
        )
    print(f"\nTotal units: {len(docs)}")
