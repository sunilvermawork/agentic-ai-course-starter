"""Scripted demo — 3 questions end-to-end. Smoke test for the full flow.

Covers:
  Q1: Pure RAG question (expects cited answer).
  Q2: Project-specific question (expects get_project tool call).
  Q3: Out-of-corpus question (expects polite refusal).
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agent import AskHabilelabsAgent  # noqa: E402

DEMO_QUESTIONS = [
    "What open-source stack does Habilelabs recommend for RAG projects?",
    "What did we do for NBFC Alpha?",
    "What is the current stock price of Nvidia?",  # out of corpus — expect refusal
]


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    agent = AskHabilelabsAgent()

    for i, q in enumerate(DEMO_QUESTIONS, start=1):
        print(f"\n=== Q{i}: {q}")
        try:
            r = agent.answer(q)
        except NotImplementedError as e:
            print(f"TODO: {e}")
            return 1
        print(f"Answer:    {r.answer}")
        print(f"Citations: {r.citations}")
        print(f"Tool calls: {r.tool_calls}")
        print(f"Refused:   {r.refused}")

    print("\nDone.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
