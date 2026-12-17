"""Scripted demo — 4 questions end-to-end, one conversation. Smoke test for the full flow.

Covers:
  Q1: Pure RAG question (expects cited answer, no tool call).
  Q2: Project-specific question (expects get_project tool call AND retrieval).
  Q3: Follow-up "How long did it take?" (expects memory to resolve "it" -> NBFC Alpha).
  Q4: Out-of-corpus question (expects polite refusal).
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agent import AskHabilelabsAgent  # noqa: E402

DEMO_QUESTIONS = [
    # The original Q1 ("What open-source stack does Habilelabs recommend...") was written for
    # the synthetic sample; the real TRex PDF lists options but never "recommends" a stack.
    "Which RAG frameworks and rerankers does the TRex overview list?",
    "What did we do for NBFC Alpha?",
    "How long did it take?",  # follow-up — only answerable with memory of Q2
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
        tools = [f"{c['name']}({c['arguments']}) via {c['via']}" for c in r.tool_calls]
        print(f"Tool calls: {tools or 'none'}")
        print(f"Refused:   {r.refused}    ({r.latency_s}s)")

    print("\nDone.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
