---
name: persona-rag
description: Answer questions in the voice of one author or domain persona over a wiki-plus-RAG stack: a separate dataset per persona, a mandatory persona filter, and literal citation to raw passages. Use when answers must not mix sources or invent beyond the evidence.
---

# Persona RAG

## Purpose

Let someone ask "one mind" — an author, a school, a domain — and get an
answer grounded in that persona's material only, with citations they can
check, and an honest "I don't know" when the material is silent.

## Workflow

1. **Separate dataset per persona.** Each persona's pages and raw passages
   live in their own collection. Separation at storage time is what makes
   the filter in step 2 trustworthy.
2. **Persona filter is mandatory metadata, not a similarity weight.** Every
   query is constrained to the chosen persona before ranking. A soft boost
   still lets other personas' passages leak into the answer.
3. **Two layers: wiki over raw.** Retrieve from the aggregated wiki layer
   for orientation, but cite the raw passages underneath. The citation must
   be a literal quote a reader can find in the source.
4. **Answer in the persona's voice, within the evidence.** Style may be
   imitated; facts may not be extended. If retrieval returns nothing
   relevant, the answer is "I don't know" — not a plausible completion.
5. **Show both sides on contradiction.** When the persona's own material
   disagrees with itself, present both positions with their contexts
   instead of quarantining one.
6. **Measure retrieval before claiming quality.** Run a fixed question set
   with known answers and report rank statistics. Title-like questions and
   paraphrased questions behave very differently; measure both.

## Evidence

A measured baseline on one persona corpus (210 pages, keyword retrieval):
12 of 15 questions ranked the right passage first, 14 of 15 in the top
three, title questions 8 of 8 — but paraphrased questions only 1 of 3.
That gap is exactly what a baseline is for.

## Limits

- Be honest about implementation state: in the system this skill describes,
  embeddings, reranking, and a polished ask interface may not be built yet.
  Publish it as a design with a measured baseline, not a finished product.
- Keyword retrieval fails paraphrases; semantic retrieval helps but must be
  measured, not assumed.
- Persona voice imitation can drift into caricature; keep citations primary.

## Verification

- Ask questions whose answers exist only in another persona; the filter must
  return nothing rather than borrowing.
- Every factual sentence in a sampled answer traces to a cited raw passage.
- Questions outside the corpus get "I don't know", verbatim in spirit.
- Retrieval statistics are reported with the question set size.
