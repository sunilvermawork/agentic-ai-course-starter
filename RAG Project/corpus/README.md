# Corpus

Drop Habilelabs internal source documents here: case studies, capability deck exports, TRex overview, SOPs. Supported extensions: `.pdf`, `.docx`, `.md`, `.html`, `.htm`, `.txt`.

Everything in this folder **except `sample/` and this README** is gitignored (see `.gitignore` at repo root). That is deliberate — internal materials stay on your laptop; only your code is in the PR.

## What to drop here

From the Habilelabs AI COE SharePoint / Google Drive (ask your coach in Slack for the link):

- `TRex - The Agentic AI Stack Quick Overview.docx` (or `.pdf`)
- `Habilelabs_AI_Capability_Deck_Global_v4.pptx` → export to PDF first
- `HFC_Agentic_Orchestration_Platform_PRD_v0.1.docx`
- `Account_Profiling_SOP_HabileLabs.docx`
- `Use Case Industry wise.docx`
- `AI Case studies - Habilelabs.docx`
- 1 public dataset of your choice (a well-known RFC, a company 10-K, etc.) — this gives your eval set some breadth.

**Rough target:** 10–20 documents, 50–200 pages total. Small enough to ingest in under 2 minutes; large enough that retrieval is a real test.

## PowerPoint

Convert .pptx to PDF first — the loader handles PDF reliably; .pptx parsing is noisy. On macOS:
```bash
soffice --headless --convert-to pdf your_deck.pptx
```

## After dropping files

```bash
make ingest
# then sanity-check:
python scripts/ingest.py --inspect
```
