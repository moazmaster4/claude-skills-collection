---
name: design-verification-loop
description: Verify a website or design before delivery and improve it in measured rounds. Declare the design method first, count and preserve content before and after, render for real on desktop and mobile, require zero horizontal overflow, compute contrast, and run improvement rounds judged independently with rollback when a round loses. Use for any site or page an agent designs.
---

# Design verification loop

## Purpose

A design that was never rendered is a guess, and a redesign that silently
drops content is a regression. This loop makes both checkable: content
preserved by count, rendering proven on real viewports, improvement
judged by someone other than the designer.

## Workflow

1. **Declare the design method first.** Name the methodology or skill the
   design follows before building. If it is a third-party design skill or
   framework, use it under its licence and credit it — apply its method,
   do not republish its text as your own, and check the licence before
   redistributing anything derived from it.
2. **Count the content before.** Inventory what must survive: sections,
   items, links, images, numbers. This count is the contract for every
   later round.
3. **Render for real.** Open the built page in a real browser engine at
   desktop and mobile widths. Screenshot both. A page that only exists
   as code has not been seen.
4. **Check the mechanical facts.** Zero horizontal overflow at both
   widths. Contrast ratios computed from the actual colours, not eyeballed.
   Every link resolves; every external resource is listed and intentional.
   Content count after equals content count before, item by item.
5. **Improve in judged rounds.** Each round changes the design, then
   independent judges (people or models who did not design it) score it
   against the previous round on named criteria, ideally blind to which
   is newer. Keep the round only if it wins.
6. **Roll back on loss.** A losing round is reverted, not argued with.
   Record scores per round so the final design's improvement is a
   measured trail, not a claim.

## Limits

- Judge scores are structured opinion; they catch regressions and bland
  defaults, they do not prove users will convert.
- Contrast and overflow checks are necessary, not sufficient — read the
  page as a visitor before delivery.
- A single-file page with everything inline is easy to verify and easy to
  bloat; watch total size and external dependencies.

## Verification

- Before/after content counts match, with any intentional removal named.
- Desktop and mobile screenshots exist; overflow measured at zero;
  contrast ratios recorded as numbers.
- The round log shows scores and at least the possibility of rollback —
  a loop that never loses is not judging.
