# Evals — Day 5

The eval set is non-negotiable. A demo without an eval is a vibe, not a system.

## Format — `golden_set.jsonl`

One JSON object per line:

```json
{"id": "q001", "question": "...", "expected_answer_contains": ["...", "..."], "expected_sources": ["path/in/corpus"], "expected_tool_call": "get_project", "expected_refusal": false, "difficulty": "easy|medium|hard", "category": "rag|tool|refusal|followup"}
```

Field notes:
- `expected_answer_contains`: strings that MUST appear in the answer (case-insensitive substring). Keep these specific — proper nouns, numbers, phrases.
- `expected_sources`: at least one of these source paths must appear in the citations.
- `expected_tool_call`: tool name expected to be called, or `null`.
- `expected_refusal`: `true` means the bot must politely refuse (out-of-corpus questions).
- `difficulty` / `category`: for grouping the final report.

## Target coverage (20 pairs, Day 5)

| Category | Count | Notes |
|---|---|---|
| Easy RAG | 6 | Straight facts from one chunk |
| Medium RAG | 5 | Requires combining 2 chunks or multi-page context |
| Hard RAG | 2 | Numbers, tables, or cross-document reasoning |
| Tool call | 3 | Project-specific — `get_project` must fire |
| Follow-up (memory) | 2 | Second turn after a prior Q, no re-retrieval needed |
| Refusal | 2 | Out-of-corpus; polite refusal expected |

## Scoring

`run_evals.py` computes:

- **Heuristic (always):**
  - `answer_contains_pass`: all `expected_answer_contains` present → 1.0, else 0.
  - `source_pass`: any `expected_sources` appears in citations → 1.0.
  - `tool_pass`: expected tool was called (or not called, when `null`).
  - `refusal_pass`: bot refused iff `expected_refusal`.
  - `overall_pass`: all four above are 1.0.
- **Ragas (when available):**
  - `faithfulness`, `answer_relevancy`, `context_precision`.

A **run passes** when `overall_pass_rate >= 0.70`. Report mean Ragas scores alongside.

## Run

```bash
make eval
# Writes evals/reports/latest.json
# Prints a short table to stdout.
```

## When the pass rate is < 70%

Do NOT widen the golden set to inflate the number. Fix the top 3 failure modes, write about them in `REFLECTION.md`, then rerun.
