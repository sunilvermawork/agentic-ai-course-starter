# Case Study — NBFC Alpha (sample)

> Synthetic sample case study. Replace with real Habilelabs case studies once dropped into `corpus/`.

**Client:** Alpha Finance Corp (sample stand-in)
**Domain:** Non-banking financial company (NBFC) — consumer lending
**Engagement length:** 14 weeks
**Team size:** 6 (1 TL, 3 engineers, 1 product, 1 compliance SME)
**Status:** Completed Jun 2026

## Problem

Alpha's underwriting turnaround time for a standard consumer loan was 48 hours. Each application required an underwriter to read 4–8 policy documents, cross-check 3 external data sources, and write a decision memo. This was a staffing-bound process — adding volume meant adding headcount.

## What we built

A single-agent assistant that reads an incoming loan file, retrieves the applicable policy sections via RAG, calls three external APIs through tools (credit bureau, income verification, collateral registry), and drafts a decision memo with cited policy references. The underwriter reviews and signs off.

## Technical approach

- **Framework:** LangGraph, single-agent with explicit tool-call graph.
- **RAG:** LlamaIndex + Chroma (deployed inside Alpha's VPC), BGE reranker.
- **LLM:** Llama 3.1 8B served via Ollama on a shared GPU inside the customer's VPC. No data egress.
- **Guardrails:** Guardrails AI for PII scrubbing in the drafted memo; tool-call allowlist on the credit bureau endpoint.
- **Observability:** Langfuse self-hosted. Every trace inspectable by the compliance team.
- **Evals:** Golden set of 60 historical applications with known outcomes. Pass rate ≥ 90% required before each deployment.

## Outcomes

- Underwriting turnaround cut from 48 hours to 6 hours.
- 62% of standard applications passed the agent's first-pass review with no underwriter edits.
- Zero data egress — deployment ran entirely inside the customer's air-gapped VPC.
- Eval suite running in CI caught 3 regressions during the engagement; none reached production.

## What we'd do differently

- Start the eval set on Day 1, not Week 3. We spent a week rebuilding the golden set once the agent shape stabilised.
- Add a semantic chunker earlier — our recursive chunker split a policy table across chunks and caused one false-negative.
