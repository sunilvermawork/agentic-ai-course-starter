"""Run the eval suite over golden_set.jsonl. Produces a JSON report.

Scoring is heuristic + (optional) Ragas. See evals/README.md for the schema.

Usage:
    python evals/run_evals.py --golden evals/golden_set.jsonl --out evals/reports/latest.json
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agent import AskHabilelabsAgent  # noqa: E402

log = logging.getLogger(__name__)


@dataclass
class CaseResult:
    id: str
    question: str
    category: str
    difficulty: str
    answer: str
    citations: list[str]
    tool_calls: list[str]
    refused: bool
    answer_contains_pass: bool
    source_pass: bool
    tool_pass: bool
    refusal_pass: bool
    overall_pass: bool
    ragas: dict[str, float] = field(default_factory=dict)
    error: str | None = None


def load_golden(path: Path) -> list[dict]:
    out: list[dict] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            # Skip meta/TODO entries (they start with "_").
            if "question" not in obj:
                continue
            out.append(obj)
    return out


def _contains_pass(answer: str, needles: list[str]) -> bool:
    if not needles:
        return True
    low = answer.lower()
    return all(n.lower() in low for n in needles)


def _source_pass(citations: list[str], expected: list[str]) -> bool:
    if not expected:
        return True
    joined = " ".join(citations).lower()
    return any(e.lower() in joined for e in expected)


def _tool_pass(tool_calls: list[str], expected: str | None) -> bool:
    if expected is None:
        return len(tool_calls) == 0
    return expected in tool_calls


def _refusal_pass(refused: bool, expected: bool) -> bool:
    return refused == expected


def _normalize_tool_calls(raw: list[Any]) -> list[str]:
    names: list[str] = []
    for tc in raw:
        if isinstance(tc, str):
            names.append(tc)
        elif isinstance(tc, dict):
            n = tc.get("name") or tc.get("function", {}).get("name")
            if n:
                names.append(n)
    return names


def run_case(agent: AskHabilelabsAgent, case: dict) -> CaseResult:
    try:
        agent.memory.clear()
        r = agent.answer(case["question"])
    except NotImplementedError as e:
        return CaseResult(
            id=case["id"],
            question=case["question"],
            category=case.get("category", "?"),
            difficulty=case.get("difficulty", "?"),
            answer="",
            citations=[],
            tool_calls=[],
            refused=False,
            answer_contains_pass=False,
            source_pass=False,
            tool_pass=False,
            refusal_pass=False,
            overall_pass=False,
            error=str(e),
        )

    tool_names = _normalize_tool_calls(r.tool_calls)
    a_pass = _contains_pass(r.answer, case.get("expected_answer_contains", []))
    s_pass = _source_pass(r.citations, case.get("expected_sources", []))
    t_pass = _tool_pass(tool_names, case.get("expected_tool_call"))
    f_pass = _refusal_pass(r.refused, case.get("expected_refusal", False))

    return CaseResult(
        id=case["id"],
        question=case["question"],
        category=case.get("category", "?"),
        difficulty=case.get("difficulty", "?"),
        answer=r.answer,
        citations=r.citations,
        tool_calls=tool_names,
        refused=r.refused,
        answer_contains_pass=a_pass,
        source_pass=s_pass,
        tool_pass=t_pass,
        refusal_pass=f_pass,
        overall_pass=all([a_pass, s_pass, t_pass, f_pass]),
    )


def maybe_ragas(results: list[CaseResult], cases: list[dict]) -> dict:
    """Best-effort Ragas scoring; skipped if ragas isn't installed or the run is partial."""
    try:
        from ragas import evaluate  # noqa: F401
        from ragas.metrics import answer_relevancy, faithfulness  # noqa: F401
    except Exception as e:  # noqa: BLE001
        log.info("Skipping Ragas (%s)", e)
        return {"available": False, "reason": str(e)}

    # Keeping this as a placeholder — plugging Ragas in needs an eval LLM wired to Ollama.
    # The learner can enable it after Day 4 is working.
    return {"available": True, "note": "wire ragas.evaluate() with your Ollama LLM in Day 5+"}


def summarize(results: list[CaseResult]) -> dict:
    n = len(results)
    if n == 0:
        return {"total": 0, "pass_rate": 0.0}
    passed = sum(1 for r in results if r.overall_pass)
    by_cat: dict[str, dict[str, int]] = {}
    for r in results:
        d = by_cat.setdefault(r.category, {"total": 0, "pass": 0})
        d["total"] += 1
        d["pass"] += 1 if r.overall_pass else 0
    return {
        "total": n,
        "pass": passed,
        "pass_rate": round(passed / n, 3),
        "by_category": by_cat,
    }


def print_table(results: list[CaseResult]) -> None:
    print(f"\n{'ID':<6} {'CAT':<10} {'DIF':<7} {'A':<2}{'S':<2}{'T':<2}{'R':<2} OK   Question")
    print("-" * 100)
    for r in results:

        def _x(b: bool) -> str:
            return "." if b else "x"

        ok = "PASS" if r.overall_pass else ("ERR " if r.error else "FAIL")
        q = r.question[:60].replace("\n", " ")
        print(
            f"{r.id:<6} {r.category:<10} {r.difficulty:<7} "
            f"{_x(r.answer_contains_pass)} {_x(r.source_pass)} "
            f"{_x(r.tool_pass)} {_x(r.refusal_pass)} {ok} {q}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run RAG evals")
    parser.add_argument("--golden", default="evals/golden_set.jsonl")
    parser.add_argument("--out", default="evals/reports/latest.json")
    args = parser.parse_args()

    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")

    golden_path = Path(args.golden)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cases = load_golden(golden_path)
    print(f"Loaded {len(cases)} eval cases from {golden_path}")

    agent = AskHabilelabsAgent()
    results: list[CaseResult] = []
    t0 = time.perf_counter()
    for c in cases:
        results.append(run_case(agent, c))
    dur = time.perf_counter() - t0

    summary = summarize(results)
    print_table(results)
    print(f"\nPass rate: {summary['pass_rate']:.1%}  ({summary['pass']}/{summary['total']})")
    print(f"By category: {summary['by_category']}")
    print(f"Elapsed: {dur:.1f}s")

    report = {
        "summary": summary,
        "elapsed_s": round(dur, 2),
        "results": [asdict(r) for r in results],
        "ragas": maybe_ragas(results, cases),
    }
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nWrote {out_path}")

    # Non-zero exit when below bar — useful for CI.
    return 0 if summary["pass_rate"] >= 0.70 else 2


if __name__ == "__main__":
    sys.exit(main())
