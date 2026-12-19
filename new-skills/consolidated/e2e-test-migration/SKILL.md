---
name: e2e-test-migration
description: >-
  Migrate an end-to-end test suite from Cypress or Selenium/WebDriver to
  Playwright, file by file, with verified per-file conversion. Use when the user
  mentions "cypress", "selenium", "webdriver", "migrate tests", "convert tests",
  "switch to playwright", "move from cypress", "replace selenium", "playwright
  migration", or wants to port an existing E2E suite to Playwright. Also use when
  a repo has a Cypress or Selenium suite and the user asks to modernize,
  consolidate, or speed up flaky E2E tests.
version: 2.0.0
metadata:
  source_skills:
    - migrate (Cypress + Selenium to Playwright migration, /root/.claude/skills/migrate)
  domain: engineering
  frameworks: [cypress, selenium, webdriver, playwright]
  license: inherited from source skill
---

# E2E Test Migration → Playwright

Interactive, file-by-file migration of an existing end-to-end test suite from
**Cypress** or **Selenium/WebDriver** to **Playwright** (`@playwright/test`),
with each converted file verified before moving on.

## When to use

- A repo already has a working Cypress or Selenium suite and the user wants it
  running on Playwright.
- The user says "convert", "migrate", "port", "move from", or "replace" in the
  same breath as Cypress/Selenium/Playwright.
- A suite is being consolidated or de-flaked and Playwright is the target.

Do **not** use this for writing brand-new Playwright tests from scratch (use the
Playwright test skills directly) or for unit/integration test migration.

## Input

`$ARGUMENTS` can be:

- `"from cypress"` — migrate a Cypress test suite
- `"from selenium"` — migrate Selenium/WebDriver tests (JS, TS, Java, Python, C#)
- A file or directory path — convert a specific test file or subtree
- Empty — auto-detect the source framework (see step 1)

## Modes / frameworks

Two conversion modes, each backed by a full reference table shipped alongside
this file. They are genuinely different methods (not variants), so both are kept:

| Mode | Source framework | Reference (read this before converting) |
|---|---|---|
| **Mode A — Cypress → Playwright** | Cypress (`cypress/` dir, `cypress.config.*`, `cy.*` commands) | `cypress-mapping.md` (in this skill's directory) |
| **Mode B — Selenium → Playwright** | Selenium / WebDriver (`selenium` or `webdriver` in deps, `driver.*`, `By.*`, `findElement`) | `selenium-mapping.md` (in this skill's directory) |

Both reference files are copied verbatim from the original `migrate` skill and
are the authoritative translation tables. The cheat-sheet below in step 4 is a
summary; load the matching reference file for the full table when doing the
actual conversion.

## Conflict resolutions (decision rules)

The source material contained a few internal tensions. Resolutions:

1. **Literal vs. preferred locator translation.** The mapping tables give *two*
   targets for the same source (e.g. `By.id('x')` → `page.locator('#x')`, with
   "Preferred: `page.getByTestId('x')`"). Rule: **convert literally first, then
   upgrade in step 5.** Literal conversion keeps the diff reviewable; upgrading
   in the same pass produces unverifiable churn and hides bugs. Exception: if the
   source selector is already a test-id (`data-cy`, `data-testid`), go straight
   to `getByTestId()`.

2. **Custom commands: fixtures vs. helper functions.** The SKILL said "fixtures
   or helper functions"; the Cypress reference said `test.extend(...)`. Rule:
   **use `test.extend()` when the command wraps a repeated page interaction or
   auth setup** (that is the fixture-shaped case). **Use a plain TS utility
   function when the command is pure logic** (string building, date formatting,
   API helpers). Both are correct for their case; do not force one.

3. **`should('not.exist')` mapping.** Reference offers `not.toBeVisible()` *or*
   `toHaveCount(0)`. Rule: **use `toHaveCount(0)`** — it is the precise semantic
   equivalent ("nothing matches"). `not.toBeVisible()` also passes when the
   element exists but is hidden, which is a different assertion and can mask a
   real bug. Use `expect(locator).toBeAttached()` / `toHaveCount(1)` for the
   positive `should('exist')`.

4. **Verification per file vs. per batch.** Step 7 says verify each file
   individually; the size table says batch/parallelize large suites. Rule:
   **conversion can be parallelized, verification is per file.** A batch may be
   handed out, but every converted file must pass its own `playwright test` run
   before the batch is called done.

5. **Deletion.** Step 8 says remove old deps/config; the source also says ask the
   user before deleting. Rule: **deletions are always confirmed with the user
   first and are the final step, after the whole suite is green.** Nothing is
   removed mid-migration.

## Procedure

### 1. Detect the source framework

Scan the repo (use the `Explore` subagent for large trees):

- `cypress/` directory, `cypress.config.{ts,js}` , or `cypress` in `package.json`
  → **Mode A (Cypress)**.
- `selenium` / `webdriver` in `package.json` or requirements/pom/build.gradle →
  **Mode B (Selenium)**.
- `.py`/`.java`/`.cs` test files with `selenium` imports → **Mode B** (translate
   the language-level structure too — see step 6).

Record the detected framework and language; everything downstream depends on it.

### 2. Assess migration scope

Count and categorize. Use a **framework-aware** assessment block (the original
listed Cypress-only fields even for Selenium suites — do not do that):

```
Migration Assessment:
- Source framework: <cypress|selenium> (<language>)
- Total test files: X
- Total test cases (approx): N
- Custom commands / page objects / shared utils: Y
- Fixtures or test-data files: Z
- Plugins / config customisation: P
- Cross-frame, popup, or alert usage: yes/no
- Estimated effort: <small|medium|large>
```

| Size | Test files | Conversion approach |
|---|---|---|
| Small | 1–10 | Convert sequentially, direct conversion |
| Medium | 11–30 | Batch in groups of ~5, use sub-agents |
| Large | 31+ | Use `/batch` or parallel sub-agents, review diffs per batch |

Effort estimate is driven by custom-command count and network/frame usage more
than by raw file count — call that out when Y, P, or cross-frame usage is high.

### 3. Set up Playwright (if not present)

If Playwright is not already configured, initialize it first:

```bash
npm init playwright@latest
# or, minimal:
npm i -D @playwright/test && npx playwright install
```

Then align the config with the old suite **before** converting any test — see the
"Config" table in the matching reference file (baseURL, timeouts, video,
screenshots-on-failure, retries). Getting `baseURL` and `expect.timeout` right
up front prevents a wave of false-negative failures later.

### 4. Convert files

For each file, apply the mapping for the detected mode. Key translations:

#### Mode A — Cypress → Playwright (see `cypress-mapping.md` for the full table)

```
cy.visit(url)            → await page.goto(url)
cy.get(sel)              → page.locator(sel) / page.getByRole(...)
cy.contains(text)        → page.getByText(text)
.find(sel)               → locator.locator(sel)
.click()                 → await locator.click()
.type(text)              → await locator.fill(text)
.should('be.visible')    → await expect(locator).toBeVisible()
.should('have.text', x)  → await expect(locator).toHaveText(x)
cy.intercept()           → await page.route(...).fulfill(...)
cy.wait('@alias')        → const p = page.waitForResponse(...); await p
cy.fixture('d.json')     → import data from './test-data/d.json'
Cypress.Commands.add()   → test.extend({...}) or TS util (see rule 2)
before / beforeEach      → test.beforeAll(...) / test.beforeEach(...)
```

#### Mode B — Selenium → Playwright (see `selenium-mapping.md` for the full table)

```
driver.get(url)                       → await page.goto(url)
driver.findElement(By.id('x'))        → page.locator('#x') / getByTestId('x')
element.click()                       → await locator.click()
element.sendKeys(text)                → await locator.fill(text)
element.getText()                     → await locator.textContent()
WebDriverWait + EC.visibilityOf(el)   → await expect(locator).toBeVisible()
WebDriverWait + EC.elementToBeClickable → await locator.click()   (auto-waits)
Thread.sleep(3000)                    → ❌ never — use an assertion
driver.switchTo().frame(el)           → page.frameLocator('#frame')
Actions(driver).dragAndDrop(a, b)     → await a.dragTo(b)
driver.executeScript(js)              → await page.evaluate(js)
describe / it                         → test.describe / test('...', async ({page}))
```

**Constructs the reference tables do not cover** (high frequency; translations
below are the standard Playwright equivalents):

| Source (Cypress) | Playwright |
|---|---|
| `cy.reload()` | `await page.reload()` |
| `cy.url()` | `page.url()` |
| `cy.title()` | `await page.title()` |
| `cy.viewport(w, h)` | `await page.setViewportSize({ width: w, height: h })` |
| `cy.scrollTo('bottom')` | `page.evaluate(() => window.scrollTo(0, document.body.scrollHeight))` or `locator.scrollIntoViewIfNeeded()` |
| `Cypress.env('X')` | `process.env.X` (or `playwright.config` `env`) |
| `cy.readFile()` / `cy.writeFile()` | `fs.readFile` / `fs.writeFile` in a Node helper |
| `cy.task('x')` | no equivalent — move to `page.evaluate` or a shared util |
| `cy.session(...)` (login reuse) | `storageState` in config/globalSetup, or a `test.extend` fixture |
| `cy.attachFile(...)` (cypress-file-upload) | `await locator.setInputFiles(path)` |
| `.should('have.css', 'color', 'red')` | `await expect(locator).toHaveCSS('color', 'red')` |
| `.should('exist')` | `await expect(locator).toHaveCount(1)` (or `toBeAttached()`) |
| `.invoke('text')` / `.then(...)` | `await locator.textContent()` / plain `await` chain |
| `.within($el => ...)` | chain from the parent: `parentLocator.locator(child)` |

| Source (Selenium) | Playwright |
|---|---|
| `driver.getWindowHandles()` | `page.context().pages()` |
| `driver.switchTo().newWindow('tab')` | `await page.context().newPage()` |
| `driver.switchTo().window(handle)` | `const popup = await page.waitForEvent('popup')` |
| `findElements(...).size()` | `await locator.count()` |
| `driver.manage().addCookie(c)` | `await page.context().addCookies([c])` |
| `driver.manage().getCookieNamed('x')` | `const cs = await page.context().cookies()` then filter |
| `driver.manage().window().maximize()` | launch option `args: ['--start-maximized']` |
| `executeAsyncScript` | `await page.evaluate(async () => { ... })` |
| `EC.numberOfElementsToBe(by, n)` | `await expect(locator).toHaveCount(n)` |
| `FluentWait` polling interval | not needed — `expect` auto-retries; set `expect.timeout` if longer |
| `@FindBy` (page objects) | plain class fields: `readonly save = this.page.getByRole('button', { name: 'Save' })` |
| TestNG `@DataProvider` | array + `test.describe` loop, or a fixture |

### 5. Upgrade locators

After the literal conversion compiles and passes, upgrade selectors to Playwright
best practices (do not combine this with the literal pass — see rule 1):

- `#id` → `getByTestId()` or `getByRole()`
- `.class` → `getByRole()` or `getByText()`
- `[data-testid]` / `[data-cy]` → `getByTestId()`
- XPath → role-based locators

### 6. Convert shared code (commands, page objects, helpers)

- Cypress custom commands → fixtures via `test.extend()`, or TS utility functions
  (decision rule 2).
- Cypress plugins (`cypress.config.ts` `setupNodeEvents`) → `playwright.config.ts`
  (`globalSetup`, `webServer`, projects) — not fixtures.
- Selenium page objects → keep the class structure, swap the element API.
- Cross-language (Java/Python/C# → TS): keep page-object structure and test
  intent; rewrite runner glue (`@Test`/pytest → `test(...)`) and any
  framework-specific assertions.

### 7. Verify each converted file

```bash
npx playwright test <converted-file> --reporter=list
```

Fix compile and runtime errors before the next file. A converted file is only
"done" when it passes on its own. For a batch, run the whole batch's files but
triage failures one file at a time.

### 8. Reconcile the whole suite

Run the full new suite and compare against the old suite's results:

```bash
npx playwright test --reporter=list
```

Expect parallelism to expose order dependencies that the old sequential runner
hid. If tests fail only in parallel: look for shared state, hardcoded ports,
shared files, or missing `storageState`/auth setup — fix the isolation rather
than serializing the suite (`--workers=1` is a diagnostic, not a fix).

### 9. Clean up (ask first, last)

Only after the full Playwright suite is green and the user confirms:

- Remove Cypress/Selenium deps from `package.json` (and lockfile / requirements /
  pom / build.gradle).
- Remove old config (`cypress.config.*`, Selenium driver setup, grid/standalone
  config).
- Update CI to run Playwright (`npx playwright test`) and cache
  `~/.cache/ms-playwright`.
- Update README / contributing docs with the new commands.

Confirm each deletion with the user. Nothing is deleted mid-migration.

## Output format

Report, at the end:

```
Migration summary
- Source: <framework> (<language>) → Playwright
- Files converted: X / X   Tests migrated: N
- Custom commands/page objects converted: Y
- Locator upgrades applied: U
- Could not be auto-converted (manual work needed):
    - <file>: <reason> (e.g. third-party plugin, iframe-based recorder, visual diff)
- Verification: <full suite green | K of N passing>
- CI updated: yes/no     Old deps/config removed: yes/no (user-confirmed)
```

Plus a short before/after comparison: old suite runtime / pass rate vs. new
suite runtime / pass rate, and any tests that now behave differently (e.g. tests
that passed only because of implicit waits).

## Confidence & unverified claims

Confidence in this skill overall: **high**. It is a single-member family; the
core mapping tables are copied verbatim from the validated `migrate` skill and
the translations match the documented Playwright API.

Marked down:

- **`page.clock` / fake timers are not covered.** The Cypress `cy.clock()` /
  `cy.tick()` pattern has a Playwright equivalent, but I could not verify the
  exact `page.clock` API surface (`install`, `setFixedTime`, `tickAsync`) against
  a primary source — treat any fake-timer translation as **low confidence** and
  verify against the Playwright API docs for the installed version before use.
- **The supplementary "constructs the reference tables do not cover" tables are
  my additions**, not from the source skill. Each is a standard, well-known
  Playwright API, but they are **medium confidence** — verify against the
  installed Playwright version, since a few (`setInputFiles`, `toHaveCSS`,
  `toBeAttached`, `storageState`) are version-sensitive in exact signature.
- `npm init playwright@latest` and the `--start-maximized` arg are standard;
  still confirm the scaffold matches the repo's package manager (pnpm/yarn).
- No claim is made about an automated "Cypress → Playwright" converter tool;
  none was used or verified here. Conversion is manual, mapping-table-driven.

## Reference files in this skill

- `cypress-mapping.md` — full Cypress → Playwright translation tables (commands,
  actions, assertions, network, fixtures, config). Copied from the `migrate` skill.
- `selenium-mapping.md` — full Selenium → Playwright translation tables (driver
  setup, navigation, location, actions, waits, advanced, test structure, key
  differences). Copied from the `migrate` skill.
