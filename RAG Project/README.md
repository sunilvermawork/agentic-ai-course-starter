# Week 3 — "Ask Habilelabs" RAG Bot

An internal Q&A bot that answers questions grounded in a provided corpus (Habilelabs case studies + capability decks + one public dataset of your choice). Answers are cited, the bot calls a `get_project(project_id)` tool when asked about a specific project, and it remembers the last 3 turns.

> **Goal of the week:** feel the flow of loader → chunker → embedder → vector DB → retriever → reranker → prompt → LLM → tool call in your fingertips. This is not about a fancy app. Timebox each day. If you fall behind, **ship less rather than skip the eval step.**

## TL;DR — run it in 10 minutes

```bash
# 1. Install Ollama from https://ollama.com and pull models
ollama pull llama3.1:8b

# 2. Set up Python env
cd "RAG Project"
python3 -m venv .venv
source .venv/bin/activate         # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Drop your corpus into ./corpus/ (sample files already there)
make ingest

# 4. Run the demo (3 scripted questions)
make demo

# 5. Interactive UI
make ui                            # Streamlit at http://localhost:8501
# or
make serve                         # FastAPI at http://localhost:8000/docs
```

## What you are building

- Answers **factual questions** from the corpus, **with citations** (`[source:page]`).
- **Refuses politely** when the answer is not in the corpus.
- **Calls `get_project(project_id)`** when the question is about a specific project (mock JSON API in [`mock_api/projects.json`](./mock_api/projects.json)).
- **Short-term memory** — last 3 user+assistant turns in the prompt.

## Repo layout

```
RAG Project/
├── Makefile                 # all commands you'll run
├── requirements.txt         # pinned OSS deps
├── docker-compose.yml       # optional: Chroma server (local file mode works too)
├── .env.example             # copy to .env
├── app/
│   ├── config.py            # ✅ done — one source of truth
│   ├── loader.py            # ✅ done — Unstructured/Docling loader
│   ├── chunker.py           # 🛠 TODO (Day 1)
│   ├── embedder.py          # ✅ done — BGE via sentence-transformers
│   ├── vector_store.py      # ✅ done — Chroma wrapper
│   ├── retriever.py         # 🛠 TODO (Day 2)
│   ├── reranker.py          # 🛠 TODO (Day 4)
│   ├── prompt.py            # 🛠 TODO (Day 3)
│   ├── tools.py             # 🛠 TODO (Day 4) — schema done, wiring to do
│   ├── memory.py            # 🛠 TODO (Day 4) — last-3-turns buffer
│   ├── agent.py             # 🛠 TODO (Day 3-4) — glue
│   └── main.py              # ✅ done — FastAPI /ask endpoint
├── ui/streamlit_app.py      # ✅ done — single-page chat
├── scripts/
│   ├── ingest.py            # ✅ done — CLI: load → chunk → embed → store
│   └── demo.py              # ✅ done — 3 scripted questions
├── corpus/                  # drop PDFs / DOCX / MD / HTML here (gitignored)
│   ├── README.md
│   └── sample/              # synthetic samples committed for CI
├── evals/
│   ├── golden_set.jsonl     # 🛠 5 starter pairs — extend to 20 (Day 5)
│   ├── run_evals.py         # ✅ done — Ragas + heuristic scoring
│   └── reports/             # your eval runs land here
├── mock_api/projects.json   # ✅ done — the get_project tool's backing data
├── tests/                   # pytest smoke tests
├── REFLECTION.md            # 🛠 fill in on Day 5
└── .github/workflows/ci.yml # lint + tests + eval-set schema check
```

Legend: ✅ done · 🛠 TODO for you.

## Day-by-day plan

### Day 1 — Load and chunk the corpus
- Confirm the sample corpus loads: `python -c "from app.loader import load_corpus; print(len(load_corpus()))"`.
- Drop real Habilelabs materials (case studies, capability deck, TRex overview) into `corpus/`.
- **Implement `app/chunker.py`:** recursive splitter, target 500 tokens, ~10% overlap. Preserve `source` and `page` metadata on every chunk.
- Print the first 20 chunks and eyeball them: do they contain full sentences? Do they preserve headings?

### Day 2 — Embed and store
- Read `app/embedder.py` and `app/vector_store.py` (both done). Understand before you run.
- Run `make ingest` and watch the chunks land in Chroma.
- **Implement `app/retriever.py`:** `query_topk(query, k=5)` returning top-k chunks with metadata.
- Try 5 hand-written queries; read the returned chunks and confirm they're obviously relevant.

### Day 3 — The answer prompt (basic RAG)
- **Implement `app/prompt.py`:** assemble `{question, context_chunks, history}` into the final prompt. The rule in the system prompt: *"Answer only from the provided context. Cite sources by [source:page]. If the answer is not in the context, say so."*
- **Wire `app/agent.py` `answer(question)`:** retrieve → prompt → Ollama → return `{answer, citations}`.
- `make demo` should return 3 cited answers.

### Day 4 — Tool call + reranker + memory
- **Implement `app/reranker.py`:** BGE cross-encoder. Retrieve top-20 from Chroma, rerank to top-5. Compare answer quality to Day 3.
- **Implement `app/tools.py`:** `get_project(project_id)` reads [`mock_api/projects.json`](./mock_api/projects.json). Register as a native tool with LlamaIndex / Ollama tool-calling.
- **Implement `app/memory.py`:** buffer of last 3 user+assistant turns, prepended to the prompt.
- Test the two paths:
  - *"What did we do for NBFC Alpha?"* → retrieves AND calls `get_project("nbfc-alpha")`.
  - Follow-up *"How long did it take?"* → uses memory, no re-retrieval needed.

### Day 5 — Evals
- **Extend `evals/golden_set.jsonl` to 20 pairs** across the corpus (mix easy / medium / out-of-scope). Keep the schema — see [`evals/README.md`](./evals/README.md).
- `make eval` runs each question through your bot, scores with Ragas (faithfulness, answer relevance, context precision) + heuristic (citation present, refusal correct).
- Compute pass rate. Fix the top 3 failure modes. Rerun.
- **Fill in [`REFLECTION.md`](./REFLECTION.md)** (1 page, honest).

## Success criteria (grading, 70 to pass)

| Criterion | Points |
|---|---|
| Runs after `git clone` + one command | 20 |
| Cited answers with correct sources | 20 |
| Tool call works | 15 |
| Short-term memory works | 10 |
| Eval suite exists, pass rate reported | 20 |
| Reflection is honest and specific | 15 |

## Hard constraints

- **No paid LLM APIs** — no OpenAI, Anthropic, Cohere in `requirements.txt`.
- **No managed vector DBs** — no Pinecone, Weaviate Cloud.
- **Every answer cites sources** — `[source:page]` format.
- **Eval set exists before you open the PR.**

## If you finish early

- Try semantic chunking instead of recursive.
- Add hybrid search (BM25 + vector) and compare.
- Swap Llama 3.1 for Qwen 2.5 and compare.
- Add a prompt-injection detector on the input.
- *Do not add features until your eval suite catches regressions.*

## Troubleshooting

- **Ollama not found / connection refused:** start it with `ollama serve` in another terminal, confirm `ollama list` shows `llama3.1:8b`.
- **8 GB RAM laptop:** swap to `llama3.2:3b` or `qwen2.5:3b` in `.env`.
- **Chroma collection stale:** `rm -rf chroma_db/` then `make ingest`.
- **BGE download slow:** the first run downloads ~130 MB; subsequent runs are cached in `~/.cache/huggingface/`.
