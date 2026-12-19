---
name: wiki-concept-extraction
description: Decompose one raw source (article, transcript, book chapter, post) into numbered concept pages — one file per distinct idea, with the source's evidence kept inside each page — so the raw source can later be discarded without losing its substance. Phase 1 of building a personal knowledge wiki; deepening and merging come later, separately.
---

# Wiki concept extraction

## Golden rule

Extraction is faithful preservation, not decoration. A thin source produces a
short honest concept or nothing at all. Filler is forbidden.

## Definitions

- **Idea** = a claim, method, rule, or distinction the source makes that can
  be explained and acted on. A passing phrase with no actionable claim is
  not an idea.
- One idea = one file. Never split one idea into two files; never merge two
  distinct ideas into one.
- A source with no idea = **no file at all**, only a checkpoint line.

## Workflow

1. **Read the whole source line by line.** Never build from a title or an
   excerpt. Mark where the numbers, names, steps, and examples are.
2. **Split into distinct ideas.** For each: what is the claim, its parts, its
   steps or conditions, its numbers and examples, and where the source stops
   talking about it?
3. **Write one page per idea as you finish it.** Do not batch writing to the
   end of the source.
4. **Carry the material inside the page.** Every number, price, duration,
   name, example, and step the source gives for that idea goes into the page,
   with enough context to recover its meaning after the raw source is gone.
5. **Separate the source's voice from yours.** What the source says is
   attributed to it; an inference is labelled as inference with its limits;
   what the source does not say is not written.
6. **Evidence lives inside the concept page:** a verbatim quote, its source,
   a locator (page/timestamp/section), and what the quote does *not* prove.
   No separate claims database, no atom files, no glossary — they multiply
   maintenance and drift from the page.
7. **Checkpoint after each source:** `done` with the file names, or
   `no_concept` with no files. The checkpoint is the resume point for batches.

## Page shape

```yaml
---
type: concept
name: "<idea name>"
created: YYYY-MM-DD
updated: YYYY-MM-DD
deepened: false
confidence: high
tags: ["<tag>", "<tag>"]
sources: ["<source id>"]
---
```

Then: summary in the source's terms, the idea as the source states it,
components and steps, numbers and examples, limits, and the evidence record.

## Verification

- Count ideas found versus files written; they must match.
- Every number in a page must exist in the source. Spot-check by searching
  the source text.
- No two pages share a closing formula; templated endings are a quality
  failure, not a style.
