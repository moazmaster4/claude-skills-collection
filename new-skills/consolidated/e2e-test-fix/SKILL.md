---
name: e2e-test-fix
description: >-
  Diagnose and fix failing, flaky, or intermittent end-to-end (Playwright) tests
  using a systematic four-category taxonomy. Use when the user says "fix test",
  "flaky test", "test failing", "debug test", "test broken", "test passes
  sometimes", "intermittent failure", "test failed in CI but passes locally",
  or describes a test that is green locally but red in CI. Covers reproduction,
  trace capture, root-cause categorization, targeted fixes, and verification.
version: 2.0.0
metadata:
  source_skills:
    - fix
  domain: engineering
  test_framework: playwright
---

# Fix Failing or Flaky E2E Tests

Diagnose and fix a Playwright test that fails deterministically or passes
intermittently, using a systematic taxonomy that routes each failure to one of
four root-cause categories with a specific remedy.

## When to Use

- A named e2e test fails, and you need the root cause rather than a guess.
- A test is flaky: it passes sometimes, fails sometimes, with the same code.
- A test or suite is green locally but red in CI (or the reverse).
- The user asks to "fix", "debug", or "stabilize" a test.

## When NOT to Use

- Unit or integration test failures that do not drive a browser — use the
  language's own test tooling; the categories below still apply mentally, but
  the commands and assertions are Playwright-specific.
- The app itself is broken and the test is correctly reporting it. Confirm by
  reproducing the failure manually in a browser first; if the app is at fault,
  fix the app, not the test.
- Performance/load testing. This skill targets correctness and determinism.

## Modes / Frameworks

Both modes come from the source skill `fix` and work together — Mode A gathers
evidence, Mode B interprets it.

**Mode A — Evidence gathering (reproduce, then capture).** Escalating run
strategies that turn an unreliable failure into a reproducible one, plus
trace capture on the exact run that failed. Use Mode A until you have a
concrete error or a failing trace in hand; do not categorize from a passing
run.

**Mode B — Taxonomy triage (the decision tree).** `flaky-taxonomy.md` in this
skill directory is the authoritative diagnostic instrument: a decision tree
that maps observed symptoms onto four categories (Timing/Async, Test
Isolation, Environment, Infrastructure). Load it in step 3 and follow it in
order — the categories are mutually exclusive and the tree's order is the
cheapest-first sequence.

## Conflict Resolutions (Decision Rules)

1. **Burn-in count: 20, not 10.** The `fix` skill's step 1 used
   `--repeat-each=10` for reproduction while its taxonomy decision tree used
   `--repeat-each=20`. **Resolution: use 20 everywhere.** Rationale: 20 is the
   reproduction threshold, and verifying with a smaller N than the
   reproduction N is incoherent — a test that flakes 1 run in ~15 passes a
   10-run gate roughly half the time. See step 5 for the verification gate.

2. **Retries and timeouts are infrastructure remedies, never root-cause fixes.**
   The taxonomy legitimately prescribes `retries: 2` and increased timeouts —
   but only under the **Infrastructure** category. **Decision rule:** if the
   failure categorized as Timing/Async, Test Isolation, or Environment, fix the
   root cause first; adding retries to mask it is a recurrence risk, not a fix.
   Only reach for retries when the cause is genuinely outside the test's
   control (browser crash, OOM, DNS, slow CI runners).

3. **A single passing run proves nothing.** "If the test passes, it's likely
   flaky" was imprecise. **Decision rule:** one pass means the failure is not
   deterministically reproducible from a single run — it is consistent with
   flakiness, and also with an environment-only failure. Escalate to burn-in
   (step 1b) before concluding "flaky".

4. **Trace capture must survive flakiness.** Running `--trace=on --retries=0`
   in isolation captures nothing when a flaky test happens to pass.
   **Resolution:** combine `--trace=on` with the burn-in repeat count so every
   run is traced, then open the trace for the run that actually failed.

## Procedure

`$ARGUMENTS` may contain any of: a test file path (`e2e/login.spec.ts`), a test
name (`"should redirect after login"`), or a description (`"the checkout test
fails in CI but passes locally"`). If no target is given, ask which test, or
run the suite and target the first failure.

### 1. Reproduce the Failure

```bash
npx playwright test <file> --reporter=list
```

**1a.** If it fails: you have a deterministic failure. Note the exact error and
go to step 2.

**1b. Burn-in** (it passed, or you suspect flakiness) — run 20 times:

```bash
npx playwright test <file> --repeat-each=20 --reporter=list
```

**1c. Parallel stress** (still passing, or the failure smells like cross-test
interference) — force contention:

```bash
npx playwright test --fully-parallel --workers=4 --repeat-each=5
```

If all of 1a–1c pass, do not invent a category: the failure is likely
environment-specific (go to step 3, Environment branch) or was already fixed
by unrelated changes.

### 2. Capture a Trace from the Failing Run

Trace every run so the failure is captured even when it flakes:

```bash
npx playwright test <file> --trace=on --retries=0 --repeat-each=20 --reporter=list
```

Open the failing run's trace via the HTML report (`npx playwright show-report`)
or drag `trace.zip` onto https://trace.playwright.dev. Inspect: the action
timeline, DOM snapshot at failure, network waterfall, and console errors.
Build a one-sentence hypothesis about what state the test expected vs. what
existed.

### 3. Categorize the Failure

Load `flaky-taxonomy.md` from this skill directory and follow its decision tree
in order. Summary of the four categories:

| Category | Symptom | Diagnosis |
|---|---|---|
| **Timing/Async** | Fails intermittently everywhere | `--repeat-each=20` reproduces locally |
| **Test Isolation** | Fails in suite, passes alone | `--workers=1 --grep "<test name>"` passes |
| **Environment** | Fails in CI, passes locally | Compare CI vs local screenshots/traces |
| **Infrastructure** | Random, no pattern | Error references browser internals |

Confirm the category against evidence from steps 1–2 before moving on. If two
categories seem to fit, the tree's order resolves it — take the first match.

### 4. Apply the Targeted Fix

**Timing/Async:**
- Replace `waitForTimeout()` with web-first assertions
- Add `await` to missing Playwright calls
- Wait for specific network responses before asserting
- Use `toBeVisible()` before interacting with elements

**Test Isolation:**
- Remove shared mutable state between tests
- Create test data per-test via API or fixtures
- Use unique identifiers (timestamps, random strings) for test data
- Check for database state leaks

**Environment:**
- Match viewport sizes between local and CI
- Account for font rendering differences in screenshots
- Use `docker` locally to match CI environment
- Check for timezone-dependent assertions

**Infrastructure:**
- Increase timeout for slow CI runners
- Add retries in CI config (`retries: 2`)
- Check for browser OOM (reduce parallel workers)
- Ensure browser dependencies are installed

Concrete before/after code patterns for each category are in
`flaky-taxonomy.md` — copy the matching pattern rather than improvising.

### 5. Verify the Fix

Run the test 20 times. All 20 must pass:

```bash
npx playwright test <file> --repeat-each=20 --reporter=list
```

If any run fails, return to step 3 and re-categorize — the fix addressed the
wrong category. Note that 20/20 raises confidence but does not *prove*
non-flakiness: a flake rate of 1-in-25 would still slip through. That residual
risk is exactly what step 6's safety net is for.

### 6. Prevent Recurrence

- Enable `trace: 'on-first-retry'` in the Playwright config (per decision rule
  2, this is detection tooling, not a mask for an unfixed root cause).
- Add `retries: process.env.CI ? 2 : 0` in CI if genuinely absent — only after
  the root cause is fixed, per decision rule 2.
- Add the applied fix pattern to the project's test conventions doc so the same
  mistake is not reintroduced elsewhere.

## Output

- **Root cause:** category + the specific issue within it
- **Evidence:** the command that reproduced it and what the trace showed
- **Fix applied:** with a diff
- **Verification:** N/N passes (state N; default 20)
- **Prevention:** recommendation from step 6

## Confidence & Unverified Claims

- **High confidence:** The four-category taxonomy, the burn-in/parallel
  reproduction strategy, the per-category fix patterns, and all Playwright
  flags used (`--repeat-each`, `--trace=on`, `--fully-parallel`, `--workers`,
  `--grep`, `--reporter=list`, `trace: 'on-first-retry'`, `retries`,
  `test.setTimeout`) are standard, internally consistent, and mutually
  corroborated between `SKILL.md` and `flaky-taxonomy.md` in the source skill.
- **Medium confidence:** The 20-run verification gate is a coherent
  improvement over the original 10, but its statistical justification (flake
  rate vs. pass-probability) is reasoned here, not measured against real
  flake-rate distributions. Treat 20 as a reasoned default, not a proven
  optimum.
- **Low confidence / unverified:** The claim that `docker` will match a CI
  environment is asserted by the source skill without a specific image or
  CI provider; verify the CI base image before relying on it. The
  timezone-safe date pattern (`toMatch(/\d{1,2}\/\d{1,2}\/\d{4}/)`) is a
  loose regex that also matches non-US formats — tighten it to the app's
  actual locale format before use.
- **Corrected in this version:** the dangling `Use /debug to analyze trace
  files` reference (no such skill exists — replaced with self-contained
  trace-reading via `show-report` / trace.playwright.dev); the 10-vs-20
  burn-in inconsistency; and the "passes ⇒ likely flaky" imprecision
  (see decision rules 1 and 3).
