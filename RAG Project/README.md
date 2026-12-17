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

# 4. Run the demo (4 scripted questions: RAG, tool call, follow-up, refusal)
make demo

# 2–4 in one go, after cloning (inside an activated venv):
make quickstart                    # setup + .env + check-llm + ingest + demo
make check-llm                     # just check: Ollama up, LLM_MODEL pulled, answers a test prompt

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
│   ├── chunker.py           # ✅ done (Day 1) — SentenceSplitter 500/50
│   ├── embedder.py          # ✅ done — BGE via sentence-transformers
│   ├── vector_store.py      # ✅ done — Chroma wrapper
│   ├── retriever.py         # ✅ done (Day 2) — query_topk(), k=5 by default
│   ├── reranker.py          # ✅ Day 4 — bge-reranker-base, top-20 → top-5
│   ├── prompt.py            # ✅ done (Day 3) — system rules, [source:page] context, refusal sentence
│   ├── tools.py             # ✅ Day 4 — get_project + Ollama native tool calling
│   ├── memory.py            # ✅ Day 4 — last-3-turns buffer
│   ├── agent.py             # ✅ Days 3–4 — router/tool, rerank, gate, citations, memory
│   └── main.py              # ✅ done — FastAPI /ask endpoint
├── ui/streamlit_app.py      # ✅ done — single-page chat
├── scripts/
│   ├── ingest.py            # ✅ done — CLI: load → chunk → embed → store (--inspect, --reset)
│   ├── query.py             # ✅ Day 2 — test queries; score, overlap, closest line (--rerank)
│   └── demo.py              # ✅ 4 scripted questions (RAG, tool, follow-up, refusal)
├── corpus/                  # drop PDFs / DOCX / MD / HTML here (gitignored)
│   ├── README.md
│   └── sample/              # synthetic samples committed for CI
├── evals/
│   ├── golden_set.jsonl     # ✅ 20 cases: 13 RAG, 3 tool, 2 follow-up, 2 refusal
│   ├── run_evals.py         # ✅ done — Ragas + heuristic scoring
│   └── reports/             # your eval runs land here
├── mock_api/projects.json   # ✅ done — the get_project tool's backing data
├── tests/                   # pytest smoke tests
├── REFLECTION.md            # ✅ Day 5 — what worked, what didn't, eval numbers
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
  `make query` runs 5 test queries (+1 out-of-scope) and prints, per hit, the score, word overlap and the closest line, so you can see *why* it matched. `make query Q="your question"` for your own.

### Day 3 — The answer prompt (basic RAG)
- **Implement `app/prompt.py`:** assemble `{question, context_chunks, history}` into the final prompt. The rule in the system prompt: *"Answer only from the provided context. Cite sources by [source:page]. If the answer is not in the context, say so."*
- **Wire `app/agent.py` `answer(question)`:** retrieve → prompt → Ollama → return `{answer, citations}`.
- `make demo` should return 3 cited answers.

**How Day 3 is implemented here:**
- *Relevance gate:* if the best chunk's cosine similarity is below `MIN_RELEVANCE` (0.55) the bot refuses without calling the LLM. Day 2 queries: real questions scored 0.70–0.82, off-topic ~0.40.
- *Short source labels:* passages go into the prompt as `[S1]`…`[S5]`; the model cites those and code maps them back to `[source:page]`. (Copying the long tag, `llama3.1:8b` often wrote the wrong page.)
- *Citation check:* every tag must match a chunk the model was actually shown. Near-misses (`[file.pdf, page 3]`, missing folder) are repaired; invented sources are removed.
- *Partial answers:* if the context covers only part of the question, the model answers that part and says what is missing — it must not fill gaps.
- *Safety net:* no valid citation left → each answer line is matched (BGE similarity ≥ 0.6) to the chunk that supports it and tagged; if no chunk supports any line, the bot refuses rather than answer uncited.
- *Refusal:* the model must answer with the exact sentence `I don't have that in the current corpus.`; the agent detects it and sets `refused=True`.
- *LLM call:* the official `ollama` client directly (llama-index-llms-ollama 0.3.x crashes on ollama ≥ 0.4 responses), with `LLM_NUM_CTX=8192` so the context is never silently truncated.
- *Speed:* CPU-only `llama3.1:8b` takes ~2–4 min per answer (mostly reading ~2.5k prompt tokens). Use `LLM_MODEL=qwen2.5:3b` in `.env` for faster iteration.

### Day 4 — Tool call + reranker + memory
- **Implement `app/reranker.py`:** BGE cross-encoder. Retrieve top-20 from Chroma, rerank to top-5. Compare answer quality to Day 3.
- **Implement `app/tools.py`:** `get_project(project_id)` reads [`mock_api/projects.json`](./mock_api/projects.json). Register as a native tool with LlamaIndex / Ollama tool-calling.
- **Implement `app/memory.py`:** buffer of last 3 user+assistant turns, prepended to the prompt.
- Test the two paths:
  - *"What did we do for NBFC Alpha?"* → retrieves AND calls `get_project("nbfc-alpha")`.
  - Follow-up *"How long did it take?"* → uses memory, no re-retrieval needed.

**How Day 4 is implemented here** (`make demo` runs both paths plus a RAG question and a refusal):
- *Reranker:* dense top-20 (`RETRIEVER_TOPK`) → `BAAI/bge-reranker-base` cross-encoder → top-5 (`ANSWER_TOPK`). The relevance gate still uses the dense cosine score (the reranker's 0–1 scores are not calibrated the same way). If the reranker can't load, the dense order is used. `make query` with `--rerank` (`python scripts/query.py --rerank`) prints each hit's new rank next to its dense rank.
- *Tool call — Ollama native tool calling:* a short **router** call sends the question, the last 3 turns and `tools=[GET_PROJECT_SCHEMA]` (plus the list of known project ids). If `message.tool_calls` asks for `get_project`, the agent runs it and shows the record to the answer model as passage `[S1]` (source "get_project tool"); citing it produces `[tool:get_project]`.
  - *Checks on the model's calls:* `llama3.1:8b` over-calls tools (first demo run: `get_project("account-profiling-trex")` for a TRex question, and a call with no arguments for a stock-price question). A call is accepted only if the conversation mentions that project (its id or a distinctive word of its name); rejected calls are still logged in `tool_calls`.
  - *Backup:* if the question names a known project and no call was accepted, the agent calls the tool itself (`via: name_match`). A project found by the tool is answered even when the corpus has nothing on it.
  - *Router skipped* when there is no history and no project named — nothing for it to do, and it saves ~20–30 s.
- *Memory:* `ConversationMemory` keeps the last 3 user+assistant turns (`HISTORY_TURNS`), long answers clipped to 600 chars. The history goes to the router — which rewrites follow-ups into a standalone search query ("How long did it take?" → a query naming NBFC Alpha) or calls the tool for the project in question — and to the answer prompt as `HISTORY`. `POST /reset` and the UI's *Reset* button clear it.
- *Cost:* the router adds one short LLM call (~15–30 s on CPU) before an answer. It is skipped when there is no history and no project named.

### Day 5 — Evals
- **Extend `evals/golden_set.jsonl` to 20 pairs** across the corpus (mix easy / medium / out-of-scope). Keep the schema — see [`evals/README.md`](./evals/README.md).
- `make eval` runs each question through your bot, scores with Ragas (faithfulness, answer relevance, context precision) + heuristic (citation present, refusal correct).
- Compute pass rate. Fix the top 3 failure modes. Rerun.
- **Fill in [`REFLECTION.md`](./REFLECTION.md)** (1 page, honest).

**Day 5 results** (`llama3.1:8b`, CPU-only laptop; full reports in [`evals/reports/`](./evals/reports/)):

| Run | Pass rate | Change | Report |
|---|---|---|---|
| 1 | **80%** (16/20) | baseline | [`run1_baseline.md`](./evals/reports/run1_baseline.md) |
| 2 | **85%** (17/20) | + next-chunk expansion | [`latest.md`](./evals/reports/latest.md) |

- Tool calls, follow-ups and refusals: 7/7 in both runs. The expected source was retrieved for 20/20 questions.
- Failing: q004 (right answer, wrong page label), q010 (eval-type list cut across chunks), q012 (the 7 building blocks need all 7 pages). See [`REFLECTION.md`](./REFLECTION.md).
- Changes made during Day 5:
  - *Rerank score floor* (`RERANK_MIN_SCORE=0.02`, keep ≥ 2): drops chunks the cross-encoder scores near 0. This gives shorter prompts, and mean time went from ~3 min to ~90 s per question.
  - *Next-chunk expansion* (`EXPAND_NEXT=1`): the chunk following the top chunk is also sent, so a list that runs across a chunk boundary arrives whole. Fixed q009.
  - *Answer length cap* (`LLM_MAX_TOKENS=400`, router 80).
- `make eval` takes ~30 min on CPU. The report is rewritten after every question; `python evals/run_evals.py --only q004,q012` re-runs a few into `reports/partial.*`.
- **Corpus note:** the TRex PDF is internal and gitignored (see `corpus/README.md`). Put it in `corpus/` and set `CORPUS_EXCLUDE=sample/trex_stack_overview.md` in `.env` to reproduce these numbers; without it the 11 TRex questions can't pass.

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
- **`model 'llama3.1:8b' not found` but you pulled it:** two Ollama installs with different model folders. The Linux systemd service (`sudo systemctl start ollama`) keeps models in `/usr/share/ollama/.ollama/models`; a manual `ollama serve` as your user reads `~/.ollama/models`. Run only one, and check with `ollama list`.
- **8 GB RAM laptop:** swap to `llama3.2:3b` or `qwen2.5:3b` in `.env`.
- **Chroma collection stale:** `rm -rf chroma_db/` then `make ingest`.
- **BGE download slow:** the first run downloads ~130 MB; subsequent runs are cached in `~/.cache/huggingface/`.
