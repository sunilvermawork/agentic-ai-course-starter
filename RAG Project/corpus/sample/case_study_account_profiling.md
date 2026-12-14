# Case Study — Account Profiling Agent (sample)

> Synthetic sample stand-in for the real Account Profiling SOP document.

**Client:** Habilelabs internal (GTM / sales enablement)
**Engagement length:** 5 weeks
**Team size:** 3 (1 TL, 2 engineers)
**Status:** Completed Oct 2026, handed over to the TRex sales team

## Problem

Habilelabs sales reps were spending 3–4 hours per target account preparing a pre-meeting brief: company overview, recent news, buying signals, likely stakeholders, competitor footprint, past interactions. The output was inconsistent across reps, and roughly half the briefs never got used because the meeting rescheduled.

## What we built

An account profiling agent that takes a company name or domain, pulls structured data from Apollo.io, enriches with public-web sources, and produces a 1-page markdown brief in the house template. Output lands in a shared Google Drive folder; Slack posts a link. The sales rep spends ~20 minutes reviewing and editing instead of 4 hours researching.

## Technical approach

- **Framework:** Claude Agent SDK, single agent + tools (no sub-agents).
- **Tools:** Apollo MCP server, custom public-web fetcher with Readability extraction, Google Drive writer.
- **RAG:** Local Chroma over Habilelabs' prior briefs for house style / tone grounding.
- **LLM:** Claude Sonnet 4 (this was pre-OSS-house-rule; today we'd try Llama 3.1 first and benchmark).
- **Guardrails:** Allowlist on the fetcher; no raw-PII in the brief.
- **Evals:** Pairwise judge comparing agent brief vs. reference human brief on 25 accounts.

## Outcomes

- Mean time-to-brief dropped from ~4 hours to ~20 minutes (review-only).
- Reps adopt rate >80% within 3 weeks of rollout.
- Standard SOP captured in `Account_Profiling_SOP_HabileLabs.docx` and handed over.

## Lessons for the course

- The Apollo call is a textbook example of when to use a **tool** instead of RAG — the data is structured and freshness matters.
- Account profiling is the simplest *real* agent: LLM + retrieval + 2 external tools + one output artifact. A great Week 4 case study.
