# TRex — The Agentic AI Stack Quick Overview (sample)

> This is a synthetic sample stand-in, committed so CI can ingest something.
> Replace with the real `TRex - The Agentic AI Stack Quick Overview.docx` once you have it.

Habilelabs' house framework for building production agents is called **TRex**. It is a 7-block picture that every agent we ship touches:

1. **Framework & Orchestration** — how the agent's control loop is structured, how tasks are decomposed, how sub-agents coordinate. House default: **Claude Agent SDK** for single-agent, **LangGraph** when we need explicit graph control.
2. **RAG (Context Grounding)** — private and fresh knowledge, retrieved at query time and injected into the prompt. Stack: **LlamaIndex** or LangChain, with **Chroma** / **Qdrant OSS** / **pgvector** for storage and a **BGE reranker** on top.
3. **Memory** — short-term (this conversation), long-term (user profile), episodic (past interactions), semantic (facts). Short-term in **Redis**; long-term in a vector DB or dedicated service (**Zep**, **Mem0**, **Letta**).
4. **Evals** — the single practice that separates a demo from production. Golden datasets, LLM-as-judge, regression testing. Tools: **Ragas**, **Promptfoo**, **Braintrust**. House rule: **no agent ships without an eval suite. Ever.**
5. **Observability** — trace-level thinking, cost per trace, tail-latency. Tools: **Langfuse** (OSS, self-hosted), **Arize Phoenix**, **LangSmith**.
6. **Guardrails** — input filters (prompt injection, PII), output filters (format, toxicity, PII scrub), tool-call guardrails (allowlists, cost limits). Tools: **Guardrails AI**, **NVIDIA NeMo Guardrails**, **Lakera Guard**.
7. **Identity, Delegation & Secrets** — workload identity (**SPIFFE/SPIRE**, IAM), per-user delegated tokens, scoped OAuth, secrets rotation (**Vault**, **AWS Secrets Manager**), policy engines (**OPA**, **Cedar**, **OpenFGA**).

## Why open-source first

Every batch member must be able to run the full stack on a developer laptop without procurement, API keys, or budget. The same stack ports to a customer air-gapped environment with zero code change around the LLM. We swap to a frontier model (Claude, GPT-4o) only when the use case genuinely needs it — and we document why.

## Default dev stack for RAG projects

- Python 3.11+
- **LLM:** Llama 3.1 8B via Ollama
- **Framework:** LlamaIndex
- **Embedder:** BAAI/bge-small-en-v1.5
- **Vector DB:** Chroma (local)
- **Reranker:** BAAI/bge-reranker-base
- **Doc parsing:** Unstructured + Docling
- **UI:** Streamlit or Gradio

## Certification path

- **L1 Concept Certified** — Week 1-2 quizzes + Week 2 one-pager.
- **L2 Build Certified** — L1 + Week 3 and Week 4 deliverables shipped.
- **L3 Production Certified** — L2 + capstone meets production bar (all 7 blocks live, eval pass rate ≥ 85%).
