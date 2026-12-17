# Eval report — Ask Habilelabs

- Model: `llama3.1:8b` · reranker: `BAAI/bge-reranker-base`
- **Pass rate: 80% (16/20)** — bar is 70%
- Checks passed: {'answer_contains_pass': 17, 'source_pass': 19, 'tool_pass': 20, 'refusal_pass': 20, 'retrieval_pass': 20}
- Mean citation support: 0.711
- Mean latency: 95.3 s/question · total 1914 s

Columns: A = answer contains, S = cited source, T = tool, R = refusal, Ret = expected source was retrieved, Sup = citation support.

| ID | Category | Diff | A | S | T | R | Ret | Sup | s | Result | Question |
|---|---|---|---|---|---|---|---|---|---|---|---|
| q001 | rag | easy | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 96 | PASS | Which multi-agent framework does the TRex overview call the most popular in enterprise Python? |
| q002 | rag | easy | ✅ | ✅ | ✅ | ✅ | ✅ |  | 45 | PASS | Which rerankers does the TRex overview list? |
| q003 | rag | easy | ✅ | ✅ | ✅ | ✅ | ✅ | 0.00 | 88 | PASS | Which vector stores does the TRex overview mention? |
| q004 | rag | easy | ✅ | ❌ | ✅ | ✅ | ✅ | 1.00 | 148 | FAIL | What mental model does the TRex overview use to explain RAG? |
| q005 | rag | easy | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 96 | PASS | Which evaluation frameworks does the TRex overview list? |
| q006 | rag | easy | ✅ | ✅ | ✅ | ✅ | ✅ | 0.00 | 154 | PASS | Which open-source guardrail tools does the TRex overview name? |
| q007 | rag | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 105 | PASS | What is the difference between short-term and long-term memory for agents? |
| q008 | rag | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 106 | PASS | In the RAG flow, does the LLM call the vector database itself? Who executes the retrieval tool call? |
| q009 | rag | medium | ❌ | ✅ | ✅ | ✅ | ✅ | 1.00 | 87 | FAIL | What are the five pillars of observability in the TRex overview? |
| q010 | rag | medium | ❌ | ✅ | ✅ | ✅ | ✅ | 1.00 | 139 | FAIL | What types of evals does the TRex overview describe? |
| q011 | rag | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 152 | PASS | Which identity and workload-identity tools does the TRex overview recommend for agents? |
| q012 | rag | hard | ❌ | ✅ | ✅ | ✅ | ✅ | 0.75 | 132 | FAIL | What are the 7 building blocks of an AI agent according to the TRex overview? |
| q013 | rag | hard | ✅ | ✅ | ✅ | ✅ | ✅ | 0.00 | 101 | PASS | In the NBFC Alpha case study, how much did underwriting turnaround improve, and what share of standard applications passed first-pass review? |
| q014 | tool | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 0.33 | 76 | PASS | What did we do for NBFC Alpha? |
| q015 | tool | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 86 | PASS | What is the status of the HFC Agentic Orchestration Platform project? |
| q016 | tool | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 106 | PASS | Tell me about the Account Profiling Agent project. |
| q017 | followup | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 0.00 | 95 | PASS | How long did it take? |
| q018 | followup | medium | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 96 | PASS | How big was the team? |
| q019 | refusal | easy | ✅ | ✅ | ✅ | ✅ | ✅ |  | 0 | PASS | What is the current stock price of Nvidia? |
| q020 | refusal | easy | ✅ | ✅ | ✅ | ✅ | ✅ |  | 0 | PASS | Who was the President of France in 2026? |

## Answers

### q001 — PASS: Which multi-agent framework does the TRex overview call the most popular in enterprise Python?

> The multi-agent framework called the most popular in enterprise Python is LangGraph, which is a graph of agents/tools with explicit state. [TRex - The Agentic AI Stack Quick Overview.pdf:2]

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:2]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:2]', '[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:8]']

### q002 — PASS: Which rerankers does the TRex overview list?

> The TRex overview lists the following rerankers: 
> • Cohere Rerank, 
> • BGE, 
> • Voyage. [TRex - The Agentic AI Stack Quick Overview.pdf:3]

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

> The TRex overview uses the mental model of an "open-book exam" to explain RAG (Retrieval Augmented Generation). [TRex - The Agentic AI Stack Quick Overview.pdf:5]

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:5]']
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
> • Presidio (Microsoft - PII redaction) [TRex - The Agentic AI Stack Quick Overview.pdf:7].
> 
> I don't have information on other tools that might be used in the project.

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:7]']
- Tool calls: []
- Retrieved: ['[sample/case_study_account_profiling.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:7]', '[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:6]', '[TRex - The Agentic AI Stack Quick Overview.pdf:2]']

### q007 — PASS: What is the difference between short-term and long-term memory for agents?

> Short-term memory stores current conversation and scratchpad within the LLM context window, as well as native context window, LangGraph state, and framework session objects [TRex - The Agentic AI Stack Quick Overview.pdf:3]. This memory is used to remember what you told AskHR about working in India, for example. Long-term memory, on the other hand, stores facts, preferences, and history that persist across sessions per user [TRex - The Agentic AI Stack Quick Overview.pdf:3]. This includes remembering your preference for email replies over chat next week.

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:3]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:3]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]']

### q008 — PASS: In the RAG flow, does the LLM call the vector database itself? Who executes the retrieval tool call?

> The LLM never calls the vector database itself. It emits a tool call (JSON like {tool: 'search_knowledge', query: '...'}). The agent runtime parses that JSON, calls the actual retriever code, and returns the result back to the LLM as an observation [TRex - The Agentic AI Stack Quick Overview.pdf:2].

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:2]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:3]', '[TRex - The Agentic AI Stack Quick Overview.pdf:2]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]']

### q009 — FAIL: What are the five pillars of observability in the TRex overview?

> The five pillars of observability in the TRex overview are:
> • Traces - end-to-end tree of spans for a single request (LLM -> tool -> LLM...). [TRex - The Agentic AI Stack Quick Overview.pdf:5]
> • Evals-in-prod - online scoring on sampled traffic detects drift and quality regressions. [TRex - The Agentic AI Stack Quick Overview.pdf:6]
> • Cost & token observability - per feature, per user, per model. [TRex - The Agentic AI Stack Quick Overview.pdf:6]
> • Retrieval observability - which chunks were fetched, how they ranked, what got used. [TRex - The Agentic AI Stack Quick Overview.pdf:6]
> • Drift detection - input distribution, embedding distribution, output quality over time. [TRex - The Agentic AI Stack Quick Overview.pdf:6]
> 
> Note that the rest of the observability pillars are not mentioned in the provided context.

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
> These types of evals are used to ensure the quality of the AI system, particularly in production environments. [TRex - The Agentic AI Stack Quick Overview.pdf:4]

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:4]']
- Tool calls: []
- Retrieved: ['[sample/case_study_account_profiling.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]', '[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[sample/case_study_nbfc_alpha.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:4]']

### q011 — PASS: Which identity and workload-identity tools does the TRex overview recommend for agents?

> The TRex overview recommends the following identity and workload-identity tools for agents:
> 
> • SPIFFE/SPIRE for workload identity
> • mTLS
> • Service accounts
> • SSO/OIDC for humans
> • Okta / Auth0, Azure Entra ID, AWS IAM Identity Center for identity
> 
> These tools are mentioned in the section on "Identity & AuthN" in the TRex overview, specifically in the use case for AskHR authenticating the employee via Okta SSO. [TRex - The Agentic AI Stack Quick Overview.pdf:7][TRex - The Agentic AI Stack Quick Overview.pdf:8]

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:7]', '[TRex - The Agentic AI Stack Quick Overview.pdf:8]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:7]', '[TRex - The Agentic AI Stack Quick Overview.pdf:8]', '[sample/case_study_account_profiling.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]']

### q012 — FAIL: What are the 7 building blocks of an AI agent according to the TRex overview?

> The 7 building blocks of an AI agent are:
> • Multi-Agent Architecture & Orchestration [TRex - The Agentic AI Stack Quick Overview.pdf:1]
> • Retrieval & Augmentation Gateway (RAG) [TRex - The Agentic AI Stack Quick Overview.pdf:5]
> • Agents / tools [TRex - The Agentic AI Stack Quick Overview.pdf:5]
> • Observability [sample/case_study_account_profiling.md:1]
> • Security & Identity 
> • Evaluation & Feedback [TRex - The Agentic AI Stack Quick Overview.pdf:5]
> • Guardrails [TRex - The Agentic AI Stack Quick Overview.pdf:5]
> 
> Note: The passage [TRex - The Agentic AI Stack Quick Overview.pdf:5] mentions "A production agent like AskHR sits inside all seven blocks at once", implying that these 7 blocks are the fundamental components of an AI agent.

- Citations: ['[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]', '[sample/case_study_account_profiling.md:1]']
- Tool calls: []
- Retrieved: ['[TRex - The Agentic AI Stack Quick Overview.pdf:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:8]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]', '[TRex - The Agentic AI Stack Quick Overview.pdf:7]', '[sample/case_study_account_profiling.md:1]']

### q013 — PASS: In the NBFC Alpha case study, how much did underwriting turnaround improve, and what share of standard applications passed first-pass review?

> Underwriting turnaround time was cut from 48 hours to 6 hours [sample/case_study_nbfc_alpha.md:1]. 
> 62% of standard applications passed the agent's first-pass review with no underwriter edits [sample/case_study_nbfc_alpha.md:1].

- Citations: ['[sample/case_study_nbfc_alpha.md:1]']
- Tool calls: ['get_project']
- Retrieved: ['[tool:get_project]', '[sample/case_study_nbfc_alpha.md:1]', '[sample/case_study_account_profiling.md:1]']

### q014 — PASS: What did we do for NBFC Alpha?

> We built a single-agent assistant that reads an incoming loan file, retrieves the applicable policy sections via RAG, calls three external APIs, and drafts a decision memo with cited policy references. The underwriter reviews and signs off. This was done to reduce the underwriting turnaround time from 48 hours to 6 hours. [sample/case_study_nbfc_alpha.md:1]
> 
> The agent-assisted first-pass approval for standard applications was 62%. [sample/case_study_nbfc_alpha.md:1]
> 
> The deployment ran entirely inside the customer's air-gapped VPC, with no data egress. [sample/case_study_nbfc_alpha.md:1]
> 
> The rest of the outcomes and what we'd do differently are not in the retrieved passages.

- Citations: ['[sample/case_study_nbfc_alpha.md:1]']
- Tool calls: ['get_project']
- Retrieved: ['[tool:get_project]', '[sample/case_study_nbfc_alpha.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:6]']

### q015 — PASS: What is the status of the HFC Agentic Orchestration Platform project?

> The status of the HFC Agentic Orchestration Platform project is in_progress [tool:get_project].

- Citations: ['[tool:get_project]']
- Tool calls: ['get_project']
- Retrieved: ['[tool:get_project]', '[sample/case_study_nbfc_alpha.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]']

### q016 — PASS: Tell me about the Account Profiling Agent project.

> The Account Profiling Agent project was a 5-week engagement with Habilelabs' internal GTM team. The goal was to automate the process of creating pre-meeting briefs for sales reps, which previously took around 3-4 hours per target account. The team of 3 (1 TL, 2 engineers) built an agent that pulls structured data from Apollo.io, enriches it with public-web sources, and produces a 1-page markdown brief in the house template. The output is reviewed and edited by sales reps, reducing the time spent from 4 hours to 20 minutes. The project was completed in October 2026 and handed over to the TRex sales team. [tool:get_project][sample/case_study_account_profiling.md:1]

- Citations: ['[tool:get_project]', '[sample/case_study_account_profiling.md:1]']
- Tool calls: ['get_project']
- Retrieved: ['[tool:get_project]', '[sample/case_study_account_profiling.md:1]', '[TRex - The Agentic AI Stack Quick Overview.pdf:5]']

### q017 — PASS: How long did it take?

> The project duration was 14 weeks [tool:get_project].

- Citations: ['[tool:get_project]']
- Tool calls: ['get_project']
- Retrieved: ['[tool:get_project]', '[sample/case_study_nbfc_alpha.md:1]', '[sample/case_study_account_profiling.md:1]']

### q018 — PASS: How big was the team?

> The team size for the Account Profiling Agent project was 3 people [tool:get_project].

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
