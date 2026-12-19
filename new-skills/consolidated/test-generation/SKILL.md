---
name: test-generation
description: Generates unit, integration, and E2E tests for React/Next.js apps and analyzes coverage gaps. Scaffolds Jest + React Testing Library test stubs from component source, parses Istanbul/LCOV coverage reports to surface untested paths, and generates Playwright E2E test files (with Page Objects and auth fixtures) from Next.js routes. Use when the user asks to "generate tests", "write unit tests", "scaffold E2E tests", "set up Playwright", "configure Jest", "analyze test coverage", "improve coverage", "find untested code", "fix flaky tests", or "review test quality".
version: 3.0.0
metadata:
  source_family: test-generation
  members_consolidated:
    - senior-qa
  domain: engineering
  stack: React 18+, Next.js 14+, Jest 29+, React Testing Library, Playwright, MSW, Istanbul/NYC/LCOV, jest-axe
  fixed_in_this_version:
    - "test_suite_generator.py: named function components (`function Foo()` / `export function Foo()`) were never detected — the regex required `=>`, so the most common React syntax produced zero output."
    - "test_suite_generator.py: components returning JSX via a parenthesized arrow (`const Card = (...) => (<div/>)`) were skipped entirely because the file filter required the literal word `return`."
---

# Test Generation

Test automation, coverage analysis, and quality assurance for React and Next.js applications.
Consolidates the `senior-qa` skill's tooling, workflows, and reference documentation into one
self-contained skill.

All three helper scripts live in `scripts/` and are referenced from this skill's own directory —
no reliance on the original `senior-qa` files.

---

## When to use

Use this skill when the user needs **tests written or test quality assessed** for a JavaScript/
TypeScript frontend, especially React or Next.js:

- "Generate tests for these components" / "write unit tests for `src/components`"
- "Set up Playwright" / "scaffold E2E tests" / "add end-to-end coverage"
- "Analyze test coverage" / "find untested code" / "why is coverage below threshold?"
- "Configure Jest" / "set coverage thresholds" / "wire tests into CI"
- "Fix flaky tests" / "review our test strategy" / "improve test quality"

**When NOT to use:**

- Non-JS ecosystems (Python/Go/Rust testing) — the scripts parse React/TSX and Istanbul/LCOV only.
- Pure manual QA / exploratory test plans with no automation component.
- Backend API contract testing (e.g. Pact) — out of scope; use an API-testing skill instead.
- Visual regression / snapshot review tooling setup (referenced in `references/testing_strategies.md` but no script is provided).

---

## Modes / frameworks

Three independent modes, each backed by a script. Pick by goal; they compose into one pipeline.

### Mode 1 — Unit/Integration Stub Generation
*Source: `senior-qa` — Test Suite Generator workflow.*

Scans React/TypeScript source and emits Jest + React Testing Library stubs with `describe` blocks,
render tests, interaction tests, and (optionally) `jest-axe` accessibility assertions. Detects
function declarations, arrow components, class components, `React.memo`, and `forwardRef`.

```bash
python scripts/test_suite_generator.py src/components/ --output __tests__/
python scripts/test_suite_generator.py src/ --include-a11y          # + jest-axe a11y tests
python scripts/test_suite_generator.py src/components/ --scan-only  # report only, write nothing
python scripts/test_suite_generator.py src/ --template custom.tsx   # custom stub template
python scripts/test_suite_generator.py src/components/ -v            # verbose
python scripts/test_suite_generator.py src/ --json                  # machine-readable summary
```

### Mode 2 — Coverage Gap Analysis
*Source: `senior-qa` — Coverage Analysis workflow.*

Parses Jest/Istanbul JSON or LCOV reports; reports line/branch/function/statement coverage,
lists files below threshold, and recommends where to add tests. `--critical-paths` biases the
report toward auth/payment/API-route business paths.

```bash
python scripts/coverage_analyzer.py coverage/coverage-final.json
python scripts/coverage_analyzer.py coverage/ --threshold 80 --strict   # exit 1 if below
python scripts/coverage_analyzer.py coverage/ --critical-paths
python scripts/coverage_analyzer.py coverage/ --format html --output report.html
python scripts/coverage_analyzer.py coverage/ --format json --output cov.json
```

### Mode 3 — E2E Scaffolding
*Source: `senior-qa` — E2E Test Setup workflow.*

Scans a Next.js **App Router** (`src/app/`) or **Pages Router** (`pages/`) directory and generates
Playwright spec files per route, plus `playwright.config.ts` and an authenticated-page fixture.
Dynamic route segments and layouts are detected.

```bash
python scripts/e2e_test_scaffolder.py src/app/ --output e2e/
python scripts/e2e_test_scaffolder.py src/app/ --include-pom          # Page Object Model classes
python scripts/e2e_test_scaffolder.py src/app/ --routes "/login,/dashboard,/checkout"
python scripts/e2e_test_scaffolder.py pages/ -v
```

### Reference library (no scripts — read these for strategy, not commands)

| File | Contains | Use when |
|------|----------|----------|
| `references/testing_strategies.md` | Test pyramid, testing types, coverage targets, CI/CD integration, testing decision framework | Designing a test strategy / arguing about ratios |
| `references/test_automation_patterns.md` | Page Object Model, Component Object Model, test data factories + builder pattern, fixtures, mocking, `renderWithProviders`, async patterns, snapshot guidelines | Writing actual test code |
| `references/qa_best_practices.md` | Testable code, naming conventions, Arrange-Act-Assert, test isolation, flaky-test triage + quarantine, debugging, quality metrics/KPIs, review checklists | Improving test quality / fixing flakiness |

---

## Conflict resolutions (decision rules)

The `senior-qa` skill's own files contradicted each other and, in places, its own scripts. Every
resolution below was verified by running `--help` on the shipped scripts or by reading the code.
**Use these rules; ignore the conflicting advice in the reference docs.**

**CR-1 — Page Object flag is `--include-pom`, not `--page-objects`.**
`senior-qa/README.md` documents `--page-objects`; that flag does not exist and errors out.
Verified against `e2e_test_scaffolder.py --help`. → Always use `--include-pom`. *(High confidence.)*

**CR-2 — There is no `--base-url` flag on the E2E scaffolder.**
`README.md` documents one; the script does not accept it. → Set the base URL in the generated
`playwright.config.ts` (`baseURL: 'http://localhost:3000'`) and reference it with
`await page.goto('/login')`. *(High confidence.)*

**CR-3 — There is no `--compare` flag on the coverage analyzer.**
The old "Coverage Analysis Workflow, Step 5" ran `coverage_analyzer.py coverage/ --compare previous-coverage.json`,
which fails. → To compare two runs, `--format json` each report into a file and diff the JSON
yourself (or keep the previous report and eyeball the percentages). *(High confidence.)*

**CR-4 — There is no `--uncovered-only` flag on the test suite generator.**
The old workflow used `test_suite_generator.py src/ --uncovered-only`; that flag does not exist.
→ Run `--scan-only` first to list untested components, then generate normally and keep only the
files you need. *(High confidence.)*

**CR-5 — Use `testing_strategies.md`'s coverage-target table, not `README.md`'s.**
The two tables disagree (README claims 90/85/95 for "Enterprise"; the reference doc says 85/80/85/85).
The reference doc is the more granular, 4-tier treatment and is internally consistent with its own
"coverage by code type" stratification. → Use these thresholds:

| Project type | Statements | Branches | Functions | Lines |
|--------------|------------|----------|-----------|-------|
| Startup/MVP | 60% | 50% | 60% | 60% |
| Growing Product | 75% | 70% | 75% | 75% |
| Enterprise | 85% | 80% | 85% | 85% |
| Safety Critical | 95% | 90% | 95% | 95% |

Treat these as **advisory defaults to negotiate with the team**, not as factual best practice.
*(Medium confidence — they are heuristics, not measurements; the underlying conflict is real and
resolved in favour of the more detailed source.)*

**CR-6 — Two pyramid distributions coexist; pick by project shape.**
`README.md` says 70/20/10; `testing_strategies.md` gives a classic band (60-70 unit / 20-30
integration / 5-10 E2E) **and** a React/Next.js-adapted band (50-60 / 25-35 / 10-15). Both are
defensible, so keep both with a rule:

- **Use the classic distribution** for backend-heavy or logic-heavy code (utilities, reducers,
  state machines, services) — units dominate and E2E is thin.
- **Use the React/Next.js-adapted distribution** for component-heavy frontends — integration tests
  over component trees + API mocking carry more weight, E2E is limited to critical journeys.

*(Medium confidence — both are conventions, not laws; the "adapted" variant is the better fit for
the stack this skill targets.)*

**CR-7 — Write MSW handlers in the MSW v2 style (`http` + `HttpResponse`).**
Both the old SKILL.md and `references/test_automation_patterns.md` use the v1 style
(`import { rest } from 'msw'`, `res(ctx.json(...))`, `req.params`, `req.body`). MSW v2 (the default
install since 2024) removed `res`/`ctx` from resolvers and moved to the standard `Request` API:

```typescript
// MSW v2 (current) — use this
import { http, HttpResponse } from 'msw';
import { setupServer } from 'msw/node';

export const handlers = [
  http.get('/api/users/:id', ({ params }) => {
    return HttpResponse.json({ id: params.id, name: 'John' });
  }),
  http.post('/api/orders', async ({ request }) => {
    const body = await request.json();           // body reads are async in v2
    return HttpResponse.json({ id: 'order-1', ...body }, { status: 201 });
  }),
  http.get('/api/error', () => {
    return new HttpResponse(null, { status: 500 });
  }),
];

export const server = setupServer(...handlers);

beforeAll(() => server.listen());
afterEach(() => server.resetHandlers());
afterAll(() => server.close());
```

→ Use **v2 style for new work** (fresh `npm i msw` installs v2). Only keep v1 style if the repo is
pinned to `msw@^1`. Official migration reference: https://mswjs.io/docs/migrations/1.x-to-2.x
*(Medium confidence — the v2 API shape is well established, but this was verified against a summary
of the official docs rather than a live fetch of the migration page; confirm against the installed
`msw` version in the target repo before writing handlers.)*

**CR-8 — Use `actions/upload-artifact@v4`, not `@v3`.**
The old SKILL.md's CI snippet pinned `@v3`, which is end-of-life and no longer runnable on GitHub
Hosted Runners; `README.md` already used `@v4`. → Use v4 (and `codecov/codecov-action@v4`).
*(High confidence.)*

**CR-9 — The old SKILL.md contained corrupted code samples.**
Two snippets were truncated mid-expression (an `expect(...)` with no closing call, and a
`getByRole` with a mangled `name` value). → All examples in this skill are complete and
copy-pasteable.

---

## Step-by-step procedure

A full pass over a React/Next.js project, from zero tests to a CI-gated suite.

**1. Recon — what exists and what's missing**

```bash
# List components that have no co-located test
python scripts/test_suite_generator.py src/ --scan-only

# If a coverage report already exists, see where the gaps are
python scripts/coverage_analyzer.py coverage/coverage-final.json --threshold 80 --critical-paths
```

Read the gap report first: it tells you *where* the risk is. Do not blindly generate stubs for
everything — prioritize by the "coverage by code type" priorities in
`references/testing_strategies.md` (auth/payment/form-validation/business logic first; static
pages and type files last).

**2. Generate unit/integration stubs**

```bash
python scripts/test_suite_generator.py src/components/ --output __tests__/ --include-a11y
```

**3. Fill the stubs in** — this is the part that matters. The generator produces structure
(`describe`/`it`, render + interaction scaffolding, `// TODO` markers for mock props); a human must
supply real assertions about behaviour. Conventions to follow (from
`references/qa_best_practices.md`):

- Name tests in the Describe-It pattern: `describe('Button')` → `it('calls onClick when clicked')`.
- Structure each test Arrange → Act → Assert.
- Prefer accessible queries: `getByRole`, `getByLabelText`, `getByPlaceholderText`. Fall back to
  `getByTestId` only when no accessible name exists.
- Keep tests isolated: reset MSW handlers in `afterEach`, never share state between tests.

```typescript
// __tests__/Button.test.tsx (filled in from the generated stub)
import { render, screen, fireEvent } from '@testing-library/react';
import { Button } from '../src/components/Button';

describe('Button', () => {
  it('renders with label', () => {
    render(<Button label="Click me" />);
    expect(screen.getByRole('button', { name: /click me/i })).toBeInTheDocument();
  });

  it('calls onClick when clicked', () => {
    const handleClick = jest.fn();
    render(<Button label="Click" onClick={handleClick} />);
    fireEvent.click(screen.getByRole('button'));
    expect(handleClick).toHaveBeenCalledTimes(1);
  });
});
```

Async waiting patterns (use these instead of arbitrary sleeps):

```typescript
await screen.findByText(/loaded/i);                                   // wait for appearance
await waitForElementToBeRemoved(() => screen.queryByText(/loading/i)); // wait for removal
await waitFor(() => { expect(mockFn).toHaveBeenCalled(); });           // wait for condition
```

**4. Run the suite and measure**

```bash
npm test -- --coverage --coverageReporters=json,lcov
python scripts/coverage_analyzer.py coverage/coverage-final.json --threshold 80
```

**5. Close gaps, then re-measure.** If a critical path is still uncovered, add an integration test
mocking the API with MSW (v2 style, CR-7) rather than a shallow unit test.

**6. Scaffold E2E for critical journeys only** (10-15% of tests — see CR-6):

```bash
npm init playwright@latest                                        # if not installed
python scripts/e2e_test_scaffolder.py src/app/ --output e2e/ --include-pom
npx playwright test
npx playwright show-report
```

Generated auth fixture (edit the selectors to match the real login form):

```typescript
// e2e/fixtures/auth.ts
import { test as base } from '@playwright/test';

export const test = base.extend({
  authenticatedPage: async ({ page }, use) => {
    await page.goto('/login');
    await page.fill('[name="email"]', 'test@example.com');
    await page.fill('[name="password"]', 'password');
    await page.click('button[type="submit"]');
    await page.waitForURL('/dashboard');
    await use(page);
  },
});
```

Playwright locators — prefer role-based:

```typescript
page.getByRole('button', { name: 'submit' });
page.getByLabel('Email');
page.getByText('Welcome');
page.getByRole('listitem').filter({ hasText: 'Product' });
```

**7. Wire into CI** and gate on thresholds:

```javascript
// jest.config.js — fail the build below these numbers
module.exports = {
  coverageThreshold: {
    global: { branches: 80, functions: 80, lines: 80, statements: 80 },
  },
};
```

```yaml
# .github/workflows/test.yml
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm ci
      - name: Run unit tests with coverage
        run: npm test -- --coverage
      - name: Run E2E tests
        run: npx playwright test
      - name: Upload coverage
        uses: codecov/codecov-action@v4
      - name: Upload Playwright report
        uses: actions/upload-artifact@v4
        with:
          name: playwright-report
          path: playwright-report/
```

**8. If tests are flaky** — do not delete or retry-loop them. Follow the quarantine procedure in
`references/qa_best_practices.md`: mark the test `test.fixme`/quarantine it, capture a Playwright
trace (`--trace on`) or Jest verbose output, classify the cause (timing, test-ordering, shared
state, date/random/timezone), fix the root cause, then un-quarantine.

---

## Output format

What this skill produces, and what "done" looks like:

| Mode | Artifact | Definition of done |
|------|----------|--------------------|
| Unit generation | `__tests__/<Component>.test.tsx` — describe/it blocks with render + interaction + optional a11y tests | Every generated stub has its `// TODO` assertions filled in with real behavioural expectations, and `npm test` passes |
| Coverage analysis | Text/HTML/JSON report: per-file line/branch/function/statement percentages, files below threshold, prioritized recommendations | A written-down list of the next N tests to write, ordered by criticality; re-run shows the gap closed |
| E2E scaffolding | `e2e/<route>.spec.ts` per route, `e2e/pages/<Page>.ts` (with `--include-pom`), `playwright.config.ts`, `e2e/fixtures/auth.ts` | `npx playwright test` runs green; auth fixture selectors match the real login form |

Every report ends with the coverage numbers and a one-line verdict:
`Statements X% / Branches Y% / Functions Z% / Lines W% — threshold N: PASS|FAIL`.

---

## Known issues fixed in this merged copy

These were verified broken in the original `senior-qa` script and fixed here (the original files
under `/root/.claude/skills` are untouched):

1. **`test_suite_generator.py` — named function components were invisible.** The
   `FUNCTIONAL_COMPONENT` regex required `=>` after the parameter list, so it only matched arrow
   assignments and never `function Foo(props) {}` or `export function Foo(props) {}` — the most
   common React syntax. Reproduced: `--scan-only` reported **0 components** on a directory
   containing exactly that. Fixed; the regex now matches function declarations, and arrow
   components remain handled by `ARROW_COMPONENT`.
2. **`test_suite_generator.py` — parenthesized arrow returns were skipped.** The file filter
   required the literal word `return`, so `const Card = (...) => (<div/>)` (no `return` keyword,
   no hooks) was discarded before scanning. Fixed: the filter now accepts JSX returned directly by
   an arrow as a render form, while still skipping non-component files (verified: a plain
   `math.ts` utility is still skipped).

Post-fix, all five common shapes are detected and generate stubs: function declaration, arrow
const, class component, `React.memo` wrapper, and non-exported component with a default export.

Not fixed (documented, low impact): generated stubs render components without supplying required
props and leave `// TODO` markers — by design, they are scaffolds for a human to complete.

---

## Confidence & unverified claims

**High confidence** (verified by running the scripts, reading the code, or `--help`):
- All command lines in this document exist and accept the flags shown (CR-1 through CR-4).
- `coverage_analyzer.py` correctly parses real Istanbul JSON, computes per-file percentages,
  honors `--strict` (exit 1 below threshold), and emits HTML/JSON — all executed against fixtures.
- `e2e_test_scaffolder.py` generates per-route specs, Page Objects, `playwright.config.ts`, and
  an auth fixture — executed against an App Router fixture with `page.tsx` files.
- The two `test_suite_generator.py` bugs and their fixes — reproduced before and after.
- `actions/upload-artifact@v3` is end-of-life; v4 is current (CR-8).

**Medium confidence**:
- Coverage-target and pyramid-ratio tables (CR-5, CR-6) are conventions, not measurements. They
  are internally consistent within this skill and traceable to `references/testing_strategies.md`,
  but they are negotiation starting points, not proven optima.
- MSW v2 handler style (CR-7): the API shape (`http`/`HttpResponse`, async body reads, `params`
  in the resolver argument) is correct for MSW v2, but the web search for primary confirmation
  returned no live links — only a summary of the official migration doc. Confirm against the
  installed `msw` version before writing handlers; the v1 snippets still in
  `references/test_automation_patterns.md` are **deliberately not corrected there** (the reference
  files are kept verbatim as source material) — use the CR-7 example above instead.

**Low confidence / not verified**:
- Whether the generated stubs' import paths (`'../components/Button'`) match the target project's
  layout — always adjust imports and mock props to the real project structure.
- Coverage thresholds per project type were not benchmarked against any real codebase.

---

## Common commands

```bash
# Jest
npm test                            # run all
npm test -- --watch                 # watch mode
npm test -- --coverage              # with coverage
npm test -- Button.test.tsx         # single file

# Playwright
npx playwright test                 # run all E2E
npx playwright test --ui            # visual runner
npx playwright test --debug         # headed + inspector
npx playwright codegen              # record a test

# Coverage
npm test -- --coverage --coverageReporters=lcov,json
python scripts/coverage_analyzer.py coverage/coverage-final.json
```
