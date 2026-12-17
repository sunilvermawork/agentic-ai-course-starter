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
import re
from collections import Counter
from dataclasses import dataclass
from fnmatch import fnmatch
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


def load_corpus(
    corpus_dir: str | None = None, exclude: tuple[str, ...] | None = None
) -> list[Document]:
    """Walk corpus_dir and return a flat list of Documents, one per page or per file.

    Files whose path (relative to corpus_dir) matches a glob in `exclude`
    (default: CONFIG.corpus_exclude, from CORPUS_EXCLUDE in .env) are skipped.
    """
    root = Path(corpus_dir or CONFIG.corpus_dir)
    if not root.exists():
        raise FileNotFoundError(f"Corpus dir not found: {root}")
    patterns = CONFIG.corpus_exclude if exclude is None else exclude

    docs: list[Document] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXT:
            continue
        if path.stem.lower() == "readme":  # folder instructions, not knowledge
            continue
        rel = path.relative_to(root).as_posix()
        if any(fnmatch(rel, pat) for pat in patterns):
            log.info("Excluded by CORPUS_EXCLUDE: %s", rel)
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
    pages = strip_repeated_lines([page.extract_text() or "" for page in reader.pages])
    out: list[Document] = []
    for i, text in enumerate(pages, start=1):
        text = text.strip()
        if text:
            out.append(Document(text=text, metadata={**base, "page": i}))
    return out


def strip_repeated_lines(pages: list[str], min_pages: int = 3, ratio: float = 0.6) -> list[str]:
    """Drop running headers/footers: lines that repeat on >= `ratio` of the pages.

    Lines are compared exactly, except page-number-like lines (at most 2 words once digits
    are removed, e.g. "Page 3", "3 / 8"), where digits are ignored so they match across pages.
    Without this, every page's first chunk starts with the same header, and the embedder
    matches on it (Day 2 queries ranked header-only chunks 2nd–5th).
    """
    if len(pages) < min_pages:
        return pages

    def key(line: str) -> str:
        norm = " ".join(line.split()).lower()
        no_digits = re.sub(r"\d+", "#", norm)
        if no_digits != norm and len(re.sub(r"[#/|\-]", " ", no_digits).split()) <= 2:
            return no_digits
        return norm

    counts: Counter[str] = Counter()
    for text in pages:
        counts.update({key(ln) for ln in text.splitlines() if ln.strip()})
    repeated = {k for k, n in counts.items() if n >= ratio * len(pages)}
    return ["\n".join(ln for ln in t.splitlines() if key(ln) not in repeated) for t in pages]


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
