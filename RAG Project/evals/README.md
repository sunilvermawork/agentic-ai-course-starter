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
- `setup_turns` (optional, added here): `[{"user": "...", "assistant": "..."}]` loaded into memory before the question — how follow-up cases are tested without an extra LLM answer.
- `note` (optional): where in the corpus the answer is, or why the case is hard.

`expected_sources` entries are matched as substrings of the citations, so `"TRex - The Agentic AI Stack Quick Overview.pdf:3"` checks the **page**, not just the file. `"tool:get_project"` matches a citation of the tool record.

**The corpus behind this set:** `TRex - The Agentic AI Stack Quick Overview.pdf` (8 pages, internal, gitignored — put it in `corpus/`), plus `corpus/sample/case_study_nbfc_alpha.md` and `case_study_account_profiling.md`, with `CORPUS_EXCLUDE=sample/trex_stack_overview.md`. Without the PDF, the 11 TRex cases can't pass.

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
  - Only tool calls the agent **accepted** count — calls it rejected (project not in the conversation, bad arguments) are logged but don't satisfy or break `tool_pass`.
- **Diagnostics (not part of `overall_pass`):**
  - `retrieval_pass`: an expected source was among the passages shown to the model. Separates "retrieval missed it" from "the LLM fumbled it".
  - `citation_support`: share of cited answer lines whose cited passage is similar to the line (BGE cosine ≥ 0.6) — a cheap local stand-in for faithfulness.
  - `latency_s` per case.
- **Ragas (when available):**
  - `faithfulness`, `answer_relevancy`, `context_precision`.
  - *Not run here:* every Ragas metric needs a judge LLM call, and on this CPU-only laptop `llama3.1:8b` takes 2–3 min per call. (The pinned `ragas` 0.2 also fails to import against the installed `langchain_community`.) `citation_support` is the local substitute.

A **run passes** when `overall_pass_rate >= 0.70`. Report mean Ragas scores alongside.

## Run

```bash
make eval
# Writes evals/reports/latest.json and latest.md (per-question table + every answer),
# rewritten after each case so an interrupted run keeps its progress.
python evals/run_evals.py --only q012,q017   # re-run some cases -> reports/partial.*
```

## When the pass rate is < 70%

Do NOT widen the golden set to inflate the number. Fix the top 3 failure modes, write about them in `REFLECTION.md`, then rerun.
