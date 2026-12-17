"""Day 2 — try retrieval by hand and see WHY each chunk matched.

Usage:
    python scripts/query.py                       # the 5 Day-2 test queries (+1 out-of-scope)
    python scripts/query.py "your question" -k 5  # any question(s)
    python scripts/query.py --rerank               # Day 4: dense top-20 -> reranked top-k

For every hit it prints:
  - rank, cosine similarity score, [source:page], chunk_id
  - the query words that also appear in the chunk (lexical overlap)
  - the chunk sentence closest to the query (by the same BGE embedder)
A high score with little word overlap means the embedder matched on meaning, not keywords.
"""

from __future__ import annotations

import argparse
import logging
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import CONFIG  # noqa: E402
from app.reranker import rerank  # noqa: E402
from app.retriever import query_topk  # noqa: E402

DEFAULT_QUERIES = [
    "What are the 7 building blocks of an AI agent?",
    "Which tools are used for observability of LLM apps?",
    "How long did the NBFC Alpha engagement take and what was the outcome?",
    "What is the difference between short-term and long-term memory for agents?",
    "How do guardrails protect against prompt injection?",
    # Out of scope — watch how LOW the best score is. Useful for Day 3 refusals.
    "What is the capital of France?",
]

_STOPWORDS = (
    "a an the of for and or to in on at by with from is are was were be been what which who "
    "how why when where do does did this that these those it its as can i we you our your "
    "about into than between vs"
)
_STOP = frozenset(_STOPWORDS.split())


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9][a-z0-9.\-]*", text.lower()) if w not in _STOP}


def _best_sentence(question: str, text: str) -> str:
    from app.embedder import embed_query, embed_texts

    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if len(s.strip()) > 20]
    if not sents:
        return text[:160]
    q = embed_query(question)
    vecs = embed_texts(sents)
    best = max(range(len(sents)), key=lambda i: sum(a * b for a, b in zip(q, vecs[i], strict=True)))
    return sents[best][:200]


def show(question: str, k: int, use_rerank: bool = False) -> None:
    if use_rerank:
        dense = query_topk(question, k=CONFIG.retriever_topk)
        dense_rank = {h.chunk_id: i for i, h in enumerate(dense, start=1)}
        hits = rerank(question, dense, k)
    else:
        hits = query_topk(question, k=k)
    print(f"\n=== Q: {question}")
    if not hits:
        print("  (no hits — run `make ingest` first)")
        return
    qwords = _words(question)
    for rank, h in enumerate(hits, start=1):
        overlap = sorted(qwords & _words(h.text))
        moved = f" (dense #{dense_rank[h.chunk_id]})" if use_rerank else ""
        print(f"  {rank}{moved}. score={h.score:.3f}  {h.citation()}  id={h.chunk_id}")
        print(f"     word overlap: {', '.join(overlap) if overlap else '(none — semantic match)'}")
        print(f"     closest line: {_best_sentence(question, h.text)!r}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Query Chroma and explain each match")
    parser.add_argument("questions", nargs="*", help="Questions (default: the Day-2 test set)")
    parser.add_argument("-k", type=int, default=CONFIG.answer_topk, help="Hits per question")
    parser.add_argument("--rerank", action="store_true", help="Rerank dense top-20 (Day 4)")
    args = parser.parse_args()

    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    for q in args.questions or DEFAULT_QUERIES:
        show(q, args.k, args.rerank)
    return 0


if __name__ == "__main__":
    sys.exit(main())
