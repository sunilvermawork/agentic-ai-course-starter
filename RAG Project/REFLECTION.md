# Reflection: Week 3, Sunil Kumar Verma

## What I built

"Ask Habilelabs" is a local RAG bot. It runs entirely on a CPU-only laptop with 15 GB RAM and no GPU. The pieces are:

- **Corpus:** the TRex overview PDF plus two sample case studies.
- **Retrieval:** chunks are embedded with BGE-small and stored in Chroma. Each question retrieves the top 20, reranks them with the BGE cross-encoder down to 5, and adds the chunk that follows the best one.
- **Answering:** `llama3.1:8b` on Ollama writes the answer. Every claim is cited `[source:page]`, and the bot refuses when nothing relevant is retrieved.
- **Tool:** `get_project` uses Ollama's native tool calling.
- **Memory:** the bot keeps the last 3 turns.

**Results:**
- The eval passes at **85% (17/20)**.
- Tool calls, follow-ups and refusals passed every time, in both eval runs.
- Hard list questions are still weak, and each answer takes 1–2.5 minutes.

## What surprised me

- **The model copies long citation tags wrongly; short labels fixed it.** Asked to cite `[TRex … Overview.pdf:3]`, `llama3.1:8b` wrote page 6 or 7 for page-3 content. Once the context was labelled `[S1]…[S5]` and code mapped the labels back, citations stopped breaking.
- **The model calls tools far too often.** In the first Day 4 demo it called `get_project("account-profiling-trex")` for a question about "the TRex overview", only because of the "trex" in that id. For the Nvidia question it called the tool with no arguments. Now the code accepts a call only if the conversation actually mentions that project. Rejected calls are still logged, and the eval doesn't count them.
- **Examples in the prompt get copied.** My system prompt contained the example "Turnaround dropped from 48h to 6h [S2]". For "How long did it take?" the model answered with exactly that sentence. I replaced the example with a placeholder, `"<fact> [S2]"`.
- **Reranker scores are almost all-or-nothing.** Off-topic chunks score about 0.000–0.01 and relevant ones 0.1–0.99. Dropping chunks below 0.02 shortened the prompt, and mean latency fell from about 3 minutes to 95 s per question. Reading the prompt is about 90% of the time on CPU.
- **Embedding similarity can't verify citations.** I tried re-checking each cited line against its passage with BGE. For q004 the correct passage (page 2) wasn't even the closest. On other lines the check flagged citations that were actually correct, such as Presidio on page 7. So I didn't ship it. My `citation_support` metric has the same weakness: it scores short list items like "pgvector" and tool facts like "14 weeks" as unsupported. It is noisy (0.71 in run 1, 0.55 in run 2, with similar answers), so I use it only as a diagnostic.

## What I would do differently

- **Write the eval set on Day 1**, not Day 5. Three of my Day 3–4 fixes were found in demo runs; an eval would have caught them sooner and measured them.
- **Chunk by document structure, not by token count.** The TRex PDF is organised as 7 headings, each with tables and lists. A 500-token splitter cut the five observability pillars in two and put each building block's heading on a different page from its details.
- **Develop with a 3B model** and run only the final evals on the 8B one. Each full eval takes about 30 minutes on this laptop.

## What I would productionize

1. **Retrieval that understands structure:** chunks that follow sections, plus a document outline (the 7 headings) as its own retrievable chunk, so "list all X" questions don't depend on luck in top-5.
2. **Tools chosen by rules first, with the LLM as a fallback.** The small model's tool choice can't be trusted without validation. Use an explicit allow-list, check arguments against real ids, and log every rejected call, as here.
3. **A GPU, or a hosted open model, and tracing.** About 80 s per answer isn't usable. Langfuse traces would show which chunks each answer used, which is what I reconstructed by hand from `evals/reports/*.md`.

## Eval numbers

- **Golden set size:** 20 (13 RAG: 6 easy, 5 medium, 2 hard; 3 tool; 2 follow-up; 2 refusal).
- **Pass rate:** run 1 **80%** (16/20, `evals/reports/run1_baseline.md`); after fixes, run 2 **85%** (17/20, `evals/reports/latest.md`).
- **Component checks (run 2):**
  - expected source retrieved: 20/20;
  - correct tool behaviour: 20/20;
  - correct refusal: 20/20;
  - cited the expected source: 19/20;
  - answer contains the expected facts: 18/20.
- **Ragas faithfulness and answer relevance:** not run. Every Ragas metric needs a judge LLM, at 2–3 minutes per call on this CPU. The pinned `ragas` 0.2 also fails to import against the installed `langchain_community`. The local stand-in, `citation_support`, averaged 0.55, with the caveats above.
- **Top 3 failure modes:**
  1. **Lists split across chunks.** In q009 ("five pillars of observability") the list ran from page 5 into the next chunk, so the model saw half and "completed" it with other items. *Fixed* by adding the chunk that follows the top chunk; q009 now passes. q010 (eval types) has the same problem, but the reranker ranks the right chunk only #5, so the fix doesn't reach it.
  2. **Wrong passage label in a correct answer.** In q004 the "open-book exam" answer was right, but it was cited to page 5, then page 1, instead of page 2. Retrieval was correct; the model picked the wrong `[S#]`. *Not fixed*, because the similarity-based check made things worse (see above).
  3. **Questions that need every page at once.** q012 ("the 7 building blocks") needs 7 headings from 7 pages. With 5 chunks, the model padded the list with multi-agent *patterns* and then claimed the passages covered the question fully. Adding the next chunk made this answer worse, because it pulled in the patterns table. *Not fixed*; it needs the structural changes in "What I would productionize".

## Demo link

\<Loom link — add after recording\>
