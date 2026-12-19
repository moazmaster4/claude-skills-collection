---
name: e2e-testing
description: >-
  Production-grade Playwright end-to-end testing toolkit. Use when the user
  mentions Playwright, E2E tests, end-to-end testing, browser tests, test
  suites, writing tests, generating tests, flaky or failing tests, test
  coverage gaps, test quality review, migrating from Cypress or Selenium to
  Playwright, setting up Playwright in a project, cross-browser testing,
  BrowserStack, cloud testing, browser matrix, testing on Safari or Firefox,
  browser compatibility, TestRail, test management, test cases, or test
  reports. Covers the full lifecycle: init, generate, review, fix, migrate,
  coverage, report, and cloud/TestRail integration. 55 test templates, 3
  specialist agents, 2 optional MCP integrations.
version: 2.0.0
metadata:
  family: e2e-testing
  domain: engineering
  tier: powerful
  source_members:
    - playwright-pro
    - browserstack
  bundled_assets:
    - templates/ (55 parametrizable test templates, 11 categories)
    - agents/test-architect.md
    - agents/test-debugger.md
    - agents/migration-planner.md
    - references/golden-rules.md
    - references/locators.md
    - references/assertions.md
    - references/fixtures.md
    - references/common-pitfalls.md
    - references/flaky-tests.md
    - references/flaky-taxonomy.md
    - references/anti-patterns.md
    - references/cypress-mapping.md
    - references/selenium-mapping.md
    - integrations/browserstack-mcp/ (optional MCP server)
    - integrations/testrail-mcp/ (optional MCP server)
    - integrations/mcp.json (MCP server registration template)
  language: typescript / javascript
  framework: "@playwright/test"
---

# E2E Testing (Playwright)

Full-lifecycle Playwright testing: scaffold a project, generate tests from a
spec or URL, review them against anti-patterns, fix flaky failures, migrate
from Cypress or Selenium, find coverage gaps, run across browsers on
BrowserStack, sync with TestRail, and report results.

This skill consolidates two members:
- **playwright-pro** — the full toolkit (init, generate, review, fix, migrate,
  coverage, report, testrail) plus its template library, agents, and reference
  docs.
- **browserstack** — cross-browser/cloud grid execution. This member also
  existed as an identical nested copy inside playwright-pro; the duplicate is
  collapsed into Mode 7 below.

## When to use

- Setting up Playwright in a new or existing project
- Generating tests from a user story, URL, component, or feature description
- Reviewing existing tests for anti-patterns and coverage gaps
- Diagnosing and fixing failing or flaky tests
- Migrating a suite from Cypress or Selenium
- Mapping what is tested vs. what is missing
- Running tests across browsers/devices (BrowserStack)
- Syncing cases and results with TestRail
- Producing a test report in the team's existing channel

## When NOT to use

- **Web scraping, form automation, screenshots for data pipelines, or
  anti-detection work** → use the `browser-automation` skill. That skill drives
  browsers to extract data and complete real-world tasks; this one drives them
  to assert application behavior.
- **Unit or integration testing of pure functions** → a test runner without a
  browser is cheaper and faster.

> Boundary rule (both skills mention "browser automation" as a trigger): the
> dividing line is intent. Output `expect()` in a `.spec.ts` = this skill.
> Output a JSON file of scraped data, a filled form, or a downloaded file =
> `browser-automation`.

## Golden rules (non-negotiable)

1. **`getByRole()` over CSS/XPath** — resilient to markup changes, mirrors how
   users and assistive technology perceive the page
2. **Never `page.waitForTimeout()`** — use `expect(locator).toBeVisible()` or
   `page.waitForURL()`
3. **Web-first assertions** — `expect(locator)` auto-retries;
   `expect(await locator.textContent())` does not
4. **Isolate every test** — no shared state, no execution-order dependencies
5. **`baseURL` in config** — zero hardcoded URLs in tests
6. **Retries: `2` in CI, `0` locally** — surface flakiness where it matters
7. **Traces: `'on-first-retry'`** — rich debugging artifacts without CI slowdown
8. **Fixtures over globals** — share state via `test.extend()`, not module-level
   variables
9. **One behavior per test** — multiple related `expect()` calls are fine
10. **Mock external services only** — never mock your own app; mock third-party
    APIs, payment gateways, email

## Locator priority

Use the first option that works (full cheat sheet in `references/locators.md`):

| # | Locator | Use for |
|---|---|---|
| 1 | `getByRole('button', { name: 'Submit' })` | Buttons, links, headings, form elements |
| 2 | `getByLabel('Email address')` | Form fields with associated labels |
| 3 | `getByText('Welcome back')` | Non-interactive text content |
| 4 | `getByPlaceholder('Search...')` | Inputs with placeholder text |
| 5 | `getByAltText('Company logo')` | Images with alt text |
| 6 | `getByTitle('Close dialog')` | Elements with a title attribute |
| 7 | `getByTestId('checkout-summary')` | When no semantic option exists |
| 8 | `page.locator('.legacy-widget')` | CSS/XPath — absolute last resort |

## Modes

Each mode is a distinct, named approach. They are complementary, not
duplicative — pick by what the user asked for.

### Mode 1 — Init (source: playwright-pro, `/pw:init`)

Scaffold a production-ready Playwright setup.

1. **Analyze the project** — framework from `package.json`, TypeScript iff
   `tsconfig.json` exists, whether Playwright is already installed, existing
   test dirs, existing CI config.
2. **Install** — `npm init playwright@latest -- --quiet`, or manually
   `npm install -D @playwright/test` then
   `npx playwright install --with-deps chromium`.
3. **Generate `playwright.config.ts`** adapted to the framework
   (Next.js/Vite/Nuxt → `:3000`/`:5173`/`:3000` with a `webServer` block;
   Angular → `:4200`; no framework → omit `webServer`).
4. **Create the folder structure** — `e2e/{fixtures,pages,test-data}` plus an
   example spec.
5. **Generate the CI workflow** (`.github/workflows/playwright.yml` or a GitLab
   stage), update `.gitignore`, add npm scripts (`test:e2e`, `test:e2e:ui`,
   `test:e2e:debug`).
6. **Verify** — run `npx playwright test`; if it fails, fix before finishing.

### Mode 2 — Generate (source: playwright-pro, `/pw:generate`)

Produce production-ready tests from a user story, URL, component path, or
feature name.

1. **Understand the target** — parse the input; read component source if a path
   was given.
2. **Explore** — `playwright.config.ts` for `testDir`/`baseURL`/`projects`,
   existing test conventions, page objects, fixtures, auth setup.
3. **Select a template** from `templates/` (see table below) and replace the
   `{{placeholders}}`.
4. **Write the test** — Arrange/Act/Assert inside `test.describe()`, locator
   priority above, web-first assertions, `baseURL`-relative navigation,
   descriptive names, and edge/error cases alongside the happy path.
5. **Match project conventions** — `.spec.ts` vs `.spec.js`, existing page
   objects/fixtures, test-data directory.
6. **Generate supporting files** — a page object when a test touches 5+ unique
   locators on one page; a fixture when shared setup is needed; test data when
   the input is structured.
7. **Verify** — `npx playwright test <file> --reporter=list`. If it fails, fix
   the test (not the app); if it is an app bug, report it to the user.

Template index by scenario:

| If testing... | Template directory |
|---|---|
| Login/auth flow | `templates/auth/` (8) |
| CRUD operations | `templates/crud/` (6) |
| Checkout/payment | `templates/checkout/` (6) |
| Search/filter UI | `templates/search/` (5) |
| Form submission | `templates/forms/` (6) |
| Dashboard/data | `templates/dashboard/` (5) |
| Settings page | `templates/settings/` (4) |
| Onboarding flow | `templates/onboarding/` (4) |
| Notifications/toasts | `templates/notifications/` (3) |
| API endpoints | `templates/api/` (5) |
| Accessibility | `templates/accessibility/` (3) |

### Mode 3 — Review (source: playwright-pro, `/pw:review`)

Audit test files against 20 anti-patterns (full list in
`references/anti-patterns.md`), score each 1–10, and report findings with
line numbers and corrected code. Offer to apply fixes, asking before editing.

**Critical (must fix):** `waitForTimeout()`, non-web-first assertions,
hardcoded URLs, CSS/XPath when a role locator exists, missing `await`, shared
mutable state, execution-order dependencies.
**Warning (should fix):** tests over 50 lines, magic strings, missing error
cases, unnecessary `page.evaluate()`, `describe` nesting deeper than 2 levels,
generic test names.
**Info (consider):** page objects for complex pages, factory/fixture test data,
a11y assertions, visual regression, console-error assertions, avoiding
`networkidle`, `describe` grouping.

### Mode 4 — Fix (source: playwright-pro, `/pw:fix`)

Diagnose a failing or flaky test through a four-category taxonomy
(decision tree in `references/flaky-taxonomy.md`).

1. **Reproduce** — single run for the error, then burn-in
   (`--repeat-each=10`), then parallel stress
   (`--fully-parallel --workers=4 --repeat-each=5`).
2. **Capture a trace** — `--trace=on --retries=0`.
3. **Categorize:**

| Category | Symptom | Diagnosis |
|---|---|---|
| Timing/Async | Fails intermittently everywhere | `--repeat-each=20` reproduces locally |
| Test Isolation | Fails in suite, passes alone | `--workers=1 --grep "<name>"` passes |
| Environment | Fails in CI, passes locally | Compare CI vs local screenshots/traces |
| Infrastructure | Random, no pattern | Error references browser internals |

4. **Apply the targeted fix** per category (see the reference for code).
5. **Verify** — 10/10 passes on `--repeat-each=10`. Any failure → back to step 3.
6. **Prevent recurrence** — CI retries, `trace: 'on-first-retry'`, and add the
   fix pattern to the project's test conventions doc.

### Mode 5 — Migrate (source: playwright-pro, `/pw:migrate`)

Convert a Cypress or Selenium suite file-by-file. Detect the source framework,
assess scope (small 1–10 sequential / medium 11–30 in batches of 5 / large 31+
parallelized), run Mode 1 if Playwright is absent, then convert per the mapping
tables in `references/cypress-mapping.md` and `references/selenium-mapping.md`:

```
cy.visit(url)            → page.goto(url)
cy.get(sel)              → page.locator(sel) or page.getByRole(...)
cy.type(text)            → locator.fill(text)
cy.should('be.visible')  → expect(locator).toBeVisible()
cy.intercept()           → page.route()
driver.findElement(...)  → page.locator(...) or page.getByRole(...)
WebDriverWait + EC       → expect(locator).toBeVisible()
driver.switchTo().frame()→ page.frameLocator()
```

Upgrade selectors during conversion (`#id` → `getByTestId`/`getByRole`,
XPath → role-based). Map Cypress custom commands → fixtures, Selenium page
objects → Playwright page objects. Verify each converted file before moving on.
**Ask the user before deleting the old suite or its dependencies.**

### Mode 6 — Coverage (source: playwright-pro, `/pw:coverage`)

Map every testable surface (routes, interactive components, API endpoints,
multi-step user flows) against existing `*.spec.*` files into a coverage
matrix, then prioritize gaps by business impact (critical: auth, payment,
core features; high: CRUD, search, navigation; medium: settings, edge cases;
low: static pages) and produce a test plan with template + effort estimate per
gap. Offer to auto-generate the top N gaps via Mode 2.

### Mode 7 — BrowserStack / cross-browser (source: browserstack)

Run the suite on BrowserStack's cloud grid for cross-browser and cross-device
coverage.

**Prerequisites:** `BROWSERSTACK_USERNAME` and `BROWSERSTACK_ACCESS_KEY` must
be set. If they are not, tell the user they come from
[browserstack.com/accounts/settings](https://www.browserstack.com/accounts/settings)
and stop.

Sub-operations:
- **setup** — add BrowserStack `connectOptions` projects to
  `playwright.config.ts` (config below), plus an npm script.
- **run** — verify credentials, run the BrowserStack projects, monitor, report
  per browser.
- **results** — pull builds/sessions via the BrowserStack MCP tools; format a
  table with per-session status, browser/OS, duration, and video/log links.
- **browsers** — list available Playwright-compatible browser/OS combinations.
- **local** — `npm install -D browserstack-local` and add a tunnel to reach
  localhost or staging behind a firewall.

**Corrected config** (see conflict R2 for why the original project names were
broken):

```typescript
import { defineConfig } from '@playwright/test';

const isBS = !!process.env.BROWSERSTACK_USERNAME;

const bsCaps = (browser: string, os: string, osVersion: string) =>
  encodeURIComponent(JSON.stringify({
    browser,
    browser_version: 'latest',
    os,
    os_version: osVersion,
    'browserstack.username': process.env.BROWSERSTACK_USERNAME,
    'browserstack.accessKey': process.env.BROWSERSTACK_ACCESS_KEY,
  }));

export default defineConfig({
  // ... existing config
  projects: isBS ? [
    {
      name: 'chrome',
      use: { connectOptions: { wsEndpoint: `wss://cdp.browserstack.com/playwright?caps=${bsCaps('chrome', 'Windows', '11')}` } },
    },
    {
      name: 'firefox',
      use: { connectOptions: { wsEndpoint: `wss://cdp.browserstack.com/playwright?caps=${bsCaps('playwright-firefox', 'Windows', '11')}` } },
    },
    {
      name: 'webkit',
      use: { connectOptions: { wsEndpoint: `wss://cdp.browserstack.com/playwright?caps=${bsCaps('playwright-webkit', 'OS X', 'Ventura')}` } },
    },
  ] : [
    // ... local projects fallback
  ],
});
```

Run with: `npx playwright test --project=chrome --project=firefox --project=webkit`.

BrowserStack MCP tools: `browserstack_get_plan` (account limits),
`browserstack_get_browsers` (available browsers), `browserstack_get_builds`,
`browserstack_get_sessions`, `browserstack_get_session` (video + logs),
`browserstack_update_session` (mark pass/fail), `browserstack_get_logs`.

### Mode 8 — TestRail sync (source: playwright-pro, `/pw:testrail`)

**Prerequisites:** `TESTRAIL_URL`, `TESTRAIL_USER`, `TESTRAIL_API_KEY`. If
unset, tell the user how to configure them and stop.

- **import** — fetch cases via `testrail_get_cases`, generate Playwright tests
  from them, and stamp each with `test.info().annotations.push({ type: 'testrail', description: 'C12345' })`.
- **push** — run with `--reporter=json`, map each test to its case ID from the
  annotation, then `testrail_add_result` per test.
- **run** — create a run containing every case ID found in annotations.
- **status** — report coverage between TestRail cases and local tests
  (linked / unlinked / unannotated).
- **update** — write a test's steps/expected results back into a TestRail case.

Other MCP tools: `testrail_get_projects`, `testrail_get_suites`,
`testrail_add_case`, `testrail_update_case`, `testrail_add_run`,
`testrail_get_results`.

### Mode 9 — Report (source: playwright-pro, `/pw:report`)

Generate reports that plug into existing tooling — zero new dependencies.

1. Run tests if no recent results exist
   (`npx playwright test --reporter=json,html,list 2>&1 | tee test-output.log`).
2. Parse the JSON report for totals, per-test duration, failures, and flaky
   (passed-on-retry) results.
3. **Route automatically** by what is configured:
   `TESTRAIL_URL` → push via Mode 8; `SLACK_WEBHOOK_URL` → post a summary;
   `.github/workflows/` → results surface on the PR; `playwright-report/` →
   serve the HTML report; none → markdown.
4. Always also write a markdown report to `test-reports/<date>-report.md`
   (summary counts, failed-test table with errors, flaky table, per-project
   breakdown).
5. If historical reports exist, add trend analysis (pass rate over time,
   newly-flaky tests, new vs. recurring failures).

## Conflict resolutions (decision rules)

Contradictions found across the two members (and inside playwright-pro
itself), resolved explicitly.

### R1 — browserstack is a subset of playwright-pro, not a peer

The top-level `browserstack` member and the nested
`playwright-pro/skills/browserstack/SKILL.md` are **byte-identical**, and
playwright-pro's own top-level SKILL.md already advertises `/pw:browserstack`.
So there is no genuine methodology conflict — browserstack contributes one
mode (Mode 7) and one real asset (the `connectOptions` config pattern and the
BrowserStack MCP tool table). Everything else is playwright-pro.
**Confidence: high** (verified by diffing the two files).

### R2 — Broken project-name / `--project` filter coupling (bug fix)

The original browserstack config defined projects named
`chromelatestwindows-11`, `firefoxlatestwindows-11`, `webkitlatestos-x-ventura`,
but the run commands and npm script filtered with `--project='chrome@*'`. Two
problems: the names do not match the filter, and the `@*` suffix is the
**shard** syntax (`name@shard`), not a wildcard — so on a real Playwright
install those filters match nothing and the cloud projects silently never run.

Resolution: rename projects to plain `chrome` / `firefox` / `webkit` and filter
with `--project=chrome --project=firefox --project=webkit`, as shown in Mode 7.
This keeps names short, makes the filter obviously correct, and still lets the
local fallback projects coexist under the `isBS` switch.
**Confidence: high** (the shard syntax and substring matching behavior are
documented Playwright CLI semantics).

### R3 — Redundant credential prefixing (bug fix)

The original run step wrapped the command in
`BROWSERSTACK_USERNAME=$BROWSERSTACK_USERNAME ...`, which sets the variable to
itself and is a no-op. Credentials must simply be present in the environment
(export them once, or provide them via CI secrets). Removed in Mode 7.
**Confidence: high.**

### R4 — TestRail status IDs: "skip" maps to Blocked, not Skipped

The push flow maps Pass → `status_id: 1`, Fail → `5`, Skip → `2`. TestRail's
default statuses are 1=Passed, 2=Blocked, 3=Untested, 4=Retest, 5=Failed —
there is **no default "Skipped"** status. So `2` deliberately routes skipped
tests to **Blocked**, which is a reasonable choice (a test that did not run
because it was blocked), but it is not obvious and should be labeled. If the
instance defines a custom Skipped status, use its ID instead — fetch the real
list with `GET /api/v2/get_statuses` rather than assuming 1/2/5.
**Confidence: medium** (the five default IDs are stable and well documented,
but "skip should be Blocked" is an interpretive call, and custom statuses vary
per instance).

### R5 — Locator priority: use the 8-item list, not the 6-item one

playwright-pro states the priority twice with different lengths: a 6-item list
(role, label, text, placeholder, testId, CSS) and an 8-item list that also
includes `getByAltText` and `getByTitle`. The 8-item list is the complete one
and matches the agent context file. Use it. **Confidence: high.**

### R6 — Hardcoded `{{baseUrl}}` in templates vs. golden rule 5

Golden rule 5 says zero hardcoded URLs, but `templates/auth/login.md` navigates
to `{{baseUrl}}/login` with the full host as a placeholder. When *generating*,
resolve this in favor of the rule: emit `page.goto('/login')` and put the host
in `playwright.config.ts` `baseURL`. The templates are skeletons to adapt, not
output to copy verbatim — always strip the host during generation.
**Confidence: high.**

### R7 — CI workers: 1 or 2?

`init` scaffolds `workers: process.env.CI ? 1 : undefined` for Next.js;
`flaky-tests.md` recommends `workers: process.env.CI ? 2 : undefined`. Both are
conditionally right:

- **Use `1` in CI when a `webServer` block runs the dev server** — parallel
  workers can contend for the same port and for the server's startup state.
- **Use `2` (or higher) in CI for a static/already-hosted app** — the suite
  finishes materially faster and flakiness is not port-related.

Decide by whether the config boots its own server. **Confidence: medium**
(both values appear in the source material with different justifications; the
webServer/port mechanism is the defensible criterion).

### R8 — "Top 10 pitfalls" vs. "top 20 anti-patterns"

The README claims "common pitfalls (top 20, ranked by frequency)" while
`common-pitfalls.md` documents 10 and `anti-patterns.md` documents 20.
Resolution: they are two different artifacts — `common-pitfalls.md` is the
top-10 quick reference; `anti-patterns.md` is the full 20-item checklist used
by Mode 3. The README's phrasing conflated them. **Confidence: high.**

### R9 — `networkidle`: avoid in tests, despite being a scraping default

`common-pitfalls.md` #7 says avoid `waitUntil: 'networkidle'` in tests because
it hangs unpredictably; the browser-automation skill (a different family) uses
it routinely for scraping. Both are right in their own context: tests should
assert on specific content, scrapers often have nothing better to anchor on.
Keep the test-side prohibition here. **Confidence: high.**

## Step-by-step procedure (recommended sequence)

```
1. Mode 1 (init)        → config, CI, folder structure, first smoke test
2. Mode 2 (generate)    → tests from spec/URL/component
3. Mode 3 (review)      → ALWAYS after generate; catches locator anti-patterns
                          and missing assertions automatically
4. Mode 4 (fix)         → when CI goes red; categorize before touching code
5. Mode 6 (coverage)    → after generate to find the gaps you did not think of
6. Mode 7 (browserstack)→ before release, for cross-browser confidence
7. Mode 9 (report)      → route results to wherever the team already looks
```

**Validation checkpoints:**
- After **generate** → always run **review** before committing.
- After **fix** → re-run the full suite locally (`npx playwright test`) to
  confirm the fix introduced no regressions.
- After **migrate** → run **coverage** to confirm parity with the old suite
  *before* decommissioning Cypress/Selenium.

## Output format

- **Generated tests** — `*.spec.ts` (or `.spec.js`), plus page objects
  (`*.page.ts` under `pages/`), fixtures, and test-data files as needed.
- **Review** — per-file score out of 10 with critical/warning/info findings,
  line numbers, the corrected code, and a summary (files, average score,
  critical count, coverage gaps).
- **Fix** — root-cause category, the specific issue, the fix as a diff, the
  10/10 verification result, and a prevention recommendation.
- **Coverage** — coverage matrix table, coverage estimate, prioritized gap
  list with effort estimates, optional auto-generation.
- **BrowserStack** — cross-browser results table: per-browser pass/fail,
  duration, dashboard links for video/screenshots, browser-specific failures
  highlighted.
- **TestRail** — operation summary with counts, any errors or unmatched cases,
  link to the run/results.
- **Report** — markdown to `test-reports/<date>-report.md` (summary counts,
  failed/flaky tables, per-project breakdown, trend comparison), optionally
  mirrored to Slack or TestRail.

## Integration setup (optional)

Both integrations are optional; the skill works fully without them.

```bash
# TestRail
export TESTRAIL_URL="https://your-instance.testrail.io"
export TESTRAIL_USER="your@email.com"
export TESTRAIL_API_KEY="your-api-key"

# BrowserStack
export BROWSERSTACK_USERNAME="your-username"
export BROWSERSTACK_ACCESS_KEY="your-access-key"
```

MCP server registration is templated in `integrations/mcp.json`; the two
servers live in `integrations/browserstack-mcp/` and
`integrations/testrail-mcp/`. If an MCP runtime is unavailable, both Mode 7 and
Mode 8 still work — drive the BrowserStack REST API and the TestRail v2 API
directly with `curl`/`request` instead of the named MCP tools.

## Specialist agents

| Agent | Role | Writes files? |
|---|---|---|
| `agents/test-architect.md` | Plans test strategy for complex apps: maps routes/components/API/flows, designs folder + fixture strategy, prioritizes by confidence-per-effort | No — read-only planner |
| `agents/test-debugger.md` | Deep flaky-test diagnosis: runs the reproduction matrix, reads traces, returns categorized root cause + fix | Runs tests, returns diagnosis |
| `agents/migration-planner.md` | File-by-file Cypress/Selenium migration plan | No — planner |

## Confidence & unverified claims

- **High:** the golden rules, locator priority, web-first assertion semantics,
  fixture/`storageState` patterns, flaky taxonomy, and all anti-patterns. These
  are stable, documented Playwright behavior and internally consistent across
  both members.
- **High:** the bug fixes in R2 and R3 — the original config would not run the
  cloud projects at all, and the credential prefix was a no-op.
- **Medium:** R4 (TestRail status IDs) — the five default IDs are stable, but
  "skip → Blocked" is an interpretation and custom statuses differ per instance.
- **Medium:** R7 (CI workers) — the criterion (does the config boot its own
  server?) is sound, but the ideal worker count is workload- and runner-specific.
- **Medium:** the BrowserStack capability strings (`'playwright-firefox'`,
  `'playwright-webkit'`, the `wss://cdp.browserstack.com/playwright` endpoint)
  are as shipped by the member and match BrowserStack's documented Playwright
  support, but BrowserStack changes capability keys over time — if a connection
  fails, verify the current format against BrowserStack's docs before debugging
  anything else.
- **Low:** `browser_version: 'latest'` and `os_version: 'Ventura'` are
  instance-dependent and will age; confirm the exact OS/browser versions you
  intend to cover with `browserstack_get_browsers` rather than trusting the
  defaults.
- **Low:** template content (55 files) was copied verbatim and is trusted as
  delivered; it was not re-verified against a live app. `templates/auth/login.md`
  carries the hardcoded-`baseUrl` issue resolved in R6 — adapt it during
  generation, do not emit it as-is.
- **Low:** the `test-reports/` trend-analysis feature assumes reports persist
  between runs; nothing in the skill creates that directory automatically.
- **Unverified:** whether the MCP servers in `integrations/` build and run in
  the user's environment depends on `tsx` and network access to the two SaaS
  APIs. Both modes have a plain-HTTP fallback (see Integration setup).

## Cross-references

- **browser-automation** — scraping, form automation, data pipelines, and
  anti-detection. This skill asserts application behavior; it does not extract
  data or evade bot detection.
- **code-reviewer** — general code quality review; Mode 3 is the
  Playwright-specific counterpart.
