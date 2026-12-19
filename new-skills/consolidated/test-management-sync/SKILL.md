---
name: test-management-sync
description: >-
  Sync automated tests with a test management system (TestRail). Use when the user mentions
  "testrail", "test management", "test cases", "test run", "sync test cases", "push results to
  testrail", "import from testrail", "test coverage report", "link playwright tests to testrail",
  or wants bidirectional traceability between Playwright specs and a test case repository.
version: 2.0.0
metadata:
  family: test-management-sync
  domain: engineering
  source_members:
    - testrail
  test_framework: playwright
  requires_mcp: true
---

# Test Management Sync (TestRail)

Bidirectional traceability between Playwright test specs and a TestRail test case repository:
import cases as specs, push run results back, create runs, audit linkage, and update cases.

## When to use

- The user wants TestRail cases turned into Playwright tests, or Playwright results pushed to TestRail.
- The user asks "which TestRail cases have no automated test?" or "is my suite in sync?".
- The user is preparing a regression run / sprint close-out and needs results landed in TestRail.

Do NOT use for: exploratory or manual test authoring, or for other TCM tools (qTest, Zephyr,
PractiTest, Xray). The MCP tool names below are TestRail-specific.

## Prerequisites — check all three before doing anything

1. **MCP server connected.** The `testrail_*` tools must actually be present in the current tool
   set. If they are not, tell the user which TestRail MCP server to install/configure and STOP.
   This check is the one most often skipped — env vars alone prove nothing.
2. **Environment variables:**
   - `TESTRAIL_URL` — e.g. `https://your-instance.testrail.io`
   - `TESTRAIL_USER` — the account email
   - `TESTRAIL_API_KEY` — API key (NOT the account password)
3. **Instance IDs known.** Resolve project/suite IDs first via `testrail_get_projects` and
   `testrail_get_suites` if the user gives names instead of numbers.

If any are missing, state exactly what to set and stop. Do not guess IDs.

## The bridge: the `testrail` annotation

Every Playwright test linked to TestRail carries one or more annotations. This annotation is the
entire linkage mechanism — sync is impossible without it.

```typescript
test('should login successfully', async ({ page }) => {
  test.info().annotations.push({ type: 'testrail', description: 'C12345' });
  test.info().annotations.push({ type: 'testrail', description: 'C12346' }); // one spec may cover several cases
  // ... test code
});
```

**Parse all annotations of `type: 'testrail'`**, not just the first — a single spec legitimately
covers multiple cases. Extract the case ID with `/C(\d+)/` and treat the numeric part as the ID.
Specs with zero such annotations are "unlinked" and must be reported, never silently dropped.

## Modes

All five modes are credited to the original `testrail` member. Modes 2 and 3 are the two most used.

### Mode 1 — Import: TestRail cases → Playwright specs

Ask for: a project ID and suite ID (section optional).

1. Call `testrail_get_cases` for the project/suite. **Page through results** — TestRail caps how
   many cases a single request returns, so loop with `limit`/`offset` until a short page comes back.
2. For each case, read title, preconditions, steps, and expected results.
3. Map to a Playwright test using the appropriate template (auth flow, form, data-table, etc.).
   Preconditions become `test.beforeEach`/setup; each documented step becomes an act block; the
   expected result becomes the assertion.
4. Stamp the `testrail` annotation with the case ID.
5. Write files grouped by TestRail section (one file per section is the usual layout).

### Mode 2 — Push: Playwright results → TestRail

Ask for: a run ID (or run it through Mode 3 first).

1. Run the suite with the JSON reporter:
   ```bash
   npx playwright test --reporter=json > test-results.json
   ```
2. Parse results; resolve each spec to its case IDs from annotations.
3. **Resolve status IDs dynamically** (see decision rule DR-1), then call `testrail_add_result`
   per case with: status, comment (error text on failure), and `elapsed` from the spec duration.
4. Report counts and every unmatched spec.

### Mode 3 — Create run

Ask for: project ID and a run name.

1. Scan the local spec tree for `testrail` annotations and collect the case ID set.
2. Call `testrail_add_run` with that case list.
3. Return the run ID — this is what Mode 2 needs.

### Mode 4 — Status / coverage audit (read-only, safe to run anytime)

1. Fetch cases from TestRail (paginated).
2. Scan local specs for `testrail` annotations.
3. Report the four-way coverage table (format below).

### Mode 5 — Update case in TestRail from a spec (highest-risk mode)

1. Read the spec that carries the given case ID.
2. Extract steps and expected results from the test code.
3. Call `testrail_update_case` with the extracted steps.

Treat this mode as a **draft generator, not a writer**: Playwright code is not structured
step/expected data, so extraction is heuristic. Show the user the proposed case update and get
confirmation before the write (see DR-4).

## Decision rules (conflict resolutions)

**DR-1 — Status IDs must not be hardcoded.** The original member hardcoded Pass→1, Fail→5,
Skip→2. Those are TestRail's *default* IDs, but statuses are configurable per instance and the
defaults can be renumbered. The correct procedure: call `get_statuses` once per session, build a
name→ID map, and map by *name*. Only fall back to the defaults if the MCP toolset exposes no
status lookup. Confidence: high (TestRail statuses are admin-customizable).

**DR-2 — What "Skip" means.** Playwright "skipped" is not a TestRail concept. Mapping skip →
status 2 officially means **Blocked**. That is a reasonable convention (skipped usually = blocked
by environment/data), but it is a choice, not a fact. Use Blocked for skipped specs *by default*
and say so in the report; if the user's skip reason is "not implemented yet," **Retest** (default
4) or leaving the case **Untested** is truer. Ask when the skip count is large. Confidence: medium.

**DR-3 — Cases in the run that no spec covers.** Leave them alone. Do not auto-mark them
Untested — an unmodified case already reads as untested in TestRail, and writing to it churns the
activity log. Only sweep them to Untested when the user explicitly asks for a full reset, and
confirm the count first. Report them as "uncovered" instead.

**DR-4 — Writes need a confirmation gate.** Modes 2, 3, and 5 mutate a shared system other teams
read. Default to showing a plan (counts + a sample of the first few writes) and proceeding on
user confirmation. Offer `--dry-run` semantics: compute everything, write nothing. Reads
(Modes 1's fetch, 4) and file generation into the repo need no gate, but Mode 1 overwriting
existing spec files does (see DR-5).

**DR-5 — Import overwrite policy.** Never overwrite an existing generated spec silently. On
collision, report the path and skip it, unless the user passes an explicit force/overwrite flag.
Hand-edited tests are usually more valuable than the generated version.

**DR-6 — Large pushes must be resumable.** For more than ~100 results, push in batches, keep a
tally of what has landed, and on failure retry only the remaining items rather than restarting.
Do not treat a mid-push network error as total failure (see "Failure handling").

## Step-by-step procedure (typical end-to-end)

1. Verify prerequisites (MCP tools present + env vars set). Stop and instruct if missing.
2. If the user gave project/suite *names*, resolve them to IDs with `testrail_get_projects` /
   `testrail_get_suites`.
3. If no run ID was supplied and results need pushing, run Mode 3 to create one (with DR-4 gate).
4. Run the Playwright suite with the JSON reporter.
5. Parse JSON → per-spec status, duration, error text, and case IDs from annotations.
6. Resolve status IDs by name (DR-1).
7. Gate on confirmation if writing (DR-4); push results with `testrail_add_result`, batching and
   resuming per DR-6.
8. Report using the output format below, including the coverage table and the unmatched lists.

## Output format

Always end with a summary block. Coverage/audit output uses this exact shape:

```
TestRail cases: 150
Playwright tests with TestRail IDs: 120
Unlinked TestRail cases: 30
Playwright tests without TestRail IDs: 15
```

For push operations:

```
Run: R842 ("Sprint 42 Regression")
Results pushed: 118   Passed: 110   Failed: 6   Blocked (skipped): 2
Unmatched specs (no TestRail ID): 3  → login.spec.ts:2, cart.spec.ts:14, ...
Errors retried: 1   Errors unresolved: 0
Link: https://your-instance.testrail.io/index.php?/runs/view/842
```

Include: operation summary with counts, any errors or unmatched cases, and a link to the
TestRail run/results. Unmatched items are reported, never silently dropped.

## Failure handling

- **Mid-push failure:** it is not a total loss. Already-pushed results are in TestRail; report
  the boundary, resume from there. Do not re-push completed items (avoids duplicate activity
  entries).
- **Rate limiting:** TestRail throttles the API. On 429/throttle errors, back off and resume.
  If the MCP toolset offers a batch endpoint (e.g. `add_results_for_cases`), prefer it over
  one-call-per-test for large runs. Confidence: medium — availability depends on the MCP server.
- **Missing MCP tools after env vars look correct:** the server is configured but not connected
  in this session. Report it as a config problem, not an auth problem.

## MCP tools used

| Tool | When |
|---|---|
| `testrail_get_projects` | Resolve project name → ID |
| `testrail_get_suites` | Resolve suite name → ID |
| `testrail_get_cases` | Read cases (paginated) — Modes 1, 4, 5 |
| `testrail_get_statuses` | Build status name → ID map — DR-1 |
| `testrail_add_case` | Create a new case |
| `testrail_update_case` | Update an existing case — Mode 5 |
| `testrail_add_run` | Create a test run — Mode 3 |
| `testrail_add_result` | Push an individual result — Mode 2 |
| `testrail_get_results` | Read historical results |

## Relationship to the `pw:testrail` plugin skill

The original `testrail` member also ships inside the Playwright plugin as the scoped `pw:testrail`
skill, and its `/pw:testrail import|push|run|status|update` command forms work there. Content is
identical, so there is no advice conflict. Decision rule: **use the plugin-scoped one when working
inside a Playwright project that has the plugin installed; use this skill everywhere else.** The
command forms shown in the plugin map 1:1 onto the modes above.

## Confidence & unverified claims

- **High:** The annotation mechanism as the sole bridge between specs and cases; that one spec
  may map to several cases; that a missing MCP toolset halts the skill regardless of env vars;
  DR-1 (statuses are instance-configurable, so IDs are not fixed); the default ID table
  (1 Passed, 2 Blocked, 3 Untested, 4 Retest, 5 Failed) as TestRail's out-of-the-box scheme.
- **Medium:** DR-2's skip→Blocked convention (defensible, but a team-specific choice);
  the exact pagination cap on `get_cases` (loop until a short page — do not assume a fixed
  number); the existence of a batch results endpoint in whatever MCP server is connected;
  the practical rate-limit behavior.
- **Low:** Mode 5's extraction quality. Deriving clean step/expected text from Playwright source
  is lossy and heuristic; expect human review before any `testrail_update_case` write. Also low:
  any assumption that generated import templates beat existing hand-written specs (they usually
  do not — hence DR-5).

Source for the status-ID scheme and its configurability: TestRail API v2 reference
(`add_result`, `get_statuses`). No other external claims are made.
