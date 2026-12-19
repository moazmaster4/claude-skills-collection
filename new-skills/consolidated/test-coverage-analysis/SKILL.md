---
name: test-coverage-analysis
description: >-
  Analyze test coverage gaps. Use when the user says "test coverage",
  "what's not tested", "coverage gaps", "missing tests", "coverage report",
  "what needs testing", "is this tested", or asks to map what a codebase's
  tests actually cover. Produces a coverage matrix of application surfaces
  (routes, components, API endpoints, user flows) against existing tests,
  ranks the gaps by business impact, and optionally generates the missing tests.
version: 1.1.0
source_members:
  - coverage  # /root/.claude/skills/coverage — sole member, all core method retained
domain: engineering
---

# Analyze Test Coverage Gaps

Map every testable surface in the application, determine what is tested versus
what is missing, and produce a prioritized plan to close the highest-value gaps.

This is **surface-gap analysis**, not a line-coverage tool. It answers "which
behaviors of the product have no tests pointed at them" — a question that
`coverage.py` / `istanbul` / `c8` reports alone cannot answer, because a file
can be 100% line-covered and still have zero tests for its error paths,
permissions, or edge inputs. Use both views together (see Mode 2).

---

## When to use

- The user asks what is untested, or asks for a coverage gap analysis.
- A feature shipped and nobody is sure whether it is covered.
- Before a refactor, migration, or ownership handoff: "what will silently break
  if I touch this?"
- A team wants a test plan but only has a vague sense of where the holes are.
- A line-coverage report says 90% but bugs keep escaping to production.

**When NOT to use:**
- The user wants to write one specific test now — just write it.
- The ask is performance/load/security testing — this skill covers functional
  regression coverage only.

---

## Modes / Frameworks

| Mode | Method | Origin | Use when |
|---|---|---|---|
| **Mode 1 — Surface-Gap Matrix** | Enumerate all testable surfaces, cross-reference existing spec files, render a gap matrix, rank by business impact | `coverage` (core method, preserved in full) | Default. Any "what's not tested" question on a web/backend app |
| **Mode 2 — Report Triage** | Read an existing line/branch coverage report (lcov/istanbul/cobertura/`coverage.py`) and reconcile it against the surface matrix | *added in this merge* (see Confidence section) | A CI coverage report already exists and the user wants the numbers interpreted, not regenerated |

**Decision rule:** Start in Mode 1. If the repo already contains a coverage
report (`coverage/`, `coverage-final.json`, `.coverage`, `cobertura-coverage.xml`,
`lcov.info`), run Mode 1 first anyway and then use Mode 2 to check the matrix
against measured numbers — the matrix finds *behavioral* holes; the report finds
*code* holes. Where they disagree, trust the matrix for risk prioritization and
the report for effort estimation.

---

## Step-by-Step Procedure

### 1. Map the application surface

Enumerate, do not sample. Catalog each surface type:

**Routes / pages**
- Scan route definitions (Next.js `app/` or `pages/`, React Router config, Vue
  Router, SvelteKit routes, Rails `routes.rb`, Django `urls.py`, Express routers).
- List every user-facing path, including dynamic segments and error pages.

**Components**
- Identify interactive components: forms, modals, dropdowns, tables, filters.
- Flag components with complex state logic (multi-step, optimistic updates,
  controlled inputs with validation) — these carry disproportionate risk.

**API endpoints**
- Scan API route files / backend controllers / GraphQL resolvers.
- Record method + path (or operation name), and note auth requirements.

**User flows**
- Identify the critical multi-step paths: auth, checkout, onboarding, core
  feature loops, upgrade/downgrade, export.
- These are the highest-leverage surfaces because a break silently corrupts
  revenue or retention, not just one screen.

**Tooling note:** the original skill invoked an `Explore` subagent for this
step. Use whatever exploration tool is available in the current environment
(subagent, grep, or direct reading); the deliverable is the enumerated list,
not the mechanism.

### 2. Map existing tests

Scan all `*.spec.ts` / `*.spec.js` / `*.test.*` / `*_test.*` files:

- Which pages/routes are covered — via `page.goto()` / route assertions.
- Which components are tested — via locator/render usage.
- Which API endpoints are mocked or actually hit.
- Count tests per area.

**Counting caveat:** test counts are an effort proxy, not a quality metric.
Five tests can all assert the happy path. What matters for the matrix is
*which behaviors* are exercised: happy path, error/invalid input, empty state,
loading state, permission denial, boundary values. Record the behavior classes
covered, and mark "Partial" when only the happy path exists.

### 3. Generate the coverage matrix

```
## Coverage Matrix

| Area | Route | Behavior classes tested | Status |
|---|---|---|---|
| Auth | /login | happy, invalid, rate-limit | ✅ Covered |
| Auth | /register | none | ❌ Missing |
| Auth | /forgot-password | none | ❌ Missing |
| Dashboard | /dashboard | happy | ⚠️ Partial (no error/loading states) |
| Settings | /settings | none | ❌ Missing |
| Checkout | /checkout | happy, payment-failure, empty-cart | ✅ Covered |
```

Also report a **coverage percentage estimate** as `covered surfaces / total
surfaces` — label it an estimate, not a measured metric.

### 4. Prioritize gaps

Rank uncovered areas by business impact:

1. **Critical** — auth, payment, core revenue/features. Test first.
2. **High** — user-facing CRUD, search, navigation, notifications.
3. **Medium** — settings, preferences, edge cases on non-core flows.
4. **Low** — static pages (about, terms), marketing routes.

Adjust the ranking for the specific business: in a healthcare app, audit-logging
and consent flows are Critical, not Medium.

### 5. Suggest a test plan

For each gap, recommend:
- The behavior classes to add (happy path, error, empty, loading, permission).
- Rough effort: quick / medium / complex.
- The test shape to follow (inline scaffold, see below) — the original skill
  pointed at a `templates/` directory that does not ship with this skill, so
  scaffold inline instead.

```
## Recommended Test Plan

### Priority 1: Critical
1. /register — happy, duplicate-email, invalid-email, weak-password — quick
2. /forgot-password — happy, unknown-email, expired-token — quick

### Priority 2: High
3. /settings — save, validation, unsaved-changes guard — medium
4. Dashboard error & loading states (2 tests) — quick
```

**Inline test scaffold** (adapt to the project's framework; Playwright shown):

```typescript
test.describe('Registration', () => {
  test('happy path', async ({ page }) => { /* ... */ });
  test('rejects duplicate email', async ({ page }) => { /* ... */ });
  test('rejects invalid email format', async ({ page }) => { /* ... */ });
  test('enforces password strength', async ({ page }) => { /* ... */ });
});
```

### 6. Auto-generate (optional)

Ask: *"Generate tests for the top N gaps? [Yes / No / pick specific]"*

If yes, generate per the plan above. If the `pw:generate` skill is available in
this environment, it may be invoked per gap; otherwise write the tests directly.

---

## Mode 2 — Report Triage

Given an existing line/branch coverage artifact, extract per-file/folder
numbers and reconcile:

| Signal in report | Meaning | Action |
|---|---|---|
| High %, but matrix shows Missing behavior | Tests touch the code but not the risk paths | Add behavior-class tests, ignore the % |
| Low % on a Critical-area file | Real hole | Top of the plan |
| 100% on utils, 40% on `checkout/` | Misplaced effort | Rebalance |
| Large uncovered diff regions | Dead or unreachable code | Verify before testing — maybe delete |

Report both numbers in the output: measured line/branch % from the artifact,
and the surface-gap % from the matrix, and state plainly that they measure
different things.

---

## Output Format

Deliver, in order:

1. **Coverage matrix** (table) — surface × behavior classes × status.
2. **Coverage percentage estimate** — clearly labeled an estimate.
3. **Prioritized gap list** — with impact tier and effort estimate per gap.
4. **Recommended test plan** — ordered, concrete, per behavior class.
5. **Auto-generate offer** — one question, with options.

---

## Conflict Resolutions

Single-member family, so no inter-member conflicts. One internal tension was
made explicit rather than silently resolved:

- **"Count tests per area" vs. "5 tests is enough for /register"** — test counts
  are a *proxy for effort*, never a *target*. Resolution: count them for
  estimation, but drive the matrix and the plan from *behavior classes covered*
  (happy / error / empty / loading / permission / boundary). Otherwise a green
  matrix hides a happy-path-only suite. Confidence: **high** — this is a direct
  correction of the original skill's count-centric examples.

---

## Confidence & Unverified Claims

- **High** — the Mode 1 procedure is carried over verbatim from the sole member
  and is internally coherent and executable with standard tooling.
- **Medium** — Mode 2 (Report Triage) is an addition made during this merge, not
  present in the source member. Its claims about coverage report formats
  (lcov/istanbul/cobertura) are standard and widely accurate, but the mode is
  unvalidated against a real project in this consolidation.
- **Low / by assumption** — the step-1 surface map depends on the target
  framework's route conventions. If the project uses an unusual or
  non-mainstream framework, the enumeration steps need adapting; the skill
  assumes a mainstream web or API stack.
- **Not verified** — the original skill referenced a `templates/` directory and
  an `Explore` subagent that do not ship with it. Both references were replaced
  with self-contained equivalents (inline scaffold; "whatever exploration tool
  is available") so this skill has no external file dependencies.
- **Not verified** — no external sources were consulted for this family; the
  content is self-evidently sound and needed no factual lookup.
