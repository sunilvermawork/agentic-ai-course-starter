"""Loader tests — stdlib only for .md/.txt, so these run in CI too."""

from __future__ import annotations

from app.loader import load_corpus, strip_repeated_lines


def _make_corpus(tmp_path):
    (tmp_path / "sample").mkdir()
    (tmp_path / "README.md").write_text("Instructions for humans.")
    (tmp_path / "real.md").write_text("Real document.")
    (tmp_path / "sample" / "fake.md").write_text("Synthetic stand-in.")
    (tmp_path / "sample" / "keep.md").write_text("Another sample.")
    return tmp_path


def test_readme_is_skipped(tmp_path):
    sources = {d.source for d in load_corpus(str(_make_corpus(tmp_path)), exclude=())}
    assert sources == {"real.md", "sample/fake.md", "sample/keep.md"}


def test_exclude_globs(tmp_path):
    root = str(_make_corpus(tmp_path))
    assert {d.source for d in load_corpus(root, exclude=("sample/fake.md",))} == {
        "real.md",
        "sample/keep.md",
    }
    assert {d.source for d in load_corpus(root, exclude=("sample/*",))} == {"real.md"}


def test_running_header_and_page_numbers_stripped():
    pages = [f"Acme Report | Internal\nPage {i}\nBody text {i} unique." for i in range(1, 6)]
    out = strip_repeated_lines(pages)
    assert out[2] == "Body text 3 unique."


def test_content_lines_differing_by_number_are_kept():
    # Regression: ignoring digits on every line once stripped real content like this.
    pages = [f"Step {i}: approve loan application number {i}" for i in range(1, 6)]
    assert strip_repeated_lines(pages) == pages


def test_short_documents_left_alone():
    pages = ["Header\nA", "Header\nB"]
    assert strip_repeated_lines(pages) == pages
