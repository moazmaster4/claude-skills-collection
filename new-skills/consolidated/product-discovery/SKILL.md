---
name: product-discovery
description: Use when validating product opportunities and de-risking product bets BEFORE committing delivery resources. Covers opportunity solution trees, assumption mapping and test prioritization, problem validation interviews, solution validation with prototypes and experiments, and discovery sprint facilitation. Trigger phrases - "is this worth building", "validate this idea", "we think users want X", "what should we test first", "assumption mapping", "problem-solution fit", "discovery sprint", "opportunity solution tree", "kill or pivot this bet", "what experiments should we run", "do users actually have this problem".
version: 1.0.0
metadata:
  domain: product
  source_skills:
    - product-discovery
  consolidated_from: /root/.claude/skills/product-discovery
  consolidated_date: 2026-09-18
  artifacts:
    - scripts/assumption_mapper.py
    - references/discovery-frameworks.md
---

# Product Discovery

Run structured discovery to identify high-value opportunities and de-risk product bets. The goal of discovery is not to confirm what you already believe - it is to find the fastest, cheapest way to break your riskiest unverified assumptions before delivery resources are committed.

## When To Use

Use this skill when:

- Someone has a product idea, feature, or bet and the honest answer to "do we know this is worth building?" is no.
- You need to map and prioritize assumptions and decide which test to run first.
- You are facilitating problem validation (interviews, behavioral analysis, evidence synthesis).
- You are validating a solution with prototypes or experiments before build.
- You are planning or running a discovery sprint and need the end-of-sprint proceed / pivot / stop decision.

### When NOT to use (routing boundary)

- **Deliverable-ready prioritization** (RICE scoring, backlog ranking, PRD writing, go-to-market plans) belongs to `product-manager-toolkit`. Discovery ends when a validated opportunity is handed off; prioritization of the portfolio starts there.
- **Company-level strategy artifacts** (OKR cascades, quarterly roadmaps, competitive landscape, hiring plans) belong to `product-strategist`. Discovery serves an outcome that strategy has already set; it does not set the outcome.
- **Metric definition and dashboarding** (KPI selection, cohort and retention analysis, adoption trends) belong to `product-analytics`. Discovery consumes those metrics as outcomes and baselines.
- **Backlog execution** (user stories, acceptance criteria, story points, velocity) belongs to `agile-product-owner`.
- **Project / program risk management** (portfolio health, Monte Carlo, EMV) belongs to `senior-pm`. Discovery risk is "will anyone want this"; project risk is "will we deliver it on time". Keep those separate.

## Core Beliefs

1. **Behavior over stated preference.** What people do in a real workflow beats what they say in an interview. Every solution test should capture an observable behavior, a time-to-complete, or a retention signal - not just an opinion.
2. **Opportunities come from evidence, solutions come from people.** Keep opportunity nodes (unmet needs / pains) grounded in user evidence and strictly separate from solution proposals. A tree that has one opportunity branch leading to one solution is a rationalization, not a discovery.
3. **Predefine the decision before running the test.** Write the success criterion, the kill criterion, and the decision owner before the test executes. Post-hoc criteria are how failed tests become "inconclusive."
4. **One source is not enough.** Triangulate qualitative and quantitative signals for any major decision, and archive evidence with date, segment, and method.

## Modes / Frameworks

Each mode is a named approach credited to its source. They are complementary, not competing - choose by the shape of the problem.

### Mode 1 - Opportunity Solution Tree (Teresa Torres)

Continuously connect product outcomes to validated opportunities and tested solutions.

Structure: `Outcome (metric) -> Opportunities (unmet needs/pains) -> Solution ideas -> Experiments (fastest learning actions)`.

Quality checks (all must pass before converging):

- At least 3 distinct opportunities exist before any solution is chosen.
- At least 2 experiments are planned per top opportunity.
- Every branch is tied to a named evidence source.
- The tree is kept live - it is updated after each interview or test.
- Opportunity evidence and solution proposals live in separate nodes.

### Mode 2 - Assumption Mapping and Prioritization

Identify assumptions in four categories and rank them to find what to test first.

Categories:

- **Desirability** - users actually want this.
- **Viability** - the business value exists (revenue, cost saving, strategic fit).
- **Feasibility** - the team can build and operate it.
- **Usability** - users can successfully complete the intended task.

Prioritization matrix, axes = risk if wrong (low to high) x certainty (low to high). Categorical priority order:

1. High risk, low certainty - test first.
2. High risk, high certainty - validate quickly (cheap confirmatory test).
3. Low risk, low certainty - defer.
4. Low risk, high certainty - just document it.

Driven by `scripts/assumption_mapper.py`.

### Mode 3 - Jobs-to-be-Done (JTBD)

Use to understand the progress a user is seeking, especially when the "problem" statement is vague or solution-shaped.

Template: `When [situation], I want to [motivation], so I can [expected outcome].`

JTBD interview focus: trigger moments, current alternatives and workarounds, purchase / adoption anxieties, desired progress and success criteria.

### Mode 4 - Kano Model

Classify solution features by impact on satisfaction: must-be (expected baseline), performance (more is better), delighters (unexpected value multipliers), indifferent (low impact), reverse (reduces satisfaction for some users).

Use **only after** problem validation, when prioritizing solution concepts. Using Kano before the problem is validated optimizes a feature set nobody asked for.

### Mode 5 - Design Sprint

Phases: Understand -> Sketch -> Decide -> Prototype -> Test.

Use when the learning cycle must be compressed into one week and the opportunity is high-ambiguity and needs cross-functional alignment. This is the fastest mode; it trades depth for speed and shared context.

## Conflict Resolutions (decision rules)

These are the resolutions of tensions found in the source material. Apply them as rules.

**Rule A - Risk gates the formula (within-tier tiebreak).**
The mapper scores each assumption as `risk * (1 - certainty)`. That single number can let a *low-risk, low-certainty* assumption outrank a *high-risk, high-certainty* one (for example risk 0.4 / certainty 0.5 scores 0.20, beating risk 0.8 / certainty 0.7 at 0.24). The categorical matrix above is the rule; the formula is a within-tier tiebreak.
**Apply:** sort by formula, then re-sort so that every high-risk assumption (risk >= 0.7) outranks every lower-risk one. Never let a low-risk assumption consume the next test slot while a high-risk one sits untested.

**Rule B - Sprint length by ambiguity, not by calendar.**
The source gives both "1-2 week cycle" and a "10-day structure". These are consistent (10 working days = 2 weeks) but serve different cases.
**Apply:** 1 week (Design Sprint mode) when the opportunity is high-ambiguity and the main need is cross-functional alignment; 10 working days (full discovery, Mode 1 + Mode 2) when you need multiple interview rounds and experiment iterations. A sprint shorter than a week cannot complete test-design and test-execution; longer than two weeks usually means the outcome was never framed and the sprint has become open-ended research.

**Rule C - Daily evidence review is not optional.**
The 10-day plan implies continuous learning; the OST requires the tree be updated after each test. Treat daily evidence review as the mechanism that makes both true. A discovery sprint with only a final synthesis meeting will end with a tree that was written once and never corrected.

**Rule D - Reject weak opportunities before testing solutions.**
"Reject weak opportunities early" and "prototype before building" can be read as competing urges (stop vs. keep going). They are sequential. Problem validation gates solution validation. Proceed to solution tests only when the evidence threshold below is met; otherwise the opportunity is rejected or reframed, no matter how promising the prototype idea.

## Step-By-Step Procedure

**1. Define the desired outcome.**
Set one measurable outcome to improve. Establish the baseline and the target horizon. If no single outcome can be named, stop and run Mode 5 Understand, or route to `product-strategist` - discovery without an outcome becomes opinion gathering.

**2. Build the Opportunity Solution Tree.**
Outcome -> opportunities -> solution ideas -> experiments. Ground every opportunity in user evidence, not internal opinion. Run the Mode 1 quality checks before converging.

**3. Map assumptions.**
Extract desirability, viability, feasibility, and usability assumptions from the tree. Score each by risk and certainty (0.0 - 1.0).

Run the mapper:
```bash
python3 /root/skills_merged/product-discovery/scripts/assumption_mapper.py assumptions.csv
```
Inline alternative (no CSV):
```bash
python3 /root/skills_merged/product-discovery/scripts/assumption_mapper.py \
  --assumption "Enterprise will pay $50/seat|viability|0.6|0.3" \
  --assumption "Users trust AI-generated summaries|desirability|0.9|0.2" \
  --top 10
```
CSV requires columns `assumption,category,risk,certainty`. Inline format is `statement|category|risk|certainty`. Risk and certainty must each be in [0, 1].

Then apply **Rule A** to the output before choosing the next test.

**4. Validate the problem.**
Techniques: problem interviews focused on current behavior (not future intent), journey friction mapping, support ticket and sales-call synthesis, behavioral analytics triangulation. Use Mode 3 (JTBD) to frame the interview when the problem statement is vague.

Confirm frequency, severity, and willingness to solve. Evidence threshold - meet all three before proceeding:

- The same pain is repeated across multiple target users (not one vocal account).
- Observable workaround behavior exists (spreadsheets, manual steps, hacks, competitive products repurposed).
- The current pain has a measurable cost (time, money, errors, churn).

If the threshold is not met, reject or reframe the opportunity. Apply **Rule D**.

**5. Validate the solution.**
Prototype before building. Tests by purpose:

- **Concept test** - does the value proposition get comprehended? (desirability)
- **Prototype usability test** - task success rate and time-to-complete. (usability)
- **Fake door / concierge test** - real demand signal, real behavior. (desirability + viability)
- **Limited beta cohort** - activation and retention signal. (viability + usability)
- **Technical spike / architecture prototype** - can we actually build and operate it. (feasibility)

Measure behavior, not only stated preference. Use Mode 4 (Kano) here to prioritize the validated feature set.

**6. Plan and run the discovery sprint.**

Suggested 10-day structure (apply **Rule B** and **Rule C**):

- Day 1-2: Outcome and opportunity framing.
- Day 3-4: Assumption mapping and test design (mapper + Rule A).
- Day 5-7: Problem and solution tests.
- Day 8-9: Evidence synthesis and decision options.
- Day 10: Stakeholder decision review.

Daily: review new evidence and update the tree. Each test must have its success and kill criteria written before execution.

**7. Force the decision.**
Every discovery sprint ends with exactly one of: **proceed** (validated, hand off to delivery), **pivot** (opportunity or solution changed - restart the loop from step 2 with the new tree), or **stop** (kill the bet). "More research" is not a valid outcome - if more research is needed, that is a pivot to a cheaper test, not an extension.

## Output Format

A discovery engagement should produce these artifacts:

1. **Opportunity Solution Tree** - the live tree, each branch tagged with its evidence source and date.
2. **Prioritized assumption test plan** - the CSV/markdown output of `assumption_mapper.py`, post Rule A, with each top assumption assigned its test type and owner.
3. **Evidence log** - one row per test: date, segment, method, hypothesis, result, link to artifact.
4. **Decision memo** - one page: the outcome and baseline, the top 3 opportunities, the riskiest assumptions tested, what the evidence said, and the proceed / pivot / stop decision with the decision owner named.

The mapper emits a header line `prioritized_assumption_test_plan` followed by CSV rows: `rank,priority_score,category,risk,certainty,test,assumption`. That output is designed to be pasted directly into artifact 2.

## Confidence and Unverified Claims

**High confidence** - the workflow, the four assumption categories, the evidence triangulation rules, and the proceed/pivot/stop decision frame. These are standard, internally coherent, and operationally executable. The `assumption_mapper.py` script was executed end to end against both CSV and inline inputs and produced correct output.

**Medium confidence** - the specific thresholds. "At least 3 opportunities", "at least 2 experiments per opportunity", the risk >= 0.7 gate in Rule A, and the 10-day schedule are reasonable defaults, not empirically validated constants. They are heuristics that prevent premature convergence; treat them as starting dials and adjust to the context, but do not remove them without replacing them with something that does the same job.

**Low confidence / unverified** - no claims in this skill were verified against external sources. The framework attributions (Opportunity Solution Tree to Teresa Torres, JTBD to Clayton Christensen / Bob Moesta's tradition, Kano to Noriaki Kano, Design Sprint to Google Ventures / Jake Knapp) are widely credited in product practice and are used here as conventional names, not as cited scholarship. The Kano "reverse" category and the must-be / performance / delighter definitions follow the standard textbook reading. If an attribution ever matters for a deliverable, verify it before putting a name in a document the user ships.

**One deliberate correction to the source:** the original skill invoked the mapper with a working-directory-relative path (`scripts/assumption_mapper.py`). This version uses the absolute path shown above, because Claude Code's working directory is not the skill directory and the relative invocation would fail.

## Artifacts

- `scripts/assumption_mapper.py` - prioritizes assumptions by risk and certainty and suggests a test type per category. Copied verbatim from the source skill.
- `references/discovery-frameworks.md` - reference detail for OST, JTBD, Kano, Design Sprint, the assumption prioritization matrix, and discovery evidence rules. Copied verbatim from the source skill; the canonical decision rules live in this file, so where the two overlap this file governs.
