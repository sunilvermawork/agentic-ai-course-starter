# Habilelabs Agentic AI Course — Starter Repo

Starter scaffold for the Habilelabs 5-week Agentic AI upskilling program (TRex). One repo per participant, forked from this org template.

> **Program owner:** Nikhil Khandelwal · VP, AI Engineering, Habilelabs
> **Cohort:** TRex Agentic AI batches (self-paced, 5 weeks, ~8 hours/week)

## How to use this repo

1. **Fork** this repo into your personal GitHub account.
2. **Clone your fork** locally.
3. For each hands-on week, work inside that week's folder on a branch named `week<N>-<your-handle>`.
4. Open a **Pull Request into your own fork's `main`** when the week's deliverable is ready.
5. Paste the PR link in the **TRex Team Channel** for coach review.

```bash
gh repo fork habilelabs/agentic-ai-course-starter --clone
cd agentic-ai-course-starter
git checkout -b week3-<your-handle>
```

## Weekly folders

| Week | Folder | Deliverable |
|------|--------|-------------|
| 1 | — (reading + assessment) | 1-page note + Week 1 assessment |
| 2 | — (reading + one-pager) | Agent design one-pager |
| 3 | [`RAG Project/`](./RAG%20Project/) | "Ask Habilelabs" RAG bot with citations, tool call, memory, 20-pair eval set |
| 4 | `agent-project/` *(scaffolded in Week 4)* | Support Ticket Triager agent |
| 5 | `capstone/` *(scaffolded in Week 5)* | Capstone — all 7 TRex blocks |

## Stack

100% open source. No paid APIs, no managed vector DBs, no cloud LLMs.

- **LLM:** Llama 3.1 8B (or Qwen 2.5 7B) via [Ollama](https://ollama.com)
- **Framework:** [LlamaIndex](https://docs.llamaindex.ai/)
- **Embedder:** [BAAI/bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5)
- **Vector DB:** [Chroma](https://www.trychroma.com/)
- **Reranker:** [BAAI/bge-reranker-base](https://huggingface.co/BAAI/bge-reranker-base)
- **Doc parsing:** [Unstructured](https://docs.unstructured.io/) + [Docling](https://github.com/DS4SD/docling)
- **UI:** Streamlit / Gradio / FastAPI — pick one, don't over-invest

## Certification levels

- **L1 — Concept Certified:** Week 1-2 quizzes + Week 2 one-pager.
- **L2 — Build Certified:** L1 + Week 3 and Week 4 ship + capstone review.
- **L3 — Production Certified:** L2 + capstone meets the production bar (all 7 blocks live, eval pass rate ≥ 85%, clean guardrails, clean traces, real secrets handling).

## Support

- **Issues:** Open a GitHub issue on this template for program-level questions only.

See [CONTRIBUTING.md](./CONTRIBUTING.md) for the fork → branch → PR flow and submission rules.

## License

MIT. See [LICENSE](./LICENSE).
