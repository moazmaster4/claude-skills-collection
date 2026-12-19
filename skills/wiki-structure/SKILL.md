---
name: wiki-structure
description: Lay out the file structure and conventions of a layered knowledge wiki: raw sources, concept pages, deepened pages, masters, and topic indexes. Use before extracting anything, so thousands of files stay navigable instead of becoming a pile.
---

# Wiki structure

## Purpose

Decide the shape of the knowledge base once, so every later stage —
extraction, deepening, masters, courses, questioning — has a predictable
place to read from and write to.

## Workflow

1. **Four layers, in order.** Raw sources as received; concept pages, one
   distinct idea per numbered file; deepened pages merging concepts across
   sources; masters summarizing whole subjects. Data flows upward; upper
   layers never rewrite lower ones.
2. **One idea, one file, numbered.** Concept files carry a stable code and
   sequence number. Never split one idea into two files to inflate counts,
   and keep numbering contiguous when an idea is dropped.
3. **Evidence inside the file.** Each concept page holds its own evidence
   record: verbatim quote, source, locator, and what the quote does not
   prove. No separate claim, atom, or glossary entities — they multiply
   bookkeeping without adding knowledge.
4. **Uniform frontmatter.** Same fields on every page: ID matching the
   filename, title, sources, status flags written literally. Uniformity is
   what makes linting and counting possible later.
5. **Topic indexes.** Maintain an index per subject listing its pages, so
   questioning starts from the index instead of scanning the whole tree.
   Indexes are generated or checked against the files, never trusted blind.
6. **Checkpoints are append-only.** Parallel workers append one line per
   finished input to their own checkpoint file. Nobody rewrites history;
   coverage is computed from files plus markers, not from log optimism.

## Evidence

This structure has carried 70,610 sources into 177,494 concept files, then
127,028 deepened clusters and 4,854 master groups, without the layers
collapsing into each other.

## Limits

- Structure drafts written at different times overlap and contradict;
  merge and shorten them before treating the layout as settled.
- A beautiful tree does not guarantee good pages. Structure enables quality
  checks; it is not one.
- Renaming conventions mid-project breaks links at scale. Decide early, or
  migrate with a script and a link check.

## Verification

- Every file sits in exactly one layer and matches the naming convention.
- Frontmatter parses on a full-tree scan, with failures listed per file.
- Index entries resolve to existing files, and files missing from indexes
  are reported, not silently absent.
- Counts per layer reconcile with the coverage counter.
