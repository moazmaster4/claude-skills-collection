---
name: coverage-counter
description: Count pipeline coverage honestly: how many of N inputs are actually done. Use for any file-processing pipeline — extraction, transcription, conversion — where checkpoint lines and filename matching routinely produce false progress numbers.
---

# Coverage counter

## Purpose

Answer "how many of how many are done?" with a number that survives audit,
instead of a number assembled from log lines that were never meant to be a
census.

## Workflow

1. **Fix one denominator.** The total comes from the input manifest, written
   down once. If the manifest changes, version it; never let the denominator
   drift silently between reports.
2. **Define covered by artifacts, not logs.** An input is covered when its
   output file exists on disk, or when it carries an explicit `no_concept`
   (nothing-to-extract) marker. A checkpoint line claiming success without
   the file is not coverage.
3. **Merge every checkpoint source.** Parallel workers keep separate
   checkpoint files; count the union of all of them plus the files on disk.
   Counting one checkpoint undercounts work done by other workers.
4. **Match by identity, not filename pattern.** Filename globbing produces
   false alarms in both directions: files that exist but do not match the
   pattern, and patterns that match the wrong input. Join on the input's
   stable ID.
5. **Define "stalled" strictly.** A pipeline is stalled only when remaining
   work is greater than zero AND zero new output files appeared in a fixed
   window (for example 35 minutes). Remaining zero means complete, not
   stalled, however quiet the logs look.
6. **Report three numbers.** Covered, total, remaining — always together,
   always from the same run of the counter.

## Evidence

In one long extraction run this counter reported 70,610 covered of 70,610
with 0 remaining, and caught a real discrepancy: counting checkpoint lines
alone gave 68,415 while strict coverage was 69,305 of 69,305, because 890
inputs were recorded only in local workers' files. An earlier filename
match had also raised a false alarm over 365 inputs whose files existed.

## Limits

- The counter is only as honest as the manifest; inputs never registered
  are invisible to it.
- Existence of a file proves presence, not quality. Pair with a quality
  lint before claiming the work is good.
- The stall window must fit the pipeline's real unit time; too short a
  window manufactures alarms.

## Verification

- Covered + remaining equals the manifest total, exactly.
- Spot-check inputs counted as covered: the file or marker is really there.
- Spot-check inputs counted as remaining: no file and no marker anywhere,
  including other workers' checkpoints.
