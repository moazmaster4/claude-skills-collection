---
name: decision-system
description: Make a complex decision with trade-offs and numbers without jumping to a favorite answer. Classify the decision as constrained or open, write a coverage list before evaluating, generate richly then audit for open problems, model constraints and alternatives for constrained ones, estimate bottom-up in three ranges, compute with a script, verify independently, and run a pre-mortem with the 3 strongest objections. Use for pricing, market, product, hiring, and other consequential choices.
---

# Decision system

## Purpose

Reach a decision whose reasoning can be inspected: what was covered, what
was assumed, what the numbers say, and what would change the answer.

## Workflow

1. **Classify first.** A *constrained* decision has hard limits (budget,
   deadline, capacity, law) and a countable set of alternatives. An *open*
   decision (strategy, positioning, what to build) has no fixed option list.
   The two need different machinery; mixing them produces confident nonsense.
2. **Write a coverage list before evaluating.** List every dimension the
   decision touches — cost, time, risk, reversibility, who is affected, what
   could kill it — before scoring anything. A dimension discovered after the
   verdict is a dimension the verdict ignored.
3. **Open decisions: generate richly, then audit.** Produce many candidate
   options first, including unfashionable ones, without judging. Then audit
   the shortlist against the coverage list, and specifically hunt for the
   option nobody generated because it was uncomfortable.
4. **Constrained decisions: model, don't vibe.** Write the constraints,
   enumerate the alternatives, and run an actual scoring or optimization
   model over them. State which constraints are hard and which are
   preferences wearing a hard hat.
5. **Estimate bottom-up in three ranges.** Build each number from its parts
   (units × rate × frequency), never as one top-down guess. Give pessimistic,
   expected, and optimistic values, and name the assumption that moves the
   result most.
6. **Compute with a script, verify independently.** Arithmetic belongs in
   code, not in prose. Then re-derive the key result a second way — a
   different formula, a sanity bound, or a second person or model — and
   reconcile any gap before presenting.
7. **Pre-mortem.** Assume the decision failed badly a year from now. Write
   the 3 strongest objections or failure stories, in their most persuasive
   form, and answer each with evidence or an explicit accepted risk. If an
   objection cannot be answered, it belongs in the decision, not under it.
8. **Decide with a stop rule.** State the choice, the conditions that would
   reverse it, and the date or signal at which it gets reviewed.

## Limits

- This system reduces unforced errors; it does not prove the decision is
  right. In internal trials it mainly removed large losses rather than
  doubling quality — present it that way, not as a guarantee.
- A model is only as honest as its inputs. Three ranges around an invented
  base number are still invented; label estimates as estimates.
- Documentation must not eat execution. If the decision is cheap and
  reversible, run the short version: coverage list, one estimate, one
  objection, decide.

## Verification

- Coverage list exists and predates the scoring.
- Every number traces to parts and a range; script output matches the prose.
- The 3 strongest objections are written down with answers or accepted risks.
- The reversal condition and review signal are stated.
