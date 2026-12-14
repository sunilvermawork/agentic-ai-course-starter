# Contributing (Participant Submission Flow)

Every weekly deliverable ships as a Pull Request on **your fork**.

## The flow

```bash
# One-time
gh repo fork habilelabs/agentic-ai-course-starter --clone
cd agentic-ai-course-starter

# Per week
git checkout -b week3-<your-github-handle>
# ... build, commit ...
git push -u origin week3-<your-github-handle>
gh pr create --base main --head week3-<your-github-handle> \
  --title "Week 3 — Ask Habilelabs — <your name>" \
  --body-file "RAG Project/REFLECTION.md"
```

Then paste the PR link in `#trex-team` on Slack.

## PR must contain

- All source code for the week's project.
- `README.md` updated with install + run instructions (so a colleague can clone and run).
- `evals/golden_set.jsonl` (Week 3: 20 Q&A pairs; Week 4: 30; Capstone: ≥ 40).
- `evals/reports/latest.json` — saved eval run.
- `REFLECTION.md` — 1 page, filled in.
- A Loom (or similar) demo link in the PR description.

## Grading rubric (Week 3)

| Criterion | Points |
|-----------|--------|
| Runs after `git clone` + one command | 20 |
| Cited answers with correct sources | 20 |
| Tool call works | 15 |
| Short-term memory works | 10 |
| Eval suite exists, pass rate reported | 20 |
| Reflection is honest and specific | 15 |
| **Pass mark** | **70 / 100** |

Pass = L1 Build Certified for Week 3.

## Hard "no"s

- No paid LLM APIs in `requirements.txt` (OpenAI, Anthropic, Cohere).
- No managed vector DBs (Pinecone, Weaviate Cloud).
- No commits of API keys, tokens, or `.env` files.
- No answers without citations.
- No deliverable without an eval set.

## Code style

- `make lint` and `make test` must be green before you open the PR.
- Format: `ruff format` (configured in `pyproject.toml`).
- Keep the diff scoped to your week's folder.
