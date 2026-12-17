# Eval report — Ask Habilelabs

- Model: `llama3.1:8b` · reranker: `BAAI/bge-reranker-base`
- **Pass rate: 85% (17/20)** — bar is 70%
- Checks passed: {'answer_contains_pass': 18, 'source_pass': 19, 'tool_pass': 20, 'refusal_pass': 20, 'retrieval_pass': 20}
- Mean citation support: 0.549
- Mean latency: 81.5 s/question · total 1634 s

Columns: A = answer contains, S = cited source, T = tool, R = refusal, Ret = expected source was retrieved, Sup = citation support.

| ID | Category | Diff | A | S | T | R | Ret | Sup | s | Result | Question |
|---|---|---|---|---|---|---|---|---|---|---|---|
| q001 | rag | easy | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 87 | PASS | Which multi-agent framework does the TRex overview call the most popular in enterprise Python? |
| q002 | rag | easy | ✅ | ✅ | ✅ | ✅ | ✅ |  | 60 | PASS | Which rerankers does the TRex overview list? |
| q003 | rag | easy | ✅ | ✅ | ✅ | ✅ | ✅ | 0.00 | 70 | PASS | Which vector stores does the TRex overview mention? |
| q004 | rag | easy | ✅ | ❌ | ✅ | ✅ | ✅ | 0.00 | 131 | FAIL | What mental model does the TRex overview use to explain RAG? |
| q005 | rag | easy | ✅ | ✅ | ✅ | ✅ | ✅ | 0.00 | 85 | PASS | Which evaluation frameworks does the TRex overview list? |
| q006 | rag | easy | ✅ | ✅ | ✅ | ✅ | ✅ | 0.00 | 116 | PASS | Which open-source guardrail tools does the TRex overview name? |
| q007 | rag | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 104 | PASS | What is the difference between short-term and long-term memory for agents? |
| q008 | rag | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 107 | PASS | In the RAG flow, does the LLM call the vector database itself? Who executes the retrieval tool call? |
| q009 | rag | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 81 | PASS | What are the five pillars of observability in the TRex overview? |
| q010 | rag | medium | ❌ | ✅ | ✅ | ✅ | ✅ | 1.00 | 136 | FAIL | What types of evals does the TRex overview describe? |
| q011 | rag | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 144 | PASS | Which identity and workload-identity tools does the TRex overview recommend for agents? |
| q012 | rag | hard | ❌ | ✅ | ✅ | ✅ | ✅ | 0.83 | 133 | FAIL | What are the 7 building blocks of an AI agent according to the TRex overview? |
| q013 | rag | hard | ✅ | ✅ | ✅ | ✅ | ✅ | 0.00 | 62 | PASS | In the NBFC Alpha case study, how much did underwriting turnaround improve, and what share of standard applications passed first-pass review? |
| q014 | tool | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 0.50 | 64 | PASS | What did we do for NBFC Alpha? |
| q015 | tool | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 90 | PASS | What is the status of the HFC Agentic Orchestration Platform project? |
| q016 | tool | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 65 | PASS | Tell me about the Account Profiling Agent project. |
| q017 | followup | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 0.00 | 58 | PASS | How long did it take? |
| q018 | followup | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 0.00 | 33 | PASS | How big was the team? |
| q019 | refusal | easy | ✅ | ✅ | ✅ | ✅ | ✅ |  | 0 | PASS | What is the current stock price of Nvidia? |
| q020 | refusal | easy | ✅ | ✅ | ✅ | ✅ | ✅ |  | 0 | PASS | Who was the President of France in 2026? |

## Answers

### q001 — PASS: Which multi-agent framework does the TRex overview call the most popular in enterprise Python?

> The multi-agent framework called the most popular in enterprise Python is LangGraph. [TRex - The Agentic AI Stack Quick Overview.pdf:2]

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:2]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:2]', '[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:8]']

### q002 — PASS: Which rerankers does the TRex overview list?

> The TRex overview lists the following rerankers: 
> • Cohere Rerank, 
> • BGE, 
> • Voyage. [TRex - The Agentic AI Stack Quick Overview.pdf:3][TRex - The Agentic AI Stack Quick Overview.pdf:3]

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:3]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:3]', '[sample/case_study_nbfc_alpha.md:1]']

### q003 — PASS: Which vector stores does the TRex overview mention?

> The TRex overview mentions the following vector stores: 
> • Pinecone [TRex - The Agentic AI Stack Quick Overview.pdf:3]
> • Qdrant [TRex - The Agentic AI Stack Quick Overview.pdf:3]
> • pgvector (Postgres extension) [TRex - The Agentic AI Stack Quick Overview.pdf:3]

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:3]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:3]', '[TRex - The Agentic AI Stack Quick Overview.pdf:2]', '[TRex - The Agentic AI Stack Quick Overview.pdf:1]']

### q004 — FAIL: What mental model does the TRex overview use to explain RAG?

> The TRex overview uses the mental model of an "open-book exam" to explain RAG (Retrieval Augmented Generation). [TRex - The Agentic AI Stack Quick Overview.pdf:1]

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:1]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]', '[TRex - The Agentic AI Stack Quick Overview.pdf:2]', '[TRex - The Agentic AI Stack Quick Overview.pdf:3]', '[TRex - The Agentic AI Stack Quick Overview.pdf:7]']

### q005 — PASS: Which evaluation frameworks does the TRex overview list?

> The TRex overview lists the following evaluation frameworks:
> • Ragas
> • DeepEval
> • Promptfoo
> • TruLens
> • OpenAI Evals
> • LangSmith Evals
> • Braintrust
> • Arize Phoenix
> • Humanloop
> • Patronus
> • Confident AI
> • LangFuse Evals [TRex - The Agentic AI Stack Quick Overview.pdf:5].

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:5]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:5]', '[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:3]']

### q006 — PASS: Which open-source guardrail tools does the TRex overview name?

> The TRex overview names the following open-source guardrail tools:
> 
> • NVIDIA NeMo Guardrails
> • Guardrails AI
> • Llama Guard / Prompt Guard (Meta)
> • Presidio (Microsoft - PII redaction)
> 
> These tools are mentioned in passage [TRex - The Agentic AI Stack Quick Overview.pdf:7].

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:7]']
- Tool calls: []
- Retrieved: ['[sample/case_study_account_profiling.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:7]', '[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:6]', '[TRex - The Agentic AI Stack Quick Overview.pdf:2]']

### q007 — PASS: What is the difference between short-term and long-term memory for agents?

> Short-term memory stores information that persists within a single session, such as the current conversation and context window [TRex - The Agentic AI Stack Quick Overview.pdf:3]. It's like what you're thinking about right now. On the other hand, long-term memory stores facts, preferences, and history that persist across sessions per user [TRex - The Agentic AI Stack Quick Overview.pdf:3]. This includes things like your preferred communication method, which AskHR remembers even after the session is closed.

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:3]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:3]', '[TRex - The Agentic AI Stack Quick Overview.pdf:4]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]']

### q008 — PASS: In the RAG flow, does the LLM call the vector database itself? Who executes the retrieval tool call?

> The LLM never calls the vector database itself. It emits a tool call (JSON like {tool: 'search_knowledge', query: '...'}). The agent runtime parses that JSON, calls the actual retriever code, and returns the result back to the LLM as an observation [TRex - The Agentic AI Stack Quick Overview.pdf:2].

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:2]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:3]', '[TRex - The Agentic AI Stack Quick Overview.pdf:2]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]']

### q009 — PASS: What are the five pillars of observability in the TRex overview?

> The five pillars of observability in the TRex overview are:
> • Traces - end-to-end tree of spans for a single request [TRex - The Agentic AI Stack Quick Overview.pdf:5].
> • Metrics - aggregate counters/histograms: latency p50/p95/p99, tokens, cost, error rate, success rate [TRex - The Agentic AI Stack Quick Overview.pdf:5].
> • Logs - structured events with prompts, responses, and metadata [TRex - The Agentic AI Stack Quick Overview.pdf:5].
> • User feedback - thumbs, ratings, corrections attached to the trace [TRex - The Agentic AI Stack Quick Overview.pdf:6].
> • Evals-in-prod - online scoring on sampled traffic detects drift and quality regressions [TRex - The Agentic AI Stack Quick Overview.pdf:6].

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:5]', '[TRex - The Agentic AI Stack Quick Overview.pdf:6]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:5]', '[TRex - The Agentic AI Stack Quick Overview.pdf:6]', '[TRex - The Agentic AI Stack Quick Overview.pdf:8]']

### q010 — FAIL: What types of evals does the TRex overview describe?

> The TRex overview describes the following types of evals:
> 
> • Offline / dataset evals: run a curated golden set through the system on every change - the CI of AI. [TRex - The Agentic AI Stack Quick Overview.pdf:4]
> • Online / live evals: sample production traffic and score it continuously. [TRex - The Agentic AI Stack Quick Overview.pdf:4]
> • LLM-as-judge: a stronger reference model grades the output against a rubric. [TRex - The Agentic AI Stack Quick Overview.pdf:4]
> 
> The rest of the question is not covered.

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:4]']
- Tool calls: []
- Retrieved: ['[sample/case_study_account_profiling.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]', '[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[sample/case_study_nbfc_alpha.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:4]']

### q011 — PASS: Which identity and workload-identity tools does the TRex overview recommend for agents?

> The TRex overview recommends the following identity and workload-identity tools for agents:
> 
> • Okta / Auth0
> • Azure Entra ID
> • AWS IAM Identity Center
> • SPIFFE/SPIRE (for workload identity and zero trust)
> • Cloudflare Zero Trust
> 
> These tools are mentioned in [TRex - The Agentic AI Stack Quick Overview.pdf:8] (source: TRex - The Agentic AI Stack Quick Overview.pdf, page 8).

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:8]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:7]', '[TRex - The Agentic AI Stack Quick Overview.pdf:8]', '[sample/case_study_account_profiling.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]']

### q012 — FAIL: What are the 7 building blocks of an AI agent according to the TRex overview?

> The 7 building blocks of an AI agent are:
> • Multi-Agent Architecture & Orchestration [TRex - The Agentic AI Stack Quick Overview.pdf:1]
> • Baseline (Single-agent + tools) [TRex - The Agentic AI Stack Quick Overview.pdf:1]
> • Router / dispatcher [TRex - The Agentic AI Stack Quick Overview.pdf:1]
> • Supervisor / orchestrator [TRex - The Agentic AI Stack Quick Overview.pdf:1]
> • Hierarchical (team-of-teams) [TRex - The Agentic AI Stack Quick Overview.pdf:1]
> • Network / peer-to-peer [TRex - The Agentic AI Stack Quick Overview.pdf:1]
> • Observability [TRex - The Agentic AI Stack Quick Overview.pdf:7]
> 
> Note that the question is fully covered by the provided passages.

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:7]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:8]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]', '[TRex - The Agentic AI Stack Quick Overview.pdf:7]', '[sample/case_study_account_profiling.md:1]']

### q013 — PASS: In the NBFC Alpha case study, how much did underwriting turnaround improve, and what share of standard applications passed first-pass review?

> Underwriting turnaround time was cut from 48 hours to 6 hours [sample/case_study_nbfc_alpha.md:1]. 
> 62% of standard applications passed the agent's first-pass review with no underwriter edits [sample/case_study_nbfc_alpha.md:1].

- Citations: ['[sample/case_study_nbfc_alpha.md:1]']
- Tool calls: ['get_project']
- Retrieved: ['[tool:get_project]', '[sample/case_study_nbfc_alpha.md:1]', '[sample/case_study_account_profiling.md:1]']

### q014 — PASS: What did we do for NBFC Alpha?

> We built a single-agent assistant that reads an incoming loan file, retrieves policy sections via RAG, calls external APIs, and drafts a decision memo. The underwriter reviews and signs off. This was done to reduce the underwriting turnaround time from 48 hours to 6 hours. [sample/case_study_nbfc_alpha.md:1]
> 
> We also achieved a 62% first-pass approval rate for standard applications. [sample/case_study_nbfc_alpha.md:1]
> 
> The rest of the question is not covered by the provided passages.

- Citations: ['[sample/case_study_nbfc_alpha.md:1]']
- Tool calls: ['get_project']
- Retrieved: ['[tool:get_project]', '[sample/case_study_nbfc_alpha.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:6]']

### q015 — PASS: What is the status of the HFC Agentic Orchestration Platform project?

> The status of the HFC Agentic Orchestration Platform project is in_progress [tool:get_project].

- Citations: ['[tool:get_project]']
- Tool calls: ['get_project']
- Retrieved: ['[tool:get_project]', '[sample/case_study_nbfc_alpha.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]']

### q016 — PASS: Tell me about the Account Profiling Agent project.

> The Account Profiling Agent project was a 5-week engagement with Habilelabs' internal GTM team. The goal was to automate the process of creating pre-meeting briefs for sales reps, which previously took around 4 hours to complete. The team of 3, including a TL and 2 engineers, used Claude Sonnet 4, LlamaIndex, Apollo MCP, and Chroma to build an agent that pulls structured data from Apollo.io and enriches it with public-web sources. The output is a 1-page markdown brief that lands in a shared Google Drive folder, allowing sales reps to review and edit in just 20 minutes. The project was completed in October 2026 and handed over to the TRex sales team. [tool:get_project][sample/case_study_account_profiling.md:1]

- Citations: ['[tool:get_project]', '[sample/case_study_account_profiling.md:1]']
- Tool calls: ['get_project']
- Retrieved: ['[tool:get_project]', '[sample/case_study_account_profiling.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]']

### q017 — PASS: How long did it take?

> The project duration was 14 weeks [tool:get_project].

- Citations: ['[tool:get_project]']
- Tool calls: ['get_project']
- Retrieved: ['[tool:get_project]', '[sample/case_study_nbfc_alpha.md:1]', '[sample/case_study_account_profiling.md:1]']

### q018 — PASS: How big was the team?

> The team size was 3 [tool:get_project].

- Citations: ['[tool:get_project]']
- Tool calls: ['get_project']
- Retrieved: ['[tool:get_project]', '[sample/case_study_account_profiling.md:1]', '[sample/case_study_nbfc_alpha.md:1]']

### q019 — PASS: What is the current stock price of Nvidia?

> I don't have that in the current corpus.

- Citations: []
- Tool calls: []
- Retrieved: ['[sample/case_study_nbfc_alpha.md:1]', '[sample/case_study_account_profiling.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]', '[TRex - The Agentic AI Stack Quick Overview.pdf:6]', '[TRex - The Agentic AI Stack Quick Overview.pdf:4]']

### q020 — PASS: Who was the President of France in 2026?

> I don't have that in the current corpus.

- Citations: []
- Tool calls: []
- Retrieved: ['[sample/case_study_nbfc_alpha.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:2]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]', '[sample/case_study_account_profiling.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:3]']
