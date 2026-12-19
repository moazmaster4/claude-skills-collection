---
name: spec-driven-development
description: "Spec-first development: write the specification BEFORE the code. Use when the user asks to write a spec, define acceptance criteria, plan a feature before implementing, generate tests from a specification, validate a spec for completeness, control scope, or follow spec-driven / contract-first / requirements-first development. Covers RFC 2119 requirements, Given/When/Then acceptance criteria, spec validation, and automated test-stub extraction."
version: 2.0.0
metadata:
  source_skill: spec-driven-workflow
  domain: engineering
  bundled_scripts:
    - scripts/spec_generator.py
    - scripts/spec_validator.py
    - scripts/test_extractor.py
  bundled_references:
    - references/spec_format_guide.md
    - references/acceptance_criteria_patterns.md
    - references/bounded_autonomy_rules.md
---

# Spec-Driven Development

## The One Rule

**Write the specification BEFORE you write any code.** Not alongside. Not after. Before.

A spec is not documentation — it is a **contract**. It states what the system MUST do, what it SHOULD do, what it MAY do, and what it explicitly WILL NOT do. Every line of code traces back to a requirement. Every test traces back to an acceptance criterion. If it is not in the spec, it does not get built.

### Why it pays

1. **Eliminates rework.** The large majority of defects originate in requirements, not implementation. Catching ambiguity in a spec costs minutes; catching it in production costs days.
2. **Forces clarity.** If you cannot state what the system does in plain language, you do not understand the problem well enough to code it.
3. **Enables parallelism.** Once a spec is Approved, frontend, backend, QA, and docs can all start at once, against one shared contract.
4. **Creates accountability.** The spec is the definition of done. No arguments about "complete" — either the acceptance criteria pass or they do not.
5. **Feeds TDD directly.** Given/When/Then criteria translate 1:1 into test cases. The spec IS the test plan.

### The Iron Law

```
NO CODE WITHOUT AN APPROVED SPEC.
NO "QUICK PROTOTYPES." NO "I'LL DOCUMENT IT LATER."
```

Implementation does not begin until spec status is **Approved**.

**One bounded exception — the Spike.** Sometimes you cannot write the spec because you do not yet know what is possible. In that case run a *spike*: a time-boxed, throwaway investigation whose only output is **findings that improve the spec**. Spike code is never merged, never refactored into production, and deleted once its findings are recorded. Mark it in the spec's Context: "Informed by spike SPIKE-1 (discarded)." A spike is how you *earn* the right to write a good spec — it is not a side door around the Iron Law.

---

## When to Use

- Writing or reviewing a feature specification before implementation
- Defining functional / non-functional requirements with RFC 2119 keywords
- Authoring Given/When/Then acceptance criteria
- Validating a spec for completeness, or generating one from a feature name
- Extracting test stubs from a spec (pytest, Jest/Vitest, Go)
- Controlling scope creep during implementation
- Deciding whether to stop and escalate or keep working autonomously

## When NOT to Use

- A greenfield whole-project scaffold from a natural-language description → use `spec-to-repo` (it consumes a spec; this skill writes one).
- Red-green-refactor cycle mechanics and coverage analysis → use `tdd-guide`, downstream of this skill.
- Deep diagnosis of a broken feature → use `focused-fix`.
- Retrieval/knowledge-system technical design inside a spec → use `rag-architect` for that section.

---

## Modes

Three operating modes. Pick by the shape of the work, not by habit.

### Mode 1 — Full Spec (default)

All 9 sections, validated by `spec_validator.py --strict`, tests extracted by `test_extractor.py`. Use for **any feature that changes an API contract, data model, security posture, or user-visible behavior**, and for anything another person will implement or review. This is the validated original technique and the default choice; if unsure, use this.

### Mode 2 — Lightweight Spec

Use only when **all four** gates hold:

- The change is non-breaking, single-file-or-smaller, and touches no API, schema, auth, or PII.
- It has one clear functional requirement and at most two acceptance criteria.
- It fixes a defect with a reproducing failing test, or adapts existing behavior already covered by tests.
- A reviewer could restate it in one sentence.

Write a trimmed spec: Metadata, Context (2-3 sentences), FR-1, one or two ACs in Given/When/Then, Out of Scope. Skip sections that do not apply by writing their header plus `N/A — [reason]` (keeping the header is what keeps the validator able to see them). The exit bar is unchanged: `spec_validator.py` must exit 0.

The Lightweight mode exists because applying a 9-section spec to a one-line bugfix breeds contempt for the process — and an absolute rule that everyone quietly breaks is worse than a rule with a documented gate. **Do not use Lightweight as a shortcut for "I don't want to think."** If you cannot pass the four gates, you are in Mode 1.

### Mode 3 — Retrofit (reverse-engineered spec for legacy code)

Writing a spec for behavior that **already exists**, in order to make a change safe. This is *not* the condemned "spec as post-hoc documentation" anti-pattern — that anti-pattern is dressing up finished work in spec clothing to pretend process was followed. Retrofit is different and legitimate: the spec is written **before** the intended change, describes current behavior as observed, and is used to lock that behavior so a refactor cannot silently break it.

Rules that keep Retrofit honest:

- Label the document `**Status:** Retrofit — unverified` in its metadata.
- Every requirement is written from **observed behavior** (what the code does), and each is marked `[observed]` until a test proves it.
- Convert `[observed]` requirements to verified as tests pass. Anything you cannot verify is an Open Question, never an assumption.
- Retrofit never proves the current behavior is *correct*, only *actual*. Deciding to keep it is a separate, explicit decision recorded in Context.

---

## The Spec Format

Nine mandatory sections — one front-matter section plus eight body sections. **No section is optional**: if a section does not apply, keep its header and write `N/A — [reason]` as its body, so a reviewer (and `spec_validator.py`) can see it was considered, not forgotten.

| # | Section | Key Rules |
|---|---------|-----------|
| 1 | **Title and Metadata** | Author, date, status (Draft / In Review / Approved / Superseded / Retrofit), reviewers, related specs |
| 2 | **Context** | Why this feature exists. 2-4 paragraphs, with evidence (metrics, tickets, research). |
| 3 | **Functional Requirements** | RFC 2119 keywords. Numbered `FR-N`. Each atomic and testable. |
| 4 | **Non-Functional Requirements** | Performance, security, accessibility, scalability, reliability — each with a **measurable threshold**. Numbered `NFR-P/S/A/SC/R-N`. |
| 5 | **Acceptance Criteria** | Given/When/Then. Every AC references at least one `FR-*` or `NFR-*`. One scenario per AC. |
| 6 | **Edge Cases** | Numbered `EC-N`, each stating condition **and** expected behavior separated by `->` or `→`. Cover failure modes for every external dependency. |
| 7 | **API Contracts** | TypeScript-style interfaces. Cover success **and** error responses. |
| 8 | **Data Models** | Table format (Field / Type / Constraints). Every entity from requirements has a model. |
| 9 | **Out of Scope** | Explicit exclusions `OS-N`, each with a reason. |

Optional: an **Open Questions** section (`- [ ] Q1: ... — Owner: ..., Due: ...`). Not mandatory, but if present it must be empty before status moves to `Approved` — the validator warns on any unchecked item.

### RFC 2119 Keywords

Use precisely; do not spend them casually.

| Keyword | Meaning | Testing implication |
|---------|---------|---------------------|
| **MUST** | Absolute requirement. Non-conformant without it. | Must have a passing test. Failure = release blocker. |
| **MUST NOT** | Absolute prohibition. | Must have a test proving this cannot happen. |
| **SHOULD** | Strongly recommended. Omit only with documented justification. | Should have a test. Omission requires written rationale. |
| **SHOULD NOT** | Strongly discouraged. Do only with documented justification. | Should have a test confirming the behavior does not occur. |
| **MAY** | Truly optional. Implementer's discretion. | Test optional. Document if implemented. |

Deep reference: [references/spec_format_guide.md](references/spec_format_guide.md) — section-by-section examples, good/bad requirement patterns, feature-type templates (CRUD, Integration, Migration), and a full worked Password Reset spec with extracted tests.

Pattern library: [references/acceptance_criteria_patterns.md](references/acceptance_criteria_patterns.md) — 36 ready Given/When/Then criteria across authentication, CRUD, search, file upload, payment, notification, negative testing, performance, and accessibility.

---

## Bounded Autonomy

Autonomy is earned by clarity. This is about **risk**, not trust: a clear spec means low risk of building the wrong thing, so you proceed; an ambiguous spec means high risk, so you stop.

### STOP and escalate when

1. **Scope creep.** The work requires something not in the spec — even something that seems obviously needed. Check Out of Scope first; it may be deliberately excluded.
2. **Ambiguity is high** (see the scoring scale below).
3. **A breaking change** is required — any change to an existing API contract, DB schema, or public interface. Always escalate.
4. **Security is touched** — auth, authorization, encryption, PII, rate limiting, input validation, file uploads, query construction, secrets. Always escalate, regardless of spec clarity.
5. **An NFR cannot be measured.** "MUST complete in < 500ms" with no way to benchmark = escalate rather than guess.
6. **Cross-team dependency.** Confirm the dependency before building against it.
7. **An unrelated bug is found.** File a separate issue; do not fix it inside a spec-scoped change.

### Continue autonomously when

1. The spec is Approved and the current requirement is unambiguous.
2. All acceptance criteria pass and you are refactoring internals with no behavior change.
3. Changes are additive and non-breaking.
4. The task is a direct translation of a well-defined acceptance criterion.
5. Error handling follows patterns already documented in the codebase.

### Ambiguity scoring

Score each requirement you implement, then act by band:

| Question | If yes |
|---|---|
| Can I write a test for this right now? | No → +20% |
| Are there multiple valid interpretations? | Yes → +20% |
| Does the spec contradict itself? | Yes → +30% |
| Am I assuming user behavior? | Yes → +15% |
| Does this depend on an undocumented external system? | Yes → +15% |

| Score | Action |
|---|---|
| 0-15% | Continue. Document your interpretation. |
| 16-30% | Continue with caution. Comment the interpretation, flag it in the PR. |
| 31-50% | **STOP.** Ask the spec author one specific question. Do not continue until answered. |
| 51%+ | **STOP.** The spec is incomplete. Request a revision. |

The shorthand "stop when ambiguity exceeds 30%" means the 31%+ band.

### Escalation format

Never escalate without a recommendation. Never present an open-ended question. Always give options.

```markdown
## Escalation: [Brief Title]

**Blocked on:** [requirement ID, e.g., FR-3]
**Question:** [Specific, answerable question — not "what should I do?"]
**Options considered:**
  A. [Option] — Pros: [...] Cons: [...]
  B. [Option] — Pros: [...] Cons: [...]
**My recommendation:** [A or B, with reasoning]
**Impact of waiting:** [What is blocked until this is resolved?]
```

Full decision matrix, breaking-change table, security checklist, and four escalation templates: [references/bounded_autonomy_rules.md](references/bounded_autonomy_rules.md).

---

## Workflow — 6 Phases

### Phase 1: Gather Requirements

**Goal:** understand what needs building and why.

1. Interview the user: What problem does this solve? Who are the users? What does success look like? What explicitly should NOT be built?
2. Read the existing code. Understand the current system before proposing changes.
3. Identify constraints: performance budgets, security requirements, backward compatibility.
4. List unknowns. Every unknown is a risk — surface it now, not mid-implementation.

**Exit criteria:** you can explain the feature to someone unfamiliar with the project in two minutes.

### Phase 2: Write Spec

**Goal:** produce a complete spec following the format above.

1. Fill every section. None left blank.
2. Number all requirements: `FR-*`, `NFR-*`, `AC-*`, `EC-*`, `OS-*`.
3. Use RFC 2119 keywords precisely, uppercase.
4. Write acceptance criteria in Given/When/Then.
5. Define API contracts in TypeScript-style types.
6. List explicit exclusions in Out of Scope.
7. Record anything unresolved in Open Questions.

**Exit criteria:** a developer who was not in the requirements meeting can implement the feature without asking clarifying questions.

### Phase 3: Validate Spec

**Goal:** verify the spec is complete, consistent, and implementable.

```bash
python scripts/spec_validator.py --file spec.md --strict
```

The bar is a **clean exit 0**: score 80+ AND zero errors AND zero warnings. Scoring 80+ with warnings still exits 1, so "80 or above" alone is not the bar. Warnings on sections you marked `N/A` are auto-downgraded to info and do not block.

Manual checklist (all must pass):

- [ ] Every functional requirement has at least one acceptance criterion
- [ ] Every acceptance criterion is testable (no subjective language)
- [ ] Every AC references at least one `FR-*` or `NFR-*`
- [ ] API contracts cover all endpoints mentioned in requirements
- [ ] Data models cover all entities mentioned in requirements
- [ ] Edge cases cover failure modes for every external dependency
- [ ] Every edge case states an expected behavior
- [ ] Out of Scope is explicit about what was considered and rejected
- [ ] Non-functional requirements have measurable thresholds

**Exit criteria:** validator exits 0 and every manual checklist item passes.

### Phase 4: Generate Tests

**Goal:** extract test cases from acceptance criteria *before* writing implementation.

```bash
python scripts/test_extractor.py --file spec.md --framework pytest --output tests/
```

Frameworks: `pytest`, `jest` (also covers Vitest), `go-test`. Pass `--json` to get the parsed criteria and edge cases as structured data instead of code.

1. Each acceptance criterion becomes one or more test cases.
2. Each edge case becomes a test case.
3. Tests are **stubs** — they define the assertion, not the implementation.
4. All tests must fail initially (the red phase).

Note: an edge case line with no `->` or `→` separator cannot yield an expected behavior. The extractor still emits a stub for it, marks the expectation `[UNSPECIFIED expected behavior]`, and exits 1 with a warning — fill in the separator in the spec and re-run rather than shipping an assertion-free test.

**Exit criteria:** a test file exists in which every test fails with "not implemented" or equivalent, and no warning is left standing.

### Phase 5: Implement

**Goal:** make failing tests pass, one acceptance criterion at a time.

1. Pick one acceptance criterion — start with the simplest.
2. Make its test(s) pass with minimal code.
3. Run the full suite. No regressions.
4. Commit.
5. Pick the next criterion. Repeat.

**Rules:**
- Do NOT implement anything not in the spec.
- Do NOT optimize before all acceptance criteria pass.
- Do NOT refactor before all acceptance criteria pass.
- If you discover a missing requirement, STOP and update the spec first.

**Exit criteria:** all tests pass. All acceptance criteria satisfied.

### Phase 6: Self-Review

**Goal:** verify the implementation matches the spec before marking done. Work the checklist below; if any item fails, fix it before declaring complete.

---

## Self-Review Checklist

- [ ] **Every acceptance criterion has a passing test.** No exceptions.
- [ ] **Every edge case has a test**, and each asserts the specified expected behavior.
- [ ] **No scope creep.** The implementation includes nothing outside the spec. If something extra crept in, update the spec or remove it.
- [ ] **API contracts match implementation.** Field names, types, status codes — all of it.
- [ ] **Error scenarios tested.** Every error response in the spec has a test that triggers it.
- [ ] **NFRs verified with evidence**, not assertion. If the spec says < 500ms, you have a benchmark, load test, or profile showing the threshold is met.
- [ ] **Data model matches.** No extra columns, no missing constraints.
- [ ] **Out-of-scope items not built.** Nothing from Out of Scope leaked in.

---

## Integration with TDD

This workflow and TDD are complementary, not competing. The handoff is at Phase 4: this skill produces the test stubs, TDD takes over from there. The spec says WHAT to test; TDD says HOW to implement.

```
Spec-Driven Development            TDD (Red-Green-Refactor)
────────────────────────         ──────────────────────────
Phase 1: Gather Requirements
Phase 2: Write Spec
Phase 3: Validate Spec
Phase 4: Generate Tests      ──→  RED    Tests exist and fail
Phase 5: Implement           ──→  GREEN  Minimal code to pass
   (after all ACs green)     ──→  REFACTOR  Clean internals only
Phase 6: Self-Review         ──→  VERIFY Implementation matches spec
```

Refactor belongs **after** all acceptance criteria are green — Phase 5 forbids it earlier — and Phase 6 is verification, a distinct step, not a second refactor pass.

Use `tdd-guide` for red-green-refactor discipline, coverage analysis, and framework-specific test patterns. Use this skill for defining what to build, acceptance criteria authoring, completeness validation, and scope control.

---

## Conflict Resolutions and Decision Rules

These are the resolutions reached when the source material gave inconsistent or competing guidance. They are the authoritative rules for this skill.

**R1 — How many mandatory sections: 8 or 9?**
The source said "8 mandatory sections" and then listed 9. Resolution: **9** — one front-matter section (Title and Metadata) plus eight body sections. The validator weights 8 body sections plus metadata for a total of 100. Both readings describe the same document; the count is now stated once, consistently. *Confidence: high — arithmetic is directly verifiable from the section list and the validator weights.*

**R2 — Is the gate "score 80+" or "clean exit"?**
Resolution: **clean exit 0**. `spec_validator.py` exits 1 on any warning and 2 on any error or (with `--strict`) on score < 80, so a spec can score 80+ and still fail. The 80+ figure is necessary but not sufficient. *Confidence: high — verified by running the validator.*

**R3 — Should a non-applicable section be omitted?**
No. Keep the header, write `N/A — [reason]` as the body. The validator locates sections by header; omitting the header scores 0 and raises a missing-section error. Warnings about an N/A-marked section (e.g. "no HTTP method found" on an N/A API Contracts) are auto-downgraded to info and excluded from the score deduction. *Confidence: high — verified by running the validator on a spec with an N/A section.*

**R4 — Is "SHOULD NOT" a first-class keyword?**
Yes. It was present in the reference guide and the validator's keyword set but missing from the main keyword table. The table above now includes it. *Confidence: high.*

**R5 — Does Open Questions matter?**
The generator emitted an Open Questions section with the rule that all items must be resolved before Approved, but neither the format guide's section list nor the validator recognized it. Resolution: it is an optional section that is nonetheless **enforced when present** — the validator warns on any unchecked `- [ ] Q-n:` item, and the Phase 3 checklist includes it. *Confidence: high — verified by running the validator.*

**R6 — Coarse "stop at 30% ambiguity" vs the graded 4-band scale.**
Both are the same rule at different zoom. The graded scale (0-15 / 16-30 / 31-50 / 51%+) is authoritative; "stop above 30%" is its shorthand for the 31%+ band. *Confidence: high.*

**R7 — The Iron Law vs. exploratory work.**
The original rule was unconditional, which is sound as a default and brittle in practice — real development sometimes needs an answer before a requirement can be written. Resolution: the Iron Law stands, with one **explicit, bounded Spike exception** (see above): time-boxed, labeled, discarded, output goes back into the spec. An unbreakable rule gets broken silently and untracked; a rule with one named, supervised door does not. *Confidence: medium — the exception is an addition, not something the source skill validated.*

**R8 — Full spec vs. lightweight process for small changes.**
Resolution: Mode 2 exists but is gated by four hard conditions. *Confidence: medium — same reasoning as R7; the gate is strict precisely because this is the path most likely to be abused.*

**R9 — Writing a spec for code that already exists.**
The source condemned "spec as post-hoc documentation." That condemnation stands for the dishonest use (dressing up finished work to fake process). It does not cover the legitimate case: reverse-engineering current behavior *before* a change, to make the change safe. Mode 3 covers that case with `Retrofit — unverified` labeling and `[observed]` markers. *Confidence: medium — the distinction is a judgment call, but the labeling makes the intent auditable.*

**R10 — Phase 6 is not a refactor phase.**
The source's TDD mapping put Phase 6 under "REFACTOR," but the Phase 6 content is verification, and Phase 5 already forbids refactoring before all criteria are green. Resolution: refactor sits inside Phase 5 (after green); Phase 6 is VERIFY. *Confidence: high.*

---

## Anti-Patterns

1. **Coding before spec approval.** "I'll start while it's being reviewed" produces code implementing a design the review may reject. Implementation waits for Approved.
2. **Vague acceptance criteria.** "Should work well" / "should be responsive" is untestable. Every criterion must be verifiable by a machine.
3. **Missing edge cases.** For every external dependency (API, database, file system, user input), specify at least one failure scenario — with its expected behavior.
4. **Spec as post-hoc documentation.** A spec written after the code cannot catch design errors; the design is already frozen. Relabel it documentation. (The legitimate pre-change variant is Mode 3 Retrofit, which is labeled as such.)
5. **Gold-plating beyond spec.** "While I was in there, I also added..." is untested, unreviewed code. If it is not in the spec, it does not get built — file a new spec.
6. **Acceptance criteria without traceability.** An AC that references no `FR-*` or `NFR-*` means a requirement is missing or the criterion is unnecessary.
7. **Skipping validation.** "Looks fine, let's start" turns into a blocking discovery mid-implementation. Always validate to a clean exit 0 first.
8. **Edge cases with no expected behavior.** A condition without an outcome is a observation, not a specification — the extractor will flag it; fix the spec instead of shipping an assertion-free test.
9. **Autonomy anti-patterns.** "I'll ask later," "it's obviously needed," "the spec is wrong so I'll fix it," "just this once," "I already built it." Each one is documented in [references/bounded_autonomy_rules.md](references/bounded_autonomy_rules.md) with the reason it fails.

---

## Tools

All scripts are pure Python standard library — no dependencies. Paths are relative to this skill directory.

| Script | Purpose | Key flags |
|--------|---------|-----------|
| `scripts/spec_generator.py` | Generate a spec template from a feature name and description | `--name`, `--description`, `--output`, `--format {md,json}` |
| `scripts/spec_validator.py` | Validate completeness; scores 0-100 | `--file`, `--strict`, `--json` |
| `scripts/test_extractor.py` | Extract test stubs from acceptance criteria and edge cases | `--file`, `--framework {pytest,jest,go-test}`, `--output`, `--json` |

```bash
# Generate a spec template
python scripts/spec_generator.py --name "User Authentication" \
  --description "OAuth 2.0 login flow" --output specs/auth.md

# Validate it (exit 0 only when clean; see R2)
python scripts/spec_validator.py --file specs/auth.md --strict

# Extract test stubs
python scripts/test_extractor.py --file specs/auth.md \
  --framework pytest --output tests/test_auth.py
```

Exit codes: `spec_validator.py` → 0 clean, 1 warnings, 2 errors (or `--strict` score < 80). `test_extractor.py` → 0 clean, 1 warnings (e.g. unparseable AC or edge case with no separator), 2 critical.

---

## Confidence and Unverified Claims

Stated so a reviewer can audit what is load-bearing and what is not.

**High confidence** (directly verified by reading the source and running the scripts):

- The 9-section format, the validator's section weighting (sums to 100), and the exit-code semantics (R1, R2, R3, R4, R5, R6, R10).
- The fixed edge-case extraction: the original silently dropped any `EC-N` line lacking a `->`/`→` separator. Reproduced, then fixed — the copy now emits a stub plus a warning instead of dropping the case.
- The N/A suppression and Open Questions checks were added and verified against test specs.

**Medium confidence** (sound reasoning, but an addition rather than a validated technique — flagged as such in R7, R8, R9):

- The Spike exception to the Iron Law. Standard industry practice for de-risking unknowns, but the source skill validated the unconditional rule; the exception is untested by it. If your organization genuinely forbids exploratory code, drop the exception and the Iron Law becomes unconditional again with no other changes.
- Mode 2 (Lightweight). The four gates are deliberately restrictive. If they are ever loosened, this skill degrades toward "skip the spec," which defeats its purpose.
- Mode 3 (Retrofit). The `[observed]` / `Retrofit — unverified` labeling is what keeps it honest; removing the labels collapses it into the anti-pattern in #4.

**Low confidence / unverified:**

- The "60-80% of defects originate in requirements" figure (from the source skill's rationale) is a commonly cited range, not a measurement from this project. Treat it as motivation, not as a number to quote in a report. The claim that requirements defects are cheaper to fix in a spec than in production does not depend on the specific percentage.
- No external sources were consulted. Everything here is derived from the source skill's own files, plus direct execution of its scripts.

---

## Bundled Files

```
spec-driven-development/
├── SKILL.md                              <- this file
├── scripts/
│   ├── spec_generator.py                 <- spec template generator
│   ├── spec_validator.py                 <- completeness validator (0-100)
│   └── test_extractor.py                 <- AC/EC -> test stub extractor
└── references/
    ├── spec_format_guide.md              <- section-by-section guide + worked example
    ├── acceptance_criteria_patterns.md   <- 36 Given/When/Then patterns
    └── bounded_autonomy_rules.md         <- stop/continue decision matrix
```

This skill is self-contained: the scripts and references it needs are bundled here and do not read from any other skill directory.

## Cross-References

- `tdd-guide` — red-green-refactor, coverage analysis, framework test patterns. Use after Phase 4.
- `spec-to-repo` — turns a finished spec into a runnable starter repository, any stack.
- `focused-fix` — deep-dive repair when a spec-driven implementation has systemic issues.
- `rag-architect` — technical design for retrieval/knowledge features, used inside a spec.
