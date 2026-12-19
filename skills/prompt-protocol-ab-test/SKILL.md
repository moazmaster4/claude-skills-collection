---
name: prompt-protocol-ab-test
description: Test whether a thinking protocol, system prompt, or prompting technique actually improves output, with a fair A/B design. Same model, multiple tasks, normal version versus protocol version, two blind judges, and a practical difference defined before the experiment starts. Use before adopting or marketing any prompt technique as an improvement.
---

# Prompt protocol A/B test

## Purpose

Prompt techniques feel effective and mostly go unmeasured. A fair test
separates a real, repeatable gain from a good demo — and states the size of
the gain honestly, including when it is small.

## Workflow

1. **Define the practical difference first.** Before running anything,
   write down what improvement would actually matter in use — for example
   a mean score gain of at least a stated size, or a stated reduction in
   serious errors. A statistically detectable difference smaller than this
   is a curiosity, not a reason to adopt.
2. **Fix the model and vary only the protocol.** Both arms run on the same
   model, same settings, same tasks. The only difference is the protocol
   text itself. Changing model and protocol together makes the result
   unattributable.
3. **Use multiple tasks, not one showcase.** Draw a set of tasks spanning
   the work the protocol claims to help — dozens, not a handful, and
   including tasks where it might plausibly hurt. One task proves the
   protocol can win once.
4. **Run both arms blind to each other.** Each task is solved once under
   each condition, in fresh sessions, with no arm seeing the other's
   output.
5. **Judge blind, with two judges.** Judges score outputs without knowing
   which arm produced them, against a written rubric fixed in advance.
   Two independent judges expose rubric ambiguity: where they disagree
   wildly, the rubric — not the protocol — needs work.
6. **Report effect size with uncertainty.** Mean scores per arm, the
   difference, and a confidence interval. In one 50-task test of a
   12-rule thinking protocol, the gain was 97.51 versus 96.72 — a real but
   small +0.79, interval roughly 0.41 to 1.19. That is the honest shape
   of most prompt gains: consistent, modest, setup-specific.
7. **Label the scope.** State the model, task set, and judges the result
   covers. A gain measured in one setup is evidence for that setup and a
   hypothesis for others, not proof of general superiority.

## Limits

- Judges from the same model family as the solver may reward behavior the
  protocol produces — structure, hedging, explicit checks — whether or not
  it improves correctness. Prefer rubric items tied to verifiable outcomes
  where possible.
- Scores compress quality. A protocol that prevents rare catastrophic
  errors may matter more than its mean gain suggests; count serious
  failures per arm separately.
- Small task sets give wide intervals. If the interval includes zero or
  the practical threshold, the verdict is "not shown", however the means
  look.

## Verification

- The practical-difference threshold and rubric exist in writing dated
  before the runs.
- Both arms used the identical model and task set; only the protocol text
  differed.
- Judges scored without arm labels, and judge disagreement is reported.
- The report gives effect size, interval, serious-failure counts, and the
  scope the result does and does not cover.
