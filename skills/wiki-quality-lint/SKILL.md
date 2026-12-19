---
name: wiki-quality-lint
description: Run one structural quality lint over a large set of generated concept or wiki pages: frontmatter, broken links, language leakage, unsourced numbers, and duplicated closing formulas. Use whenever a model produces pages in bulk and nobody can read them all.
---

# Wiki quality lint

## Purpose

Catch the mechanical defects that bulk model output always contains, so
human review can spend itself on meaning instead of formatting.

## Workflow

1. **Validate frontmatter.** Required fields present, types correct, status
   flags literal (for example `deepened: false`, not a paraphrase a parser
   will miss). The page ID must match its filename.
2. **Check required sections.** Mechanism, limits, and provenance sections
   exist and are non-empty. A page missing its limits section is unfinished,
   however good the summary reads.
3. **Resolve every internal link.** Each `[[...]]` link must point to a file
   that exists; remember links are often written without the file extension,
   so append it before testing. Report dead links per file, not as a total.
4. **Detect language leakage.** Scan for character ranges that do not belong
   in the page's language — stray Cyrillic or CJK characters can hide inside
   otherwise correct words and pass visual review.
5. **Flag unsourced numbers.** Any figure in the body should be traceable to
   the page's evidence section. Numbers with no origin are the most common
   hallucination in bulk output.
6. **Enforce naming and closing rules.** A synonym entry must never be the
   term itself or an "X context" phrase. No two files may share the same
   closing sentence or formula; duplicated closings mark template filler.
7. **Reject abolished entities.** If your schema dropped a concept type
   (for example separate claim records), fail any file still referencing it.

## Evidence

Applied to a real corpus, one audit found 47 files with broken links out of
9,168 checked, and a 30-file sample where 29 passed — the kind of ratio
that justifies linting everything and reading samples.

## Limits

- An automated PASS is structural, not semantic. It proves the page is
  well-formed, never that it is true.
- Expect false positives: pattern checks can match inside IDs and URLs.
  Keep a reviewed allowlist instead of weakening the rule for everyone.
- The lint cannot judge whether the right idea was extracted at all.

## Verification

- Run the lint on a folder with known defects and confirm each is caught.
- Report pass/fail counts with the denominator, plus the top failure types.
- Read a small random sample of passing pages in full; if meaning is wrong
  there, the lint passing is not a quality claim.
