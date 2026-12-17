# Eval report — Ask Habilelabs

- Model: `llama3.1:8b` · reranker: `BAAI/bge-reranker-base`
- **Pass rate: 100% (2/2)** — bar is 70%
- Checks passed: {'answer_contains_pass': 2, 'source_pass': 2, 'tool_pass': 2, 'refusal_pass': 2, 'retrieval_pass': 2}
- Mean citation support: 1.0
- Mean latency: 70.3 s/question · total 141 s

Columns: A = answer contains, S = cited source, T = tool, R = refusal, Ret = expected source was retrieved, Sup = citation support.

| ID | Category | Diff | A | S | T | R | Ret | Sup | s | Result | Question |
|---|---|---|---|---|---|---|---|---|---|---|---|
| q001 | rag | easy | ✅ | ✅ | ✅ | ✅ | ✅ | 1.00 | 96 | PASS | Which multi-agent framework does the TRex overview call the most popular in enterprise Python? |
| q002 | rag | easy | ✅ | ✅ | ✅ | ✅ | ✅ |  | 45 | PASS | Which rerankers does the TRex overview list? |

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
