"""Run the eval suite over golden_set.jsonl. Produces a JSON + Markdown report.

Scoring is heuristic + (optional) Ragas. See evals/README.md for the schema.

Usage:
    python evals/run_evals.py --golden evals/golden_set.jsonl --out evals/reports/latest.json
    python evals/run_evals.py --only q012,q017      # re-run some cases (separate report)

Per case, besides the four pass/fail checks:
  - `setup_turns` (optional) are loaded into memory first, so follow-ups are tested
    without paying for an extra LLM answer.
  - only ACCEPTED tool calls count (the agent logs rejected model calls too).
  - retrieval_pass: an expected source was among the passages shown to the model
    (component check — tells "retrieval missed it" apart from "the LLM fumbled it").
  - citation_support: share of cited answer lines whose cited passage is similar
    (BGE cosine >= 0.6) to the line — a cheap, local stand-in for faithfulness.
The report is rewritten after every case, so an interrupted run keeps what it finished.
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

from app.agent import SUPPORT_MIN_SIM, AskHabilelabsAgent  # noqa: E402
from app.config import CONFIG  # noqa: E402
from app.prompt import passages  # noqa: E402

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
    retrieved: list[str] = field(default_factory=list)
    retrieval_pass: bool = False
    citation_support: float | None = None
    latency_s: float = 0.0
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
    """Names of the tool calls that actually ran. Calls the agent rejected (ok=False: unknown
    project, project not in the conversation, bad arguments) don't count."""
    names: list[str] = []
    for tc in raw:
        if isinstance(tc, str):
            names.append(tc)
        elif isinstance(tc, dict):
            if tc.get("ok") is False:
                continue
            n = tc.get("name") or tc.get("function", {}).get("name")
            if n:
                names.append(n)
    return names


def _citation_support(answer: str, shown) -> float | None:
    """Share of cited answer lines that the passage they cite actually supports."""
    import re

    from app.embedder import embed_texts

    by_tag = {h.citation(): h for h in shown}
    pairs = []
    for line in answer.splitlines():
        tags = [t for t in re.findall(r"\[[^\[\]]+\]", line) if t in by_tag]
        claim = re.sub(r"\[[^\[\]]+\]", "", line).strip(" -*•")
        if tags and len(claim) >= 15:
            pairs.append((claim, [by_tag[t].text for t in tags]))
    if not pairs:
        return None
    claims = embed_texts([c for c, _ in pairs])
    supported = 0
    for vec, (_, texts) in zip(claims, pairs, strict=True):
        sims = [sum(a * b for a, b in zip(vec, tv, strict=True)) for tv in embed_texts(texts)]
        supported += max(sims) >= SUPPORT_MIN_SIM
    return round(supported / len(pairs), 3)


def run_case(agent: AskHabilelabsAgent, case: dict) -> CaseResult:
    try:
        agent.memory.clear()
        for turn in case.get("setup_turns", []):
            agent.memory.add_turn(turn["user"], turn["assistant"])
        r = agent.answer(case["question"])
    except Exception as e:  # noqa: BLE001 — one broken case must not kill the run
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
            error=f"{type(e).__name__}: {e}",
        )

    tool_names = _normalize_tool_calls(r.tool_calls)
    a_pass = _contains_pass(r.answer, case.get("expected_answer_contains", []))
    s_pass = _source_pass(r.citations, case.get("expected_sources", []))
    t_pass = _tool_pass(tool_names, case.get("expected_tool_call"))
    f_pass = _refusal_pass(r.refused, case.get("expected_refusal", False))

    tool_record = next(
        (c["result"] for c in r.tool_calls if isinstance(c, dict) and c.get("ok")), None
    )
    shown = passages(r.hits, tool_record)
    retrieved = list(dict.fromkeys(h.citation() for h in shown))
    expected = case.get("expected_sources", [])
    r_pass = not expected or _source_pass(retrieved, expected)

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
        retrieved=retrieved,
        retrieval_pass=r_pass,
        citation_support=None if r.refused else _citation_support(r.answer, shown),
        latency_s=r.latency_s,
    )


def maybe_ragas(results: list[CaseResult], cases: list[dict]) -> dict:
    """Best-effort Ragas scoring; skipped if ragas isn't installed or the run is partial."""
    try:
        from ragas import evaluate  # noqa: F401
        from ragas.metrics import answer_relevancy, faithfulness  # noqa: F401
    except Exception as e:  # noqa: BLE001
        log.info("Skipping Ragas (%s)", e)
        return {"available": False, "reason": str(e)}

    # Ragas needs a judge LLM for every metric. On this CPU-only laptop llama3.1:8b takes
    # ~2-3 min per call, so Ragas over 20 cases would add hours; citation_support above is
    # the local, cheap stand-in. Wiring ragas.evaluate() to Ollama is future work.
    return {"available": True, "skipped": "no judge LLM wired (CPU-only); see citation_support"}


def summarize(results: list[CaseResult]) -> dict:
    n = len(results)
    if n == 0:
        return {"total": 0, "pass_rate": 0.0}
    passed = sum(1 for r in results if r.overall_pass)
    supports = [r.citation_support for r in results if r.citation_support is not None]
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
        "checks": {
            k: sum(getattr(r, k) for r in results)
            for k in (
                "answer_contains_pass",
                "source_pass",
                "tool_pass",
                "refusal_pass",
                "retrieval_pass",
            )
        },
        "mean_citation_support": round(sum(supports) / len(supports), 3) if supports else None,
        "mean_latency_s": round(sum(r.latency_s for r in results) / n, 1),
    }


def write_markdown(path: Path, report: dict, results: list[CaseResult]) -> None:
    s = report["summary"]
    lines = [
        "# Eval report — Ask Habilelabs",
        "",
        f"- Model: `{report['model']}` · reranker: `{report['reranker']}`",
        f"- **Pass rate: {s['pass_rate']:.0%} ({s['pass']}/{s['total']})** — bar is 70%",
        f"- Checks passed: {s['checks']}",
        f"- Mean citation support: {s['mean_citation_support']}",
        f"- Mean latency: {s['mean_latency_s']} s/question · total {report['elapsed_s']:.0f} s",
        "",
        "Columns: A = answer contains, S = cited source, T = tool, R = refusal,"
        " Ret = expected source was retrieved, Sup = citation support.",
        "",
        "| ID | Category | Diff | A | S | T | R | Ret | Sup | s | Result | Question |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]

    def yn(b: bool) -> str:
        return "✅" if b else "❌"

    for r in results:
        ok = "PASS" if r.overall_pass else ("ERROR" if r.error else "FAIL")
        sup = "" if r.citation_support is None else f"{r.citation_support:.2f}"
        lines.append(
            f"| {r.id} | {r.category} | {r.difficulty} | {yn(r.answer_contains_pass)} | "
            f"{yn(r.source_pass)} | {yn(r.tool_pass)} | {yn(r.refusal_pass)} | "
            f"{yn(r.retrieval_pass)} | {sup} | {r.latency_s:.0f} | {ok} | {r.question} |"
        )
    lines += ["", "## Answers", ""]
    for r in results:
        lines += [f"### {r.id} — {'PASS' if r.overall_pass else 'FAIL'}: {r.question}", ""]
        lines += [f"> {ln}" for ln in (r.answer or f"(error: {r.error})").splitlines()]
        lines += ["", f"- Citations: {r.citations}", f"- Tool calls: {r.tool_calls}"]
        lines += [f"- Retrieved: {r.retrieved}", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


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
    parser.add_argument("--only", default="", help="Comma-separated case ids to run")
    args = parser.parse_args()

    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")

    golden_path = Path(args.golden)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cases = load_golden(golden_path)
    if args.only:
        wanted = {x.strip() for x in args.only.split(",") if x.strip()}
        cases = [c for c in cases if c["id"] in wanted]
        if out_path.name == "latest.json":  # don't overwrite the full run with a partial one
            out_path = out_path.with_name("partial.json")
    print(f"Loaded {len(cases)} eval cases from {golden_path} · model {CONFIG.llm_model}")

    agent = AskHabilelabsAgent()
    results: list[CaseResult] = []
    t0 = time.perf_counter()
    report: dict = {}
    for i, c in enumerate(cases, start=1):
        r = run_case(agent, c)
        results.append(r)
        status = "PASS" if r.overall_pass else ("ERROR" if r.error else "FAIL")
        print(f"[{i}/{len(cases)}] {c['id']} {status} ({r.latency_s:.0f}s) {c['question'][:60]}")
        report = {
            "model": CONFIG.llm_model,
            "reranker": CONFIG.reranker_model if CONFIG.use_reranker else None,
            "summary": summarize(results),
            "elapsed_s": round(time.perf_counter() - t0, 2),
            "results": [asdict(x) for x in results],
        }
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        write_markdown(out_path.with_suffix(".md"), report, results)

    report["ragas"] = maybe_ragas(results, cases)
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    summary = report["summary"]
    print_table(results)
    print(f"\nPass rate: {summary['pass_rate']:.1%}  ({summary['pass']}/{summary['total']})")
    print(f"By category: {summary['by_category']}")
    print(f"Elapsed: {report['elapsed_s']:.1f}s")
    print(f"\nWrote {out_path} and {out_path.with_suffix('.md')}")

    # Non-zero exit when below bar — useful for CI.
    return 0 if summary["pass_rate"] >= 0.70 else 2


if __name__ == "__main__":
    sys.exit(main())
