---
name: code-to-prd
description: "Reverse-engineer any codebase into a complete Product Requirements Document (PRD). Analyzes routes, components, state management, models, API integrations, and user interactions to produce business-readable documentation detailed enough for engineers or AI agents to fully reconstruct every page and endpoint. Supports frontend (React, Vue, Angular, Svelte, Next.js, Nuxt, SvelteKit, Remix, Astro), backend (NestJS, Express, Fastify, Django, DRF, FastAPI, Flask), and fullstack applications. Use when generating a PRD, reverse-engineering requirements from code, extracting product specs, documenting page logic and fields, building a functional inventory, writing requirements from an existing codebase, or documenting API endpoints."
license: MIT
metadata:
  version: 3.0.0
  author: Alireza Rezvani (merged & corrected)
  category: product
  updated: 2026-09-19
  source_members:
    - code-to-prd (v2.1.2)
  changes: |
    Single-member family, consolidated and corrected. Fixes: duplicate/invalid
    frontmatter keys removed; NestJS HTTP method detection rewritten (v2.1.2 read
    the 30 characters *before* the decorator, so every route was UNKNOWN and
    same-path methods collapsed under one dedup key); fullstack detection now
    actually works (Next.js App/Pages Router and Nuxt server routes are scanned
    and emitted as backend endpoints; v2.1.2 skipped API-route scanning whenever
    the primary framework was frontend, so a Next.js project was always
    misreported as a pure frontend stack); Express/Fastify/FastAPI/Flask route
    extraction added (claimed as supported in v2.1.2 but never implemented);
    Django path converters and trailing slashes normalized; mock/stub service
    detection added; scaffolder now emits per-endpoint stubs and an endpoint
    inventory; stale docstring and duplicate imports removed.
---

# Code → PRD — Reverse-Engineer Any Codebase into Product Requirements

Read a codebase that has no documentation and produce a PRD detailed enough that
a product manager can understand the system and an engineer (or an AI agent) can
reconstruct every page and endpoint from it alone.

**Pipeline:** global scan → page-by-page (and endpoint-by-endpoint) analysis →
structured document tree.

## When to Use

- "Generate a PRD from this codebase" / "document this app"
- "Reverse-engineer the requirements" / "what does this code actually do?"
- "Extract product specs from code" / "write requirements from an existing project"
- "Document every page's fields and interactions"
- "Build a functional inventory" / "inventory the API endpoints"
- Onboarding onto an undocumented codebase, handoff to a new team, or preparing
  a rewrite/migration where the current behaviour must be captured before it is
  touched

**Trigger phrases:** PRD, product requirements, reverse-engineer requirements,
code to documentation, functional inventory, page logic, field inventory,
document API endpoints, analyze routes, extract specs from code, undocumented
codebase, technical handoff.

**Do not use for:** writing a PRD for a *new* product that has no code yet (use a
forward-looking product skill), generating API reference docs from an OpenAPI
spec (the spec is already the source of truth), or code review / refactoring
advice.

## Dual Audience — the central tension

Every document you write serves two readers at once:

1. **Product managers / business stakeholders** need *what* the system does, in
   non-technical language.
2. **Engineers / AI agents** need enough detail to **fully reconstruct** every
   field, interaction, and relationship.

**Resolution rule:** prose is written for reader 1; tables are written for reader
2. Route paths, validation rules, enum values, and permission conditions are
technical details that *directly affect product behaviour*, so they belong in the
document — but they live in tables, never in the narrative. Never strip a
business-relevant technical detail, and never narrate an implementation detail
that does not affect behaviour.

Bad: "calls `useState` to manage loading state."
Good: "the search button shows a spinner to prevent duplicate submissions."

Bad: "useEffect fetches on mount."
Good: "the page automatically loads the first page of results on open."

## Supported Stacks

| Stack | Frameworks |
|-------|-----------|
| **Frontend** | React, Vue, Angular, Svelte, Next.js (App + Pages Router), Nuxt, SvelteKit, Remix, Astro, Solid |
| **Backend** | NestJS, Express, Fastify, Django, Django REST Framework, FastAPI, Flask |
| **Fullstack** | Next.js (pages + `app/api` or `pages/api`), Nuxt (`pages/` + `server/api`), Django (views + templates) |

For **backend-only** projects the "page" concept maps to **API resource groups**
or **admin views**: routes become endpoints, components become controllers/views,
interactions become request/response flows. The same three-phase workflow applies.

## Modes

Three ways to do the same job. Pick by codebase shape, not by preference.

### Mode A — Script-assisted (default for anything you did not write yourself)

Run the two stdlib-only scripts to build the inventory and the document skeleton,
then fill in the analysis by hand. Best for unknown, large, or unfamiliar
codebases: the scanner never forgets a route or an enum, and it produces the
output tree in the exact shape this skill expects.

```bash
# 1. Scan the project → analysis.json (frontend, backend, or fullstack)
python3 scripts/codebase_analyzer.py /path/to/project -o analysis.json

# 2. Review the findings as markdown before writing anything
python3 scripts/codebase_analyzer.py /path/to/project -f markdown

# 3. Scaffold the PRD tree with pre-populated appendix files
python3 scripts/prd_scaffolder.py analysis.json -o prd/ -n "My App"

# 4. Fill in the TODO sections page-by-page, endpoint-by-endpoint
```

`--help` on either script lists all flags; `prd_scaffolder.py` also has
`--validate-only` (check an analysis file before scaffolding) and `--dry-run`
(list the files that would be written).

A complete worked example of this mode lives in
[`examples/taskflow/`](./examples/taskflow): a small Next.js fullstack fixture,
the `analysis.json` the scanner produces from it, the scaffolded tree, and one
fully written page document (`prd-scaffold/pages/03-users.md`) that demonstrates
the target quality bar — including `[TBC]` markers, hidden-logic surfacing, and a
security finding flagged rather than smoothed over.

### Mode B — Manual, agent-led (fallback)

Read the router config, pages, services, and models directly; build the inventory
by hand. Use when:

- the scanner reports `framework: unknown`, or zero routes / zero endpoints;
- the project is a monorepo, a polyglot repo, or uses an unsupported framework;
- routes are generated dynamically (codegen, plugin systems, convention over
  configuration) so no static route exists to scan;
- you are documenting a single page or module, not the whole app.

**Never report "no pages found" as a finding without a Mode B pass.** The scanner
is regex-based; absence of a match is not evidence of absence.

### Mode C — Single-file lightweight

For tiny projects (≤5 pages/endpoints) write one `prd.md` with the same sections
(Overview → Page/Endpoint sections → Enum dictionary → API inventory) instead of
a directory tree. Decision rule: if the full tree would have fewer than ~8 files,
the tree costs more than it returns.

## Workflow

### Phase 1 — Global scan

1. **Identify the framework** from `package.json` (Node stacks) or project files
   (`manage.py` → Django; `requirements.txt` / `pyproject.toml` → Python stacks,
   confirmed by imports). Routing, component, and state patterns differ enough
   that guessing the framework invalidates the rest of the scan.
2. **Build the route / endpoint inventory.** Config-based routers (React Router,
   Vue Router, Angular `Routes`), file-system routers (Next `app/` and `pages/`,
   Nuxt `pages/`, SvelteKit `src/routes/`, Remix `app/routes/`), NestJS
   `@Controller` + method decorators, Django `urlpatterns` / DRF `router.register`,
   and imperative routers (`router.get('/path')`, `@app.route`, FastAPI
   `@app.get`). Record route path, source file, and (for endpoints) HTTP method.
3. **Map global context** — everything the individual documents will reference:
   - Global state: user info, permissions, feature flags, config
   - Shared components: layout, nav, auth guards, error boundaries
   - Enums and constants: status codes, type mappings, role definitions
   - API base config: base URL, interceptors, auth headers, error handling
   - Database models (backend): entities, relationships, constraints
   - Middleware (backend): auth, rate limiting, logging, CORS
   - DTOs / serializers: request validation shapes, response formats
   - Background work: Celery tasks, management commands, cron, webhooks

See [`references/framework-patterns.md`](./references/framework-patterns.md) for
the per-framework "where to look" table (routes, state, APIs, forms,
permissions, models, mock-detection signals).

### Phase 2 — Page-by-page and endpoint-by-endpoint deep analysis

Every page → one file. Every backend endpoint → one file. Answer, for each:

**A. Overview** — one sentence on what it does, where it sits in the system, and
what scenario brings a user (or a caller) here.

**B. Layout / structure** — major regions and their spatial arrangement. For
endpoints: the request/response shape at a glance.

**C. Field inventory (be exhaustive)** — for forms, every field with type,
required, default, validation, and business description; for tables, search
fields, columns (format, sortable, filterable), and row actions; for endpoints,
path params, query params, and body fields.

*Field-name extraction priority:* hardcoded display text → i18n translation
values → `placeholder` / `label` / `title` props → variable names (last resort,
and say so).

**D. Interaction logic** — as "user action → system response":

```
[Action]     User clicks "Create"
[Response]   Modal opens with form fields: ...
[Validation] Name required, phone format check
[API]        POST /api/user/create with form data
[Success]    Toast "Created successfully", close modal, refresh list
[Failure]    Show API error message
```

Cover: page load / initialization, search / filter / reset, CRUD, pagination,
sorting, row selection, bulk actions, form submission and validation, status
transitions (pending → approved → rejected), import / export, field
interdependencies, permission controls, polling / auto-refresh, and — for
endpoints — side effects, error paths, idempotency, and retry behaviour.

**E. API dependencies** — two cases, and they must never be conflated:
- *Integrated:* real HTTP calls exist. Record method, path, trigger, params.
- *Mock / stub:* fixture data, `Promise.resolve(...)`, `setTimeout` simulations,
  or a service module that exports a data-returning function with no HTTP call at
  all (the scanner collects these as `mock_services`). **Reverse-engineer the
  required API spec** from the page functionality and data shape, and label it
  clearly as not-yet-built. Never document a mock as a live endpoint.

**F. Relationships** — inbound links (which pages/params lead here), outbound
navigation, and data coupling (which pages share a cache, trigger each other's
refresh, or pass params). For endpoints: which clients call it and which events
it reacts to (signals, webhooks, queues).

### Phase 3 — Generate the documentation

Output structure (created by the scaffolder, or by hand in Mode B/C):

```
prd/
├── README.md                     # System overview, inventories, global notes
├── pages/
│   ├── 01-home.md                # One file per page
│   ├── 02-settings.md
│   ├── 03-users.md               # Fully worked example in examples/taskflow/
│   └── 04-users-detail.md
├── endpoints/
│   ├── 05-users-get.md           # One file per backend endpoint
│   └── 06-users-post.md
└── appendix/
    ├── enum-dictionary.md        # Every enum value and constant mapping
    ├── api-inventory.md          # Client API calls, split integrated / mock
    └── page-relationships.md     # Navigation map and data coupling
```

The scaffolder's stubs are the canonical section order. Templates for each file
type are embedded in the scripts and demonstrated in `examples/taskflow/`; do not
invent a different section order, or the quality checklist stops applying.

## Key Principles

1. **Business language first** — but keep behaviour-affecting technical specifics
   (API paths, validation rules, permission conditions) in the tables. See
   *Dual Audience* above.
2. **Don't miss hidden logic** — field interdependencies (type A shows field X,
   type B shows field Y), conditional button visibility, data formatting
   (currency decimals, date formats, status-label mappings), default sort order
   and page size, debounce/throttle, polling intervals, and cache invalidation.
3. **List enums exhaustively** — every value and its meaning, however scattered
   across constants files, `valueEnum` configs, or response mappers.
4. **Mark uncertainty, never guess** — if a field or logic's business meaning
   cannot be determined from the code, mark it `[TBC]` and explain what you
   observed and why you are unsure. Fabricated business meaning is worse than an
   admitted gap: it reads as verified fact to every downstream reader.
5. **Keep each document self-contained** — reading one page file alone must give
   complete understanding. Cross-reference with relative links; do not defer
   definitions to prose elsewhere.
6. **Report what the code does, not what it intends** — where observed behaviour
   contradicts an apparent intent (a delete gated on the *row's* role rather than
   the *viewer's*, an error message hardcoded instead of derived from the
   response), document the observed behaviour and flag the discrepancy as `[TBC]`
   for confirmation. Do not silently "fix" it in the document.

## Page and Endpoint Type Strategies

| Page type | Focus |
|-----------|-------|
| List / table | Search conditions, columns, row actions, pagination, bulk ops |
| Form / create-edit | Every field, validation, interdependencies, post-submit behaviour |
| Detail / view | Displayed info, tab/section organization, available actions |
| Modal / drawer | **Part of the triggering page — not a separate file**, but fully documented |
| Dashboard | Data cards, chart/metric meanings, filter dimensions, refresh frequency |

| Endpoint type | Focus |
|---------------|-------|
| CRUD resource | All fields (from DTO/serializer), validation, permissions, pagination, filtering, sorting |
| Auth endpoints | Login/register flow, token format, refresh logic, password reset, OAuth providers |
| File upload | Accepted types, size limits, storage destination, processing pipeline |
| Webhook / event | Trigger conditions, payload shape, retry policy, idempotency |
| Background job | Trigger, schedule, input/output, failure handling, monitoring |
| Admin views (Django) | Registered models, `list_display`, `search_fields`, filters, inlines, custom actions |

## Execution Pacing

- **Small projects (≤15 pages/endpoints):** one pass, deliver everything.
- **Large projects (>15):** work in batches of 3–5 per module. Deliver system
  overview + inventories first, then a batch for review before proceeding. Do not
  attempt a >30-page PRD in a single uninterrupted run — the later pages get
  shallow, and the reader has no chance to correct course.
- **Backend-heavy projects:** one document per resource *group* is usually more
  readable than one per endpoint when the group is a uniform CRUD set; the
  scaffolder emits one stub per endpoint, so merge stubs deliberately and say so.

## Decision Rules (conflict resolutions)

| If… | Then… |
|-----|-------|
| Scanner reports 0 routes or `framework: unknown` | Switch to Mode B; verify by hand before claiming the inventory is complete |
| A mock service and a real endpoint share a path | Document the real endpoint in `endpoints/`; list the mock in `api-inventory.md` under "Mock / Stub Services" and reverse-engineer the missing spec |
| A page's business meaning is not determinable | Mark `[TBC]` with the observation; never invent a rationale |
| A modal contains critical logic | Document fully *inside* the parent page file; never as its own page |
| Component name vs display name conflict | Use the display name ("User Management List", not `UserManagementTable`) |
| Two templates disagree (scaffolder stub vs. a sample document) | The scaffolder stub is the section skeleton; the sample in `examples/taskflow/prd-scaffold/pages/03-users.md` is the quality bar. Enrich, never reorder |
| Business readability vs reconstruction detail conflict | Prose stays business-language; the detail goes into a table (see *Dual Audience*) |
| Project is ≤5 pages | Mode C: one file, same sections |

## Common Pitfalls

| Pitfall | Fix |
|---------|-----|
| Component names used as page names | `UserManagementTable` → "User Management List" |
| Skipping modals and drawers | They hold critical business logic — document fully, inside the parent page |
| Missing i18n field names | Check translation files, not just the JSX |
| Ignoring dynamic route params | `/order/:id` means the page cannot load without an order id |
| Forgetting permission controls | Document which roles see which buttons and pages |
| Assuming all APIs are real | Check mock signals first; a mock is a *requirement*, not an endpoint |
| Skipping Django admin customization | `admin.py` often holds real business rules (filters, actions, inlines) |
| Missing NestJS guards/pipes | `@UseGuards`, `@UsePipes` carry auth and validation that change behaviour |
| Ignoring database constraints | `unique`, `max_length`, `choices` *are* the PRD's validation rules |
| Overlooking middleware | Auth middleware, rate limiters, and CORS define system-wide behaviour |
| Ignoring signals / hooks | Django `post_save`, lifecycle hooks, and event emitters hide side effects |
| Missing error states | Search for catch blocks, error boundaries, toast handlers; add failure paths |

## Quality Gate

Before delivery, run through
[`references/prd-quality-checklist.md`](./references/prd-quality-checklist.md)
(completeness, accuracy, readability, structure, backend-specific checks). Any
unchecked accuracy item must either be fixed or appear as `[TBC]` in the
document.

## Scanner Limits (know what the tool cannot see)

The analyzer is regex-based and stdlib-only — fast and dependency-free, but
approximate. Cross-check its output against the source; it is a starting point,
not a proof.

- **Interpolated URLs lose their parameter.** `` axios.get(`/api/users/${id}`) ``
  is detected, but the captured path is `/api/users` — the `:id` is dropped, and
  the call deduplicates against the list call on the same path. Collect
  parameterized service calls by hand and reconcile them against the backend
  endpoint inventory, which is authoritative.
- **Mock/real classification is per file.** A file containing both a real call
  and a fixture has every call in it classified by the file's dominant signal.
- **Unknown methods are labelled `UNKNOWN`** (Flask `@app.route` without a
  `methods=[...]` list, Next.js Pages Router handlers without a `req.method`
  switch, Nuxt routes without a method suffix). `UNKNOWN` means "not determined",
  not "GET".
- **Enums are matched by name and shape** (`enum X {}`, and constants whose name
  contains MAP/STATUS/TYPE/ENUM/OPTION/ROLE/STATE). Enum-like objects with other
  names, union types, and backend `choices` tuples are missed.
- **Form validation is not parsed.** The scanner lists fields for Django, NestJS
  and Pydantic models; it does not extract `class-validator` decorators,
  serializer validators, or client-side form rules. Read the form definitions.
- **Auth is not modelled.** Guards, permissions, and role checks require reading
  the code — this is exactly the hidden logic the PRD must surface.
- **Fullstack detection depends on directory conventions** (`app/api`,
  `pages/api`, `server/api`). Unusual layouts fall back to `frontend`.

## Confidence & Unverified Claims

Confidence in the methodology (three-phase workflow, dual-audience rule,
`[TBC]` discipline, output tree): **high** — internally coherent, directly
executable, and consistent with the sibling documentation skills.

Confidence in the shipped scripts: **medium**.
- The analyzer and scaffolder are stdlib-only and the output shapes are pinned to
  the worked example in `examples/taskflow/` (fixture → `analysis.json` →
  scaffolded tree), which was written by hand against the same code paths.
- They were **not executed during this consolidation**, per the lean-tool budget.
  Before relying on them on a real project, run them once on the bundled fixture
  and confirm the generated tree matches `examples/taskflow/prd-scaffold/`; that
  is a one-command smoke test, not a verification loop.
- Express / Fastify / FastAPI / Flask route extraction and Remix flat-route
  support are new and **unverified against real projects** — treat their output
  as a hint and cross-check. Same for the new per-endpoint scaffolder output.

Unverified external claim (kept, flagged): the v2.1.2 file attributes the
three-phase methodology to `github.com/lihanglogan/code-to-prd (PR #368)`. A
search during consolidation returned no result for that repository, so the
attribution could not be confirmed. It is retained as the original author's
claim, not as an established fact; do not present it as verified.

## Attribution

The core three-phase workflow (global scan → page-by-page analysis → structured
document generation) is attributed by the v2.1.2 author to
[code-to-prd](https://github.com/lihanglogan/code-to-prd) by
[@lihanglogan](https://github.com/lihanglogan) (see the confidence note above —
unverified). This consolidated version keeps the methodology and ships corrected
tooling: a working fullstack and multi-framework analyzer, per-endpoint
scaffolding, mock-service detection, and a runnable worked example.
