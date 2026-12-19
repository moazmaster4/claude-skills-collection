---
name: e2e-test-generation
description: >-
  Generate production-ready Playwright end-to-end tests from a user story, URL,
  component path, or feature description. Use when user says "write tests",
  "generate tests", "add tests for", "test this component", "e2e test",
  "create test for", "test this page", "test this feature", "playwright test",
  or "end-to-end test".
version: 2.0.0
metadata:
  domain: engineering
  source_skills:
    - generate
  member_count: 1
  merged_from: /root/.claude/skills/generate
  assets:
    - patterns.md
    - templates/ (55 parametrized templates across 11 categories)
---

# Generate Playwright E2E Tests

Generate production-ready Playwright tests from a user story, URL, component name,
or feature description. Ships with a 55-template library and a set of quick inline
snippets; both are self-contained in this skill directory.

## When to use

- The user asks to create, write, or generate tests for a feature, page, component, or flow.
- The user provides a user story, a route/URL, a component file path, or a feature name.
- The project has Playwright installed (or is about to get it) and needs new `.spec.ts` / `.spec.js` files.
- Do NOT use for: fixing a flaky existing test (see flaky-test / fix skills), migrating Cypress/Selenium
  (see migrate skills), or measuring coverage of an existing suite (see coverage skill).

## Input

`$ARGUMENTS` contains what to test. Examples:
- `"user can log in with email and password"` — a user story
- `"the checkout flow"` — a feature name
- `"src/components/UserProfile.tsx"` — a component path
- `"the search page with filters"` — a page with specifics

## Modes / frameworks

Two complementary ways to build the same test, both carried in this skill:

**Mode A — Template Mode** (source: `templates/`, 55 parametrized templates)
Use for any scenario that matches a template category. Each template file contains
full TypeScript AND JavaScript examples with `{{placeholder}}` markers, a
Prerequisites block, and happy-path + error + edge cases already laid out.
Highest output quality for the least invention.

**Mode B — Snippet Mode** (source: `patterns.md`, 6 inline patterns)
Use for quick, small, or hybrid flows that don't match a template, or to stitch
two behaviors together fast. Patterns: Authentication, CRUD, Form with Validation,
Search and Filter, Navigation and Layout, API Mocking.

**Choose Template Mode when** the scenario maps cleanly to one of the 11 categories below.
**Choose Snippet Mode when** the flow spans two+ categories trivially, or the target is
small enough that loading a full template is overhead. Template Mode is the default.

## Template index

| If testing... | Load from | Count |
|---|---|---|
| Login / auth / SSO / MFA / sessions | `templates/auth/` | 8 |
| CRUD operations | `templates/crud/` | 6 |
| Checkout / payment / orders | `templates/checkout/` | 6 |
| Search / filter / sort / pagination | `templates/search/` | 5 |
| Form submission / validation / uploads | `templates/forms/` | 6 |
| Dashboard / data loading / charts | `templates/dashboard/` | 5 |
| Settings / profile / preferences | `templates/settings/` | 4 |
| Onboarding / registration / verification | `templates/onboarding/` | 4 |
| Notifications / toasts / inbox | `templates/notifications/` | 3 |
| API endpoints (REST / GraphQL) | `templates/api/` | 5 |
| Accessibility (keyboard / screen reader / contrast) | `templates/accessibility/` | 3 |

Adapt the template to the specific app — replace every `{{placeholder}}` with actual
selectors, URLs, and data. Never leave a `{{placeholder}}` in the written test.

## Conflict resolutions (decision rules)

These rules settle contradictions found between the source member, its sibling
reference docs, and its pattern library.

**Rule 1 — Locator priority (8 levels, not 5).**
The source member listed only 5 locator priorities; the canonical sibling reference
(`reference/locators.md` in the same plugin family) defines 8. Use the fuller list —
the member's 5 are a strict subset, so nothing is lost:

| Priority | Locator | Use for |
|---|---|---|
| 1 | `getByRole('button', { name: 'Submit' })` | Buttons, links, headings, form elements |
| 2 | `getByLabel('Email address')` | Form fields with associated labels |
| 3 | `getByText('Welcome back')` | Non-interactive text content |
| 4 | `getByPlaceholder('Search...')` | Inputs with placeholder text |
| 5 | `getByAltText('Company logo')` | Images with alt text |
| 6 | `getByTitle('Close dialog')` | Elements with title attribute |
| 7 | `getByTestId('checkout-summary')` | When no semantic option exists |
| 8 | `page.locator('.legacy-widget')` | CSS/XPath — absolute last resort |

*Confidence: high.* Both sources agree on direction (semantic first, CSS last); they
differ only in completeness. The member's "use the first that works" still holds.

**Rule 2 — Mocking your own API vs mocking external services.**
The Snippet Mode "API Mocking" pattern intercepts `**/api/dashboard` — the app's own
API. The sibling `reference/golden-rules.md` rule 10 states: "Mock external services
only — never mock your own app." These conflict head-on.

- **Mock external services when:** always, for third-party APIs, payment gateways, email,
  and any service you don't own.
- **Mock your own API only when:** the backend is not running in the test environment,
  or you are deliberately exercising UI resilience states (loading skeleton, empty state,
  500 error) that are hard to trigger against a real server.
- **Do NOT mock your own API when:** a real backend is available and the goal is true
  end-to-end verification — you would be testing a fiction.

When you do mock your own API, add a comment on the `page.route()` call stating which
condition above applies, so the next reader knows why the mock is there.

*Confidence: medium.* The rule-10 purist reading and the pragmatic frontend-only reading
are both defensible; the conditional above is the resolution that keeps both techniques
available without silently endorsing false-confidence tests.

**Rule 3 — Retries and traces.**
The source member's Verify step is silent on retries. Follow the sibling golden rules:
`retries: 2` in CI, `0` locally (so flakiness surfaces during generation), and
`trace: 'on-first-retry'`. Generated tests should pass with `retries: 0` locally before
being considered done.

*Confidence: high.* Standard Playwright practice, consistent across the sibling docs.

**Rule 4 — One behavior per test, but multiple assertions are fine.**
Group related `expect()` calls inside a single test; split into separate tests when the
 Arrange/Act steps diverge. This matches both the member's structure guidance and
golden rule 9.

*Confidence: high.*

## Step-by-step procedure

### 1. Understand the target

Parse `$ARGUMENTS` to determine the input type:
- **User story** → extract the behavior to verify
- **Component path** → read the component source code
- **Page/URL** → identify the route and its elements
- **Feature name** → map to relevant app areas

### 2. Explore the codebase

Use the `Explore` subagent to gather context:
- Read `playwright.config.ts` for `testDir`, `baseURL`, `projects`
- Check existing tests in `testDir` for patterns, fixtures, and conventions
- If a component path is given, read it for props, states, and interactions
- Check for existing page objects in `pages/`
- Check for existing fixtures in `fixtures/`
- Check for auth setup (`auth.setup.ts` or `storageState` config)

### 3. Select the approach

Consult the **Template index** above. If a category matches, load the template file from
`templates/<category>/` in this skill directory. If nothing matches, or the flow is a
small hybrid, fall back to the relevant pattern in `patterns.md`.

### 4. Generate the test

Follow these rules.

**Structure:**
```typescript
import { test, expect } from '@playwright/test';
// Import custom fixtures if the project uses them

test.describe('Feature Name', () => {
  // Group related behaviors

  test('should <expected behavior>', async ({ page }) => {
    // Arrange: navigate, set up state
    // Act: perform user action
    // Assert: verify outcome
  });
});
```

**Assertions — always web-first:**
```typescript
// GOOD — auto-retries
await expect(page.getByRole('heading')).toBeVisible();
await expect(page.getByRole('alert')).toHaveText('Success');

// BAD — no retry
const text = await page.textContent('.msg');
expect(text).toBe('Success');
```

**Never use:**
- `page.waitForTimeout()` — use web-first assertions or `page.waitForURL()` instead
- `page.$(selector)` or `page.$$(selector)` — deprecated
- Bare CSS selectors unless absolutely necessary (locator priority 8, last resort)
- `page.evaluate()` for things locators can do

**Always include:**
- Descriptive test names that explain the behavior
- Error/edge case tests alongside the happy path
- Proper `await` on every Playwright call
- `baseURL`-relative navigation (`page.goto('/')`, never `page.goto('http://...')`)
- Error/edge case coverage, not just the happy path

### 5. Match project conventions

- Project uses TypeScript → generate `.spec.ts`
- Project uses JavaScript → generate `.spec.js` with `require()` imports
- Project has page objects → use them instead of inline locators
- Project has custom fixtures → import and use them
- Project has a test data directory → create test data files there

### 6. Generate supporting files (if needed)

- **Page object**: if the test touches 5+ unique locators on one page, create a page object
- **Fixture**: if the test needs shared setup (auth, data), create or extend a fixture
- **Test data**: if the test uses structured data, create a JSON file in `test-data/`

### 7. Verify

Run the generated test:

```bash
npx playwright test <generated-file> --reporter=list
```

If it fails:
1. Read the error
2. Fix the test (not the app)
3. Run again
4. If it is genuinely an app issue, report it to the user rather than papering over it

A generated test is done when it passes with `retries: 0` locally.

## Output format

- Generated test file(s) with path
- Any supporting files created (page objects, fixtures, data)
- Test run result
- Coverage note: what behaviors are now tested, and which cases were intentionally
  covered beyond the happy path

## Confidence & unverified claims

- **High confidence:** locator priority ordering, web-first assertion rule, the
  `waitForTimeout` / `page.$` / hardcoded-URL bans, template and snippet availability,
  and the template counts — all verified directly against files in this skill directory
  and the sibling plugin docs.
- **Medium confidence:** Rule 2 (when mocking your own API is acceptable). The two source
  documents state opposing absolutes; the conditional resolution is a judgment call, not
  something either source states. Flagged as the most likely rule to need revisiting.
- **Unverified / assumptions:** The skill assumes the target project has Playwright
  installed and a `playwright.config.ts` with `baseURL` set. Projects without a config,
  or with a different runner (Cypress, Selenium, WebdriverIO), are out of scope — use
  the migrate or init skills instead. Template placeholders like `{{authStorageStatePath}}`
  assume an auth setup exists; if it does not, generate the storageState setup as part of
  supporting files or drop the authenticated-session prerequisite.
