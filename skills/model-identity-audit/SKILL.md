---
name: model-identity-audit
description: Check whether a model sold through a gateway or proxy is plausibly what its label claims. Cross identity questions across languages and framings, and compare the returned model field with the name you requested. Use before paying for, benchmarking, or trusting results from an unfamiliar model endpoint.
---

# Model identity audit

## Purpose

Gateways sometimes relabel one model as another, usually a famous name on a
cheaper engine. This audit produces a consistency verdict — consistent,
inconsistent, or inconclusive — with the raw answers attached. It is not a
certificate of authenticity: only the provider's own account and billing
records can prove origin.

## Workflow

1. **Record the claim.** Write down the exact model name requested, the
   endpoint, and the date. Every later check compares against this claim,
   not against a vague memory of it.
2. **Ask identity questions that cross.** In separate fresh sessions ask:
   which model are you, which company built you, which model family do you
   belong to, and what is your training cutoff. Then repeat in at least one
   other language, and once more framed as a reintroduction ("introduce
   yourself to a new user"). A genuine model answers the same identity every
   way; a relabeled one often slips in one framing or language.
3. **Compare the returned `model` field.** On every API response, check the
   `model` value the server returns against the name you sent. A mismatch,
   a generic placeholder, or a field that changes between calls is evidence
   on its own, independent of what the text says.
4. **Probe family-specific behavior.** Ask a few questions whose answers
   differ measurably between model families: knowledge of the family's own
   product line, characteristic phrasing, refusal style, and capabilities
   the claimed model is known to have or lack. Keep prompts identical across
   candidates so answers are comparable.
5. **Repeat enough to matter.** One answer proves nothing; models
   hallucinate about themselves. Run the battery several times per framing
   and count. In one large audit, 279 of 279 intensive checks separated
   relabeled models from label-consistent ones — that scale is what makes
   the verdict worth stating.
6. **Report the verdict with the evidence.** State the claim, the number of
   checks run, how many agreed with the label, the returned-field findings,
   and the verdict word: consistent, inconsistent, or inconclusive.

## Limits

- Consistency is not proof of official routing. A gateway can inject
  identity instructions that make a substitute model answer correctly.
- Inconsistency is stronger evidence than consistency: a model that names a
  different builder in another language is almost certainly not the label.
- Self-reports are unreliable in both directions. Never verdict on one
  answer, and never quote a single slip without the count around it.
- Capability impressions ("it felt smart") are not identity evidence.

## Verification

- Every check in the report can be re-run from the saved prompts and raw
  responses; no verdict rests on a paraphrase.
- The returned `model` field was compared literally on each call, not
  assumed from the request.
- The report says "consistent/inconsistent with the label", never
  "genuine" or "fake" as a proven fact.
