---
name: test-reporting
description: >-
  Turn a test run into a report the team actually reads. Use when the user says
  "test report", "results summary", "test status", "show results", "how did
  tests go", "test dashboard", "what failed", "is the suite green", "send
  results to slack", "push results to testrail", "trend of test results", or
  asks what a Playwright JSON / JUnit XML results file means. Runs (or reuses)
  the suite, parses results into pass/fail/skip/flaky with failure detail,
  routes the report to every configured destination (markdown, HTML, Slack,
  TestRail, CI artifacts), and tracks pass-rate and flaky trends across runs.
version: 1.0.0
metadata:
  family: test-reporting
  domain: engineering / qa
  source_members:
    - report            # /root/.claude/skills/report (sole distinct member)
  duplicate_copies_collapsed:
    - /root/.claude/skills/playwright-pro/skills/report          # byte-identical
    - /root/.claude/skills/engineering-team/playwright-pro/skills/report  # byte-identical
  frameworks:
    - playwright (native JSON reporter)
    - any framework emitting JUnit XML (pytest, jest, vitest, mocha, go test, ...)
  outputs:
    - markdown report at test-reports/<date>-report.md
    - HTML report via playwright show-report
    - lossy Slack summary
    - TestRail result push (delegated)
    - trend.jsonl history
  bundled_assets:
    - scripts/render_report.py  # stdlib-only parser + renderer
---

# Test Reporting

Take a test run — one that just happened, or one the user points at — and
produce a report that answers "what passed, what broke, and what now?", then
deliver it wherever the team already looks.

This skill is the deep-dive specialization of the reporting function that
`e2e-testing` lists as its Mode 9. That skill covers the whole Playwright
lifecycle at a summary level; this one owns reporting end to end, including
non-Playwright suites, multi-destination fan-out, and trend analysis.

## When to use

- The user asks for a test report, results summary, or "how did tests go".
- A suite just ran and the user wants to know what failed and what to fix next.
- The user wants results pushed to Slack, TestRail, or surfaced in CI.
- The user hands over a Playwright JSON report or a JUnit XML file and asks
  what it means.
- The user asks whether the suite is getting better or worse over time.

**When NOT to use — sibling boundaries (all already merged elsewhere):**

| Don't do this | Use instead | Why |
|---|---|---|
| Analyze which product surfaces have no tests at all | `test-coverage-analysis` | That is *gap* analysis (surface vs. tests); this is *results* analysis (a run that happened). Different input, different question. |
| Sync cases/results with TestRail as the primary goal | `test-management-sync` | That skill owns the annotation bridge, run creation, and write gating. This skill *delegates* the push to it (see DR-6) rather than reimplementing it. |
| Diagnose or fix one flaky/failing test | `e2e-test-fix` | This skill reports the failure and names it; it does not repair tests. |
| Post-incident review, outage RCA, or a business post-mortem | `incident-response-management` / `plan-premortem` | Those own 5-Whys and the change register for *incidents*. Only Mode 5 below, a narrowly test-scoped variant, lives here. |
| Write or generate new tests | `test-generation`, `test-authoring` | Reporting stops at "here is the gap/next action". |

## Modes / Frameworks

| Mode | Method | Use when |
|---|---|---|
| **Mode 1 — Playwright native** | Run (or reuse) the suite with `--reporter=json`, walk the suites tree, classify each test, render the report | Default. The suite is Playwright. |
| **Mode 2 — Universal JUnit ingest** | Parse JUnit XML from any other framework into the same normalized shape | The suite is pytest / jest / vitest / go test / mocha, or a CI system already emits JUnit. |
| **Mode 3 — Multi-destination fan-out** | Detect every configured sink and deliver to all of them, markdown always | The user wants the report where the team already lives. |
| **Mode 4 — Trend & flaky tracking** | Append each run to `test-reports/trend.jsonl`, diff against the previous run | The user asks if things are improving, or which tests are newly flaky. |
| **Mode 5 — Recurring-failure deep-dive** | Apply a *test-scoped* 5-Whys + change register to failures that keep coming back | The same test fails run after run and "just fix it" is not working. |

**Decision rule:** Start in Mode 1 (or Mode 2 if the results are already JUnit).
Mode 3 runs as a delivery step on top of either. Mode 4 runs whenever a reports
directory exists or is created. Reach for Mode 5 only when Mode 4 shows a
failure recurring across three or more runs — before that, it is an ordinary
bug, not a systemic one.

## Decision rules (conflict resolutions)

**DR-1 — Never run the suite twice, and capture the JSON cleanly.** The source
member's step 2 told the agent to "read the JSON report" by re-running
`npx playwright test --reporter=json 2> /dev/null`. That re-runs the entire
suite a second time, doubling CI cost, and — worse — the second run can produce
*different* results than the one the report claims to describe, so the report
can misstate reality on a flaky suite. The source member also prescribed
`--reporter=json,html,list`, which chains three reporters to the same stdout
and interleaves their output — the progress lines land *inside* the JSON, so it
may not even parse. The correct procedure: run once, with the JSON reporter
alone, stdout to a file and stderr to a log:

```bash
mkdir -p test-reports
npx playwright test --reporter=json > test-reports/results.json 2> test-reports/test-output.log
```

Then parse that file. If a JSON report already exists on disk, **parse it and
do not re-run** — only re-run when the user explicitly asks to. *(Confidence:
high — the double-run is a plain reading of the source member's own steps 1 and
2; the stdout-interleaving issue follows directly from how chained reporters
share stdout.)*

**DR-2 — "Already run" must be verified, not assumed.** The source member
checked `ls -la test-results/ playwright-report/`, but `test-results/` holds
artifacts (screenshots, traces), not the JSON report. Its presence proves
nothing about results. Check for the JSON artifact itself
(`test-reports/results.json`, `results.json`, `test-output.log`) and confirm it
is newer than the last edit to the spec files. If in doubt, ask the user before
spending a full suite run. *(Confidence: high.)*

**DR-3 — Fan out to ALL configured sinks, not the first match.** The source
member's routing table reads as a single-choice router ("route automatically")
but its rows are independent actions. If both `TESTRAIL_URL` and
`SLACK_WEBHOOK_URL` are set, post to Slack *and* push to TestRail — a report
that reaches only one channel silently leaves half the team uninformed. The
markdown report is **always** written regardless; it is the lossless record.
*(Confidence: high — this is the only coherent reading for a reporting tool.)*

**DR-4 — Do not `show-report` in CI.** The source member listed "open or serve
the report" first, with a CI branch as an afterthought; `npx playwright
show-report` spawns a server and opens a browser, which hangs a headless CI
runner. Detect CI first (`CI` or `GITHUB_ACTIONS` env var set, or no display)
and only *say* where the HTML report is. *(Confidence: high.)*

**DR-5 — Flaky counts require retries > 0.** A test is only reported flaky when
it fails and then passes on a retry, which is impossible with `retries: 0`.
The toolkit's own convention is `retries: 2 in CI, 0 locally`, so a local run
will report *zero* flaky tests even on a suite riddled with them. State the
configured retry count next to the flaky figure, and never present "0 flaky"
from a zero-retry run as evidence of stability. *(Confidence: high.)*

**DR-6 — Delegate the TestRail push; do not reimplement it.** The source member
called `/pw:testrail push`, a command that may not exist in this environment,
and the push step it describes hardcodes TestRail status IDs (Pass 1, Fail 5,
Skip 2). Those are TestRail's *defaults*, but statuses are admin-customizable
per instance and can be renumbered. Hand the push to `test-management-sync`,
which resolves status IDs **by name** at runtime, gates writes behind user
confirmation, and resumes large pushes mid-stream. If that skill is unavailable,
follow its rules anyway (dynamic status lookup, confirm before write) or
decline the push and say why. *(Confidence: high — TestRail statuses are
documented as customizable.)*

**DR-7 — External sinks get lossy summaries.** The source member's Slack
template inlined `{{failed_details}}` — raw error text — into a shared channel.
Error bodies can contain absolute paths, internal hostnames, environment
values, or secrets from a logged object. Send test names and locations to
Slack; keep full error text in the markdown report and link to it. Cap the
failure list (three plus a "see full report" line) — a 400-line stack dump in
Slack is unreadable and unscannable. *(Confidence: high.)*

**DR-8 — "Passed" is derived, not a field.** Playwright's JSON report has no
`passed` key. `stats.expected` counts tests whose result matched their
*declared* `expectedStatus` — so a test marked `expectedStatus: 'failed'` that
did fail counts as `expected`. Walking the tree and bucketing by
`test.status` (`expected` / `unexpected` / `flaky` / `skipped`) is the reliable
classification. Treat an xfail test that unexpectedly *passed* as an
"unexpected pass", not a failure: reporting it red makes the suite look worse
than it is and trains people to ignore the report. *(Confidence: medium — the
schema is documented but field names vary across Playwright minor versions;
the bundled parser reads defensively and falls back to `stats` if the tree
walk finds nothing.)*

**DR-9 — GitHub Actions is not automatic.** The source member's row claimed
`.github/workflows/` present means "results go to PR comment via artifacts".
That is not something this skill can rely on: the HTML report appears as a CI
artifact only if the workflow uploads it with `actions/upload-artifact`, and
Playwright does not post PR comments by itself. If the user wants CI delivery,
either confirm the upload step exists in their workflow or add it. Do not
report "delivered to CI" when nothing was delivered. *(Confidence: high.)*

**DR-10 — Create the history yourself.** Trend analysis needs previous reports,
and nothing else in the toolkit creates `test-reports/`. The skill must
`mkdir -p test-reports/` on its first run and append a record to
`test-reports/trend.jsonl` every run — otherwise Mode 4 silently never works.
*(Confidence: high.)*

## Step-by-step procedure

### 1. Establish what the user has

Ask or detect:

- Is there a results artifact already? Look for `test-reports/results.json`,
  `results.json`, `test-results.json`, `junit.xml`, `report.xml`,
  `test-output.log`.
- What framework? Playwright → Mode 1. Anything emitting JUnit XML → Mode 2.
- Where should the report land? Check env: `TESTRAIL_URL`, `SLACK_WEBHOOK_URL`,
  `GITHUB_ACTIONS` / `CI`. Check for `playwright-report/`, `.github/workflows/`.

### 2. Obtain results — once

**Mode 1 (Playwright):** per DR-1/DR-2, only run if no valid artifact exists:

```bash
mkdir -p test-reports
npx playwright test --reporter=json > test-reports/results.json 2> test-reports/test-output.log
```

**Mode 2 (JUnit):** the user supplies the XML, or you produce it with the
framework's own flag — `pytest --junitxml=junit.xml`,
`jest --ci --reporters=default --reporters=jest-junit`,
`vitest run --reporter=junit`, `go test -json` (convert), etc. Note the
framework's reporter config, since the user will need it to repeat this.

### 3. Parse and classify

Use `scripts/render_report.py` (stdlib only, no install), or parse inline:

```bash
# Playwright
python3 scripts/render_report.py --playwright test-reports/results.json \
  --trend test-reports/ --out test-reports/$(date +%F)-report.md

# Any JUnit XML
python3 scripts/render_report.py --junit junit.xml --framework pytest \
  --trend test-reports/ --out test-reports/$(date +%F)-report.md
```

The exit code is non-zero when failures exist, so it composes with CI.

Extract: totals (passed / failed / skipped / flaky), per-test duration, failed
test names with error messages and file:line, flaky tests with retry counts,
per-project (browser) breakdown, and — for Playwright — TestRail case IDs from
`testrail` annotations (all annotations of that type, not just the first).

### 4. Render the markdown report (always)

The lossless record. See "Output format" below.

### 5. Fan out to every configured destination (Mode 3)

In order of safety:

1. **Markdown** — always, to `test-reports/<date>-report.md`.
2. **HTML** — `npx playwright show-report` *only* when not in CI (DR-4);
   otherwise state the path `playwright-report/index.html`.
3. **Slack** — lossy summary only (DR-7):
   ```bash
   curl -X POST "$SLACK_WEBHOOK_URL" -H 'Content-Type: application/json' \
     -d "{\"text\": \"$(render_slack_summary)\"}"
   ```
   Never inline raw error bodies.
4. **TestRail** — delegate to `test-management-sync` (DR-6). Confirm before any
   write.
5. **CI** — verify or add the `actions/upload-artifact` step before claiming
   delivery (DR-9).

### 6. Trend analysis (Mode 4)

`render_report.py --trend` appends today's record to `test-reports/trend.jsonl`
and diffs against the previous run: pass rate, failed/flaky/skipped deltas.
Report new failures distinctly from recurring ones — a brand-new red test is a
regression to bisect; a test failing for the fifth week is a different problem
entirely (Mode 5).

### 7. State the next action

Every report ends with one concrete next step, never just numbers:
failures → "fix these, starting with the first"; green but flaky → "quarantine
or harden these before they mask a real regression"; all green → "nothing to
fix" (say so plainly — a report that never says green is a report people stop
reading).

### Mode 5 — Recurring-failure deep-dive

When Mode 4 shows the same test failing across three or more runs, reporting
the failure again adds nothing. Run a *test-scoped* post-mortem:

1. **State the failure precisely** — expected vs. actual, which test, which
   project/browser, since which run, and how often (e.g. "fails 4 of the last
   6 runs, always on firefox").
2. **5 Whys, aiming at the system** — stop when you reach a condition a
   concrete change could fix. "The test is flaky" is a symptom; "the assertion
   races the network mock because no `route` fulfillment is awaited" is a
   cause.
3. **Contributing factors vs. root cause** — a retry that hides it, a shared
   fixture, a timing-dependent assertion, and CI matrix differences are
   *contributing*; the missing await or the shared mutable state is the *cause*.
4. **Warning signs missed** — did it fail intermittently before going red? Did
   a review flag it? Was the flaky count trending up and ignored?
5. **Change register** — each action with an owner, a date, and how to verify
   it worked ("Ali replaces `waitForTimeout` with `expect(loc).toBeVisible()`
   by Sep 24; verify the test passes 5 consecutive CI runs").

**Scope guard:** this is for *test* failures. For outages, security incidents,
or business post-mortems, use `incident-response-management` — its 5-Whys,
fishbone, and PIR tooling are fuller and it owns that domain. Do not run a
full post-mortem here; do not write to any incident system from this skill.

## Output format

```markdown
# Test Results — 2026-09-19

_Framework: playwright | Source: test-reports/results.json_

## Summary
- Passed: **110**
- Failed: **6**
- Skipped: 2
- Flaky: 3
- Total: 121
- Duration: 4m 12s

## Failed Tests
| Test | Error | File |
|---|---|---|
| rejects bad password | Timed out 30000ms waiting for getByRole('alert') | tests/auth/login.spec.ts:20 |

## Flaky Tests
| Test | Retries | File |
|---|---|---|
| checkout total | 1 | tests/checkout.spec.ts:44 |

## By Project
| Project | Passed | Failed | Duration |
|---|---|---|---|
| chromium | 60 | 3 | 2m 10s |
| firefox | 50 | 3 | 2m 02s |

## Trend (vs previous run)
- Pass rate: 91.2% -> 95.0%
- Failed: 12 -> 6 (-6)
- Flaky: 1 -> 3 (+2)

## Next action
Fix the 6 failing tests above; start with the first listed.
```

Add the **configured retry count** beside the flaky figure (DR-5) and, when
TestRail linkage exists, a case-mapping section. When the suite is green,
"Next action: All green. Nothing to fix." is a complete and correct report.

## Failure handling

- **Suite never finishes / interrupted:** Playwright sets
  `stats.interrupted`. Say "the run was interrupted" and report partial counts
  — do not present a partial run as a clean pass or fail.
- **Fatal errors** (unloadable test file, config error) appear in the top-level
  `errors[]` array, not in `stats`. Surface them separately; a report that says
  "0 failed" while a whole spec file failed to load is actively misleading.
- **No artifact and no permission to run:** say so and ask. Do not fabricate a
  report from memory of previous runs.
- **Missing MCP tools for the TestRail push:** report it as a configuration
  problem (server not connected in this session), not an auth failure, and
  still deliver the markdown and Slack reports.
- **Malformed JSON / XML:** the parser is defensive and falls back to the
  `stats` block; if even that is unreadable, report the parse failure with the
  offending file rather than emitting a zeroed-out report.

## Confidence & unverified claims

- **High** — Mode 1 procedure and all decision rules DR-1 through DR-10. The
  double-run, the unreliable `test-results/` check, the single-choice routing
  ambiguity, the hardcoded TestRail status IDs, and the unqualified GitHub
  Actions claim were all found as concrete defects in the source member and
  resolved above; none is speculative.
- **Medium** — the Playwright JSON schema used by `render_report.py` (top-level
  `config` / `stats` / `suites` / `errors`; `test.status` values `expected` /
  `unexpected` / `flaky` / `skipped`; `projectId`; `annotations`). This matches
  the documented reporter output, but field names shift between Playwright
  minor versions, and the search used to confirm it returned no citable
  sources. The parser reads every field defensively and degrades to the
  `stats` block, so a schema drift yields reduced detail, not a crash. Verify
  against one real report from the user's installed version before trusting
  the per-test detail fields.
- **Medium** — DR-2's freshness heuristic ("artifact newer than the last spec
  edit") is sound in principle but can misfire when specs are newer than the
  last run for unrelated reasons (an in-progress edit). When the stakes are a
  full CI run, ask instead of guessing.
- **Low** — Mode 5's test-scoped post-mortem. The technique (5 Whys,
  contributing-vs-root, change register) is borrowed from the `postmortem`
  member and is well-validated in its own domain, but its application to
  recurring *test* failures is an adaptation made in this merge, not a method
  that shipped in the source member. The three-run recurrence threshold is a
  judgment call, not a measured value.
- **Not verified** — whether the Slack webhook payload format matches a given
  workspace's expectations (Slack blocks vs. plain `text`); the plain-`text`
  form is the lowest-common-denominator default. `SLACK_WEBHOOK_URL` posting is
  untested against a live workspace in this consolidation.
- **Not verified** — no external sources were consulted for this family beyond
  the schema check described above; the reporting technique is self-evidently
  sound and needed no factual lookup.

## Cross-references

- **e2e-testing** — umbrella Playwright skill; this one is the deep-dive for
  its Mode 9 (report). Same procedure, more depth, plus non-Playwright support
  and trend tracking.
- **test-management-sync** — owns the TestRail push this skill delegates to
  (DR-6). Its dynamic status-ID lookup, write gating, and resumable pushes are
  authoritative; do not reinvent them here.
- **test-coverage-analysis** — gap analysis (what has no tests); complement to
  this skill's results analysis (what a run just did). A suite can be green and
  still have gaping holes — use both.
- **e2e-test-fix** — when this report names a failing or flaky test, that skill
  repairs it.
- **incident-response-management** — full postmortems and RCA for outages and
  incidents. Mode 5 here is deliberately narrower (test failures only).
