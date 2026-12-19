---
name: systematic-feature-repair
description: >-
  Use when the user wants a whole feature, module, or subsystem made to work
  end-to-end — NOT a quick single-bug fix. Triggers: "make X work", "fix the Y
  feature", "the Z module is broken", "focus on [area]", "this feature needs to
  work properly", "repair the [area] end to end", "the auth/payment/search
  feature is broken". Runs a strict 5-phase SCOPE -> TRACE -> DIAGNOSE -> FIX ->
  VERIFY protocol with full dependency mapping (inbound + outbound), risk
  labeling, and a 3-strike architectural escalation rule.
version: 2.0.0
license: MIT
metadata:
  family: systematic-feature-repair
  domain: engineering
  source_members:
    - focused-fix
  provenance: /root/.claude/skills/focused-fix/SKILL.md
---

# Systematic Feature Repair — Deep-Dive Repair of a Whole Feature

Everything in this skill is inherited from the `focused-fix` skill, audited and
hardened. The core protocol is unchanged: it was already sound.

## When to Use

Activate when the user asks to fix, debug, or make a **specific feature, module,
or area** work end to end.

Triggers:
- "make X work"
- "fix the Y feature"
- "the Z module is broken"
- "focus on [area]"
- "this feature needs to work properly"
- "repair [area] end to end"

**Do NOT use for a quick single-bug fix.** If the user reports one symptom with
one probable location, use a single-bug debugging skill instead. The dividing
question:

```dot
graph when_to_use {
    "User reports feature broken" -- "Single bug or symptom?";
    "Single bug or symptom?" -- "Use single-bug debugging skill" [label="yes"];
    "Single bug or symptom?" -- "Entire feature/module needs repair?" [label="no"];
    "Entire feature/module needs repair?" -- "Use systematic-feature-repair" [label="yes"];
    "Entire feature/module needs repair?" -- "Something else" [label="no"];
}
```

### Hard preconditions

1. **A reproduction must exist or be produced first.** Before diagnosis, you
   need a way to observe the feature failing. If you cannot reproduce it, your
   only job in Phase 1-3 is to build a reproduction (a script, a request, a test,
   a manual UI step). A fix you cannot demonstrate failing cannot be
   demonstrated fixed.
2. **A checkpoint must exist before Phase 4.** Before changing anything, make
   sure the working tree is committed, stashed, or otherwise recoverable
   (`git status` clean, or an explicit backup). Multi-file repairs without a
   rollback point are how afternoons end in `git reflog`.

## The Iron Law

```
NO FIXES WITHOUT COMPLETING SCOPE -> TRACE -> DIAGNOSE FIRST
```

If you have not finished Phase 3, you cannot propose fixes. Period.

**Violating the letter of these phases is violating the spirit of focused repair.**

## Modes

### Mode A — Full Repair (default)

The 5-phase protocol below. Use when the feature has multiple files, external
dependencies, consumers, or unclear failure mode. This is the standard case and
what "make X work" almost always means.

### Mode B — Time-Boxed Small-Feature Repair

Same five phases, but Phases 1-2 are explicitly budget-limited. Use when the
feature is genuinely small (1-3 files, few dependencies) — never as a shortcut
to skip phases. Phases 1-2 take minutes for small features; do them anyway.

Budget guidance: if Phase 2's dependency map grows past ~20 inbound edges, stop
expanding breadth and switch to tracing *only the paths the failing reproduction
actually touches*, depth-first. Note the truncation in the dependency map output.

## Protocol — follow these 5 phases IN ORDER

```dot
digraph phases {
    rankdir=LR;
    SCOPE [shape=box, label="Phase 1\nSCOPE"];
    TRACE [shape=box, label="Phase 2\nTRACE"];
    DIAGNOSE [shape=box, label="Phase 3\nDIAGNOSE"];
    FIX [shape=box, label="Phase 4\nFIX"];
    VERIFY [shape=box, label="Phase 5\nVERIFY"];
    SCOPE -> TRACE -> DIAGNOSE -> FIX -> VERIFY;
    FIX -> DIAGNOSE [label="fix broke\nsomething else"];
    FIX -> ESCALATE [label="3+ fixes\ncreate new issues"];
    ESCALATE [shape=doubleoctagon, label="STOP\nQuestion Architecture\nDiscuss with User"];
}
```

### Phase 1: SCOPE — Map the Feature Boundary

Before touching any code, understand the full scope of the feature.

1. Ask the user: "Which feature/folder should I focus on?" if not already clear.
2. Identify the PRIMARY folder/files for this feature.
3. Map EVERY file in that folder — read each one, understand its purpose.
4. Create a feature manifest:

```
FEATURE SCOPE:
  Primary path: src/features/auth/
  Entry points: [files imported by other parts of the app]
  Internal files: [files only used within this feature]
  Total files: N
  Total lines: N
```

5. **Regression fast-path:** run `git log --oneline -20 -- <feature-path>`.
   If the feature *used to work and recently broke*, do not hunt — diff. Find
   the commit(s) that touched the feature, read the diff, and treat that diff
   as the primary suspect list. This is often minutes vs. hours.

### Phase 2: TRACE — Map All Dependencies (Inside AND Outside)

Trace every connection this feature has to the rest of the codebase.

**INBOUND (what this feature imports):**
1. For every import statement in every file in the feature folder:
   - Trace it to its source
   - Verify the source file exists
   - Verify the imported entity (function, type, component) exists and is exported
   - Check if the types/signatures match what the feature expects
2. Check for:
   - Environment variables used (grep for `process.env`, `import.meta.env`,
     `os.environ`, etc.)
   - Config files referenced
   - Database models/schemas used
   - API endpoints called
   - Third-party packages imported (and their installed versions vs. declared)

**OUTBOUND (what imports this feature):**
1. Search the entire codebase for imports from this feature folder.
2. For each consumer:
   - Verify they import entities that actually exist
   - Check if they use the correct API/interface
   - Note any consumers using deprecated patterns

Output format:

```
DEPENDENCY MAP:
  Inbound (this feature depends on):
    src/lib/db.ts -> used in auth/repository.ts (getUserById, createUser)
    src/lib/jwt.ts -> used in auth/service.ts (signToken, verifyToken)
    @prisma/client -> used in auth/repository.ts
    process.env.JWT_SECRET -> used in auth/service.ts
    process.env.DATABASE_URL -> used via prisma

  Outbound (depends on this feature):
    src/app/api/login/route.ts -> imports { login } from auth/service
    src/app/api/register/route.ts -> imports { register } from auth/service
    src/middleware.ts -> imports { verifyToken } from auth/service

  Env vars required: JWT_SECRET, DATABASE_URL
  Config files: prisma/schema.prisma (User model)
  [If truncated under Mode B, state: "Traced only paths reached by the
   reproduction; N inbound edges untraced."]
```

### Phase 3: DIAGNOSE — Find Every Issue

Systematically check for problems. Run ALL of these checks:

**CODE QUALITY:**
- [ ] Every import resolves to a real file/export
- [ ] No circular dependencies within the feature
- [ ] Types are consistent across boundaries (no `any` at interfaces)
- [ ] Error handling exists for all async operations
- [ ] No TODO/FIXME/HACK comments indicating known issues

**RUNTIME:**
- [ ] All required environment variables are set (check .env)
- [ ] Database migrations are up to date (if applicable)
- [ ] API endpoints return expected shapes
- [ ] No hardcoded values that should be configurable
- [ ] **The reproduction from the preconditions actually runs and fails here**

**TESTS:**
- [ ] Run ALL tests related to this feature (find them by searching for imports
      from the feature folder)
- [ ] Record every failure with full error output
- [ ] Check test coverage — are there untested code paths?
- [ ] **If ZERO tests exist for the feature:** do not proceed to Phase 4 yet.
      Write a small characterization/baseline test suite that pins the feature's
      *current* behavior (even the buggy behavior, marked as such). Phase 5
      needs something to run. A feature with no tests and no reproduction cannot
      be verified by this protocol.

**LOGS & ERRORS:**
- [ ] Search for log files, error reports, or Sentry-style error tracking
- [ ] `git log --oneline -20 -- <feature-path>` for recent changes to this feature
- [ ] `git log --oneline -5 --all -- <files this feature depends on>` — did a
      dependency change break it?

**CONFIGURATION:**
- [ ] Verify all config files this feature depends on are valid
- [ ] Check for mismatches between development and production configs
- [ ] Verify third-party service credentials are valid (if testable)

**ROOT-CAUSE CONFIRMATION (self-contained):**
For each CRITICAL issue, confirm the root cause before adding it to the fix list.
Do this with the technique below — do not depend on an external debugging skill
being installed.

1. Write the hypothesis as a sentence: "I think X is the root cause because Y",
   where Y is evidence you actually observed (an error message, a diff, a traced
   value), not intuition.
2. Trace the data/control flow **backward** from the observed symptom to X.
   Compare what the code *does* against what each caller expects, layer by layer.
3. Add temporary diagnostic logging at each layer boundary if the failure spans
   components; read the actual runtime values. If you are reasoning about
   program state you have never printed, you are guessing.
4. **Falsify it:** state one observation that would prove the hypothesis wrong,
   then check for it. A hypothesis you cannot falsify is a story, not a
   diagnosis.
5. Only issues whose root cause survived step 4 go on the fix list. Everything
   else stays a symptom with the root cause marked `UNCONFIRMED`.

**RISK LABELING:**
Assign each issue a risk label:

| Risk | Criteria |
|---|---|
| HIGH | Public API surface / breaking interface contract / DB schema / auth or security logic / widely imported module (>3 callers) / git hotspot |
| MED | Internal module with tests / shared utility / config with runtime impact / internal callers of changed functions |
| LOW | Leaf module / isolated file / test-only change / single-purpose helper with no callers |

**SCOPE-CREEP GUARD:** LOW-risk issues that are unrelated to the reported
failure get *recorded* in the report and *not fixed* in Phase 4 unless the user
asked for a general cleanup. This protocol repairs a feature; it is not a
refactor pass. Say so in the final summary and offer them as a follow-up list.

Output format:

```
DIAGNOSIS REPORT:
  Issues found: N

  CRITICAL:
    1. [HIGH] [file:line] — description of issue. Root cause: [confirmed explanation]
    2. [HIGH] [file:line] — description of issue. Root cause: [confirmed explanation]

  WARNINGS:
    1. [MED] [file:line] — description of issue
    2. [LOW] [file:line] — description of issue

  DEFERRED (unrelated to reported failure):
    1. [LOW] [file:line] — description — not fixed, see follow-ups

  TESTS:
    Ran: N tests
    Passed: N
    Failed: N
    [list each failure with one-line summary]
```

### Phase 4: FIX — Repair Everything Systematically

Fix issues in this EXACT order — the **category order is the master sequence**
(see the decision rule below):

1. **DEPENDENCIES FIRST** — broken imports, missing packages, wrong versions
2. **TYPES SECOND** — type mismatches at feature boundaries
3. **LOGIC THIRD** — actual business-logic bugs
4. **TESTS FOURTH** — fix or create tests for each fix
5. **INTEGRATION LAST** — verify the feature works end-to-end with its consumers

**Rules:**
- Fix ONE issue at a time.
- After each fix, run the related test (or the reproduction) to confirm it works.
- If a fix breaks something else, STOP and re-evaluate (return to DIAGNOSE).
- Keep a running log of every change made.
- Fix HIGH-risk issues before MED, MED before LOW.
- Never change code outside the feature folder without stating why (see the
  allowlist below).

**DECISION RULE — category order vs. risk order (these two orderings can
conflict, e.g. a LOW-risk broken import vs. a HIGH-risk logic bug):**

- **Category order (deps -> types -> logic -> tests -> integration) is the
  master sequence.** It is causal: you cannot meaningfully fix logic that sits
  behind a broken import or a mismatched type — the fix will be built on code
  that does not resolve or type-check.
- **Risk tier sets urgency, verification depth, and tie-breaking.** Within a
  category, do HIGH before MED before LOW. Across categories, category wins.
  Exception: a HIGH-risk issue that is *independent* of all others and takes
  one line may be done first — but say that you are deviating and why.
- **Risk tier always controls verification**, regardless of category: every
  HIGH-risk fix requires running the reproduction plus consumer tests before
  you move on, not just the single related test.

**DECISION RULE — changing code outside the feature folder:**

The rule "never change code outside the feature folder" is a discipline rule,
not an absolute prohibition. It exists to stop band-aid patches in consumers.
Outside-folder changes are permitted, each with a stated reason and a risk
re-check, in exactly three cases:

1. **Updating consumers of a public API you changed.** If you changed the
   feature's exported signature, every caller must be updated in the same pass —
   leaving them broken is worse than touching them.
2. **Fixing a confirmed root cause that genuinely lives in a shared
   dependency.** If Phase 3 traced the failure to `src/lib/jwt.ts`, fix it there;
   working around it inside the feature is the band-aid this rule guards against.
3. **Fixing a config or migration file** the feature depends on.

In every case: state the file, the reason, and the risk label in the fix log
before editing. Never patch a *symptom* in a consumer to mask a *root cause* in
the feature — that is the one thing the rule always forbids.

**ESCALATION RULE — 3-Strike Architecture Check:**
If 3+ fixes in this phase create NEW issues (not pre-existing ones), STOP
immediately.

This pattern indicates an architectural problem, not a bug collection:
- Each fix reveals new shared state / coupling / a problem in a different place
- Fixes require "massive refactoring" to implement
- Each fix creates new symptoms elsewhere

**Action:** Stop fixing. Roll back the last change if it left things worse.
Tell the user: "3+ fixes have cascaded into new issues. This suggests the
feature's architecture may need rethinking, not patching. Here's what I've
found: [summary]. Should we continue fixing symptoms or discuss restructuring?"

Do NOT attempt fix #4 without this discussion.

Output after each fix:

```
FIX #1:
  File: auth/service.ts:45
  Issue: signToken called with wrong argument order
  Change: swapped (expiresIn, payload) to (payload, expiresIn)
  Test: auth.test.ts -> PASSES
  [Risk: HIGH] [Verification: reproduction + consumer tests run]
```

### Phase 5: VERIFY — Confirm Everything Works

After all fixes are applied:

1. Run ALL tests in the feature folder — every single one must pass.
2. Run ALL tests in files that IMPORT from this feature — must pass.
3. Run the full test suite if available — check for regressions.
4. **Run the original reproduction and confirm it now passes.** This is the
   single most important check and the one most often skipped.
5. If the feature has a UI, describe how to manually verify it.
6. Summarize all changes made, including any outside-folder changes and why.

Final output:

```
FEATURE REPAIR COMPLETE:
  Feature: auth
  Files changed: 4
  Total fixes: 7
  Tests: 23/23 passing
  Regressions: 0
  Reproduction: passes

  Changes:
    1. auth/service.ts — fixed token signing argument order
    2. auth/repository.ts — added null check for user lookup
    3. auth/middleware.ts — fixed async error handling
    4. auth/types.ts — aligned UserResponse type with actual DB schema

  Consumers verified:
    - src/app/api/login/route.ts OK
    - src/app/api/register/route.ts OK
    - src/middleware.ts OK

  Deferred (see scope-creep guard):
    - [LOW] auth/types.ts — deprecated UserLegacy type, unused. Follow-up.
```

## Red Flags — STOP and Return to the Current Phase

If you catch yourself thinking any of these, you are skipping phases:

- "I can see the bug, let me just fix it" -> STOP. You haven't traced dependencies yet.
- "Scoping is overkill, it's obviously just this file" -> STOP. That is always wrong for feature-level fixes.
- "I'll map dependencies after I fix the obvious stuff" -> STOP. You'll miss root causes.
- "The user said fix X, so I only need to look at X" -> STOP. Features have dependencies.
- "Tests are passing so I'm done" -> STOP. Did you run consumer tests too? Did the reproduction pass?
- "I don't need to check env vars for this" -> STOP. Config issues masquerade as code bugs.
- "One more fix should do it" (after 2+ cascading failures) -> STOP. Escalate.
- "I'll skip the diagnosis report, the fixes are obvious" -> STOP. Write it down.
- "The tests I just wrote pass, so the feature works" -> STOP. Tests you wrote after the fix prove nothing unless the pre-fix version failed them.
- "I can't reproduce it but I'm sure the fix is right" -> STOP. Go build the reproduction.

**ALL of these mean: Return to the phase you are supposed to be in.**

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "The feature is small, I don't need all 5 phases" | Small features have dependencies too. Phases 1-2 take minutes for small features — do them. |
| "I already know this codebase" | Knowledge decays. Trace the actual imports, don't rely on memory. |
| "The user wants speed, not process" | Skipping phases causes rework. Systematic is faster than thrashing. |
| "Only one file is broken" | If only one file were broken, the user would say "fix this bug", not "make the feature work." |
| "I fixed the tests, so it works" | Tests can pass while consumers are broken. Verify Phase 5 fully. |
| "The dependency map is too big to trace" | Then the feature is too big to fix without tracing — that is exactly why you need it. Switch to Mode B depth-first tracing of the reproduction's paths rather than giving up. |
| "Root cause is obvious, I don't need to confirm" | Confidently-obvious root causes are frequently wrong. Confirm with observed evidence and try to falsify it — see the root-cause protocol in Phase 3. |
| "3 cascading failures is normal for a big fix" | 3 cascading failures means you are patching symptoms of an architectural problem. |
| "There are no tests, so I'll just fix it carefully" | Without a baseline you cannot detect regressions. Write characterization tests first. |

## Anti-Patterns — NEVER do these

| Anti-Pattern | Why It's Wrong |
|---|---|
| Starting to fix code before mapping all dependencies | You'll miss root causes and create whack-a-mole fixes |
| Fixing only the file the user mentioned | Related files likely have issues too |
| Ignoring environment variables and configuration | Many "code bugs" are actually config issues |
| Skipping the test run phase | You can't verify fixes without running tests |
| Making changes outside the feature folder without explaining why | Unexpected side effects confuse the user |
| Fixing symptoms in consumer files instead of root cause in feature | Band-aids that break when the next consumer appears |
| Declaring "done" without running verification tests | Untested fixes are unverified fixes |
| Changing the public API without updating all consumers | Breaks everything that depends on the feature |
| Editing for minutes with no clean commit to roll back to | A cascading multi-file repair without a checkpoint is unrecoverable |
| Fixing every LOW-risk issue you notice while in there | Turns a repair into an unreviewed refactor |

## Related Skills

This skill is written to be fully self-contained; it does not require any other
skill. The following are optional and referenced only if installed:

- **`systematic-debugging`** (often packaged as `superpowers:systematic-debugging`) —
  if present, its root-cause investigation phase can replace the self-contained
  root-cause protocol in Phase 3 for a single complex bug.
- **`verification-before-completion`** (often `superpowers:verification-before-completion`) —
  if present, use it as an extra gate at the end of Phase 5 before claiming done.
- **`scope`** — if present, run it first when the blast radius of the feature is
  unclear, then this skill.

## Quick Reference

| Phase | Key Action | Output |
|---|---|---|
| SCOPE | Read every file, map entry points, check git history | Feature manifest |
| TRACE | Map inbound + outbound dependencies | Dependency map |
| DIAGNOSE | Check code, runtime, tests, logs, config; confirm + falsify root causes | Diagnosis report |
| FIX | Fix in order: deps -> types -> logic -> tests -> integration | Fix log per issue |
| VERIFY | Run all tests, check consumers, re-run reproduction, summarize | Completion report |

## Confidence & Unverified Claims

**Overall confidence in this skill: HIGH.** The 5-phase protocol, the dependency
map, the risk table, and the 3-strike escalation rule are operationally
executable and internally coherent. They were sound in the source skill and
remain unchanged.

**Changes made to resolve problems found in the source, with confidence:**

- *Dangling sub-skill references (HIGH).* The source made
  `superpowers:systematic-debugging` a **REQUIRED** sub-skill of Phase 3 and also
  required `superpowers:verification-before-completion` and `scope`. None of
  those skills exist in this installation. Making a required dependency of a
  core phase an external skill that may be absent is a live failure mode: the
  protocol would halt at Phase 3 with no fallback. Phase 3 now carries an
  inline, self-contained root-cause confirmation protocol (hypothesis ->
  backward trace -> boundary logging -> falsification), and all three external
  skills are demoted to optional enhancements.
- *Fabricated statistic (HIGH).* The source claimed "obvious root causes are
  wrong 40% of the time." No such measurement is cited or verifiable, and a
  precise number lends false authority to a rule of thumb. Removed the figure;
  the underlying point (confirm obvious-looking root causes) is retained as a
  principle.
- *Category order vs. risk order conflict (MEDIUM, resolved by explicit rule).*
  Phase 4 gave two orderings that can disagree: fix "in this EXACT order"
  (deps -> types -> logic -> tests -> integration) *and* "HIGH before MED, MED
  before LOW." A LOW-risk broken import and a HIGH-risk logic bug order
  differently under the two rules. Resolved: category order is master (it is
  causal), risk tier governs within-category ordering and always governs
  verification depth. The one-line-deviation exception is named explicitly.
- *Outside-folder rule tension (MEDIUM, resolved by explicit rule).* "Never
  change code outside the feature folder" conflicts with the anti-pattern
  "changing the public API without updating all consumers" and with the reality
  that a confirmed root cause may live in a shared dependency. Resolved with a
  three-case allowlist, each requiring a stated reason and risk re-check, while
  keeping the real prohibition (symptom patches in consumers).
- *Verification gap (MEDIUM).* The source never required re-running the
  *original reproduction* — it only required tests, and its own red flags
  acknowledge that passing tests are not proof. The reproduction is now a hard
  precondition and a mandatory Phase 5 check.
- *No-tests case missing (MEDIUM).* The source assumed tests exist. A feature
  with zero tests now requires a characterization baseline before Phase 4, or
  Phase 5 has nothing meaningful to run.
- *No rollback guidance (LOW).* Multi-file repair with no checkpoint is
  unrecoverable when fixes cascade. Added as a hard precondition plus rollback
  language in the escalation rule.
- *Scope creep (LOW).* Added the scope-creep guard so a repair does not silently
  become an unreviewed refactor.

**Known limits (LOW confidence in the guidance itself, not the protocol):**
- The Mode B time-box (stop breadth-tracing past ~20 inbound edges) is a
  heuristic, not a measured threshold. Treat it as a "notice you are deep and
  switch to depth-first" signal rather than a hard number.
- The 3-strike threshold is a judgment call. Two cascading failures on a
  genuinely tangled feature may be normal; the rule errs toward stopping early
  and talking to the user, which is the safe failure mode.
