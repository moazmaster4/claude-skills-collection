---
name: project-scaffolding
description: "Use when the user says 'build me an app', 'create a project from this spec', 'scaffold a new repo', 'generate a starter', 'turn this idea into code', 'bootstrap a project', 'scaffold this project', 'I have requirements and need a codebase', or provides a natural-language project specification and expects a complete, runnable repository. Converts specs/PRDs/feature lists into real, working code — stack-agnostic: Next.js, FastAPI, Express, Go, Rust, Django, Rails, Flutter, and more."
version: 2.0.0
metadata:
  family: project-scaffolding
  domain: engineering
  source-members:
    - spec-to-repo
  aliases:
    - spec-to-repo
    - scaffold-from-spec
    - bootstrap-project
---

# Project Scaffolding (Spec → Repo)

Turn a natural-language project specification into a complete, runnable starter repository.
This is a **spec interpreter**, not a template filler: it generates real, working code for any
stack. Every emitted function has an implementation, every import resolves to a declared
dependency, and every generated repo passes the bundled validator.

## When to Use

- The user provides a text description of an app and wants actual code, not a file tree.
- The user has a PRD, requirements doc, or feature list and needs a codebase.
- The user says "build me an app that…", "scaffold this", "bootstrap a project".
- The user wants a working starter repo they can clone, install, and run.

## When NOT to Use

- The user wants a SaaS app with Stripe + auth specifically — use `saas-scaffolder`.
- The user wants to *add features to* an existing repo — that is regular implementation work,
  not scaffolding. Only invoke this skill for greenfield generation.
- The user only wants a design, a plan, or a file-tree sketch with no code.

## Modes

The member skill contained two genuinely different generation strategies plus four input
shapes. All are preserved as named modes.

### Mode A — One-Shot Scaffold (default)

Generate the entire repo in a single pass following Phases 1–4 below. Use when the spec is
well-specified and the feature set is modest (one or two feature areas, or a fully enumerated
technical spec).

### Mode B — Progressive Enhancement (staged)

Generate in stages, checkpointing with the user after each:

1. **MVP** — core feature only, working end-to-end.
2. **Auth** — add authentication if requested.
3. **Polish** — error handling, validation, loading states.
4. **Deploy** — Docker and deploy-target config (CI is *not* staged — see conflict rule CR-3).

After the MVP, ask: *"Core is working. Want me to add auth/polish/deploy next, or iterate on
what's here?"*

**Switch to Mode B when:** the spec implies auth + database + 3 or more distinct feature areas;
the user says "MVP", "start small", or "iterate"; or the spec is vague enough that building
everything risks a large rewrite.

### Mode C — Spec-Shape Parsing

Match the input to a shape; each shape drives a different extraction emphasis.

| Shape | Signal | Extraction emphasis |
|---|---|---|
| **Stream of consciousness** | One run-on paragraph, "and maybe also…" | Features from verbs; implied auth/db from noun-features ("users", "favorites") |
| **Feature list** | Numbered items or bullet list | Each item becomes one route/component; watch for complex sub-features (uploads, drag-drop) |
| **Technical spec** | Named frameworks, enumerated endpoints | Honor explicitly; minimal inference — build exactly what is asked |
| **Existing PRD** | Multi-page doc, personas, acceptance criteria | Overview for scope; acceptance criteria become test-case seeds. Ignore personas, market analysis, timelines — they don't affect code generation |

## Phase 1 — Parse & Interpret

Read the full spec once. On the second pass, extract these fields silently.

| Field | Source | Required |
|-------|--------|----------|
| App name | Explicit, or infer from description | yes |
| Description | First sentence of spec | yes |
| Features | Bullet points or sentences describing behavior | yes |
| Tech stack | Explicit ("use FastAPI") or infer from context | yes |
| Auth | "login", "users", "accounts", "roles" | if mentioned |
| Database | "store", "save", "persist", "records", "schema" | if mentioned |
| API surface | "endpoint", "API", "REST", "GraphQL" | if mentioned |
| Deploy target | "Vercel", "Docker", "AWS", "Railway" | if mentioned |

### Stack inference (when the user doesn't specify)

| Signal | Default stack | Reasoning |
|--------|--------------|-----------|
| "web app", "dashboard", "SaaS" | Next.js + TypeScript | Most versatile; SSR + API routes |
| "API", "backend", "microservice" | FastAPI (Python) | Fast to scaffold, typed, good DX. Express (Node) if the ecosystem is already TypeScript/Node |
| "mobile app" | Flutter | Single cross-platform codebase. React Native only if the user's stack is already React-heavy |
| "CLI tool" | Python | Fastest to ship, stdlib-rich |
| "data pipeline" | Python | Ecosystem dominance |
| "high performance", "systems" | Go, or Rust for safety-critical | Compiled, concurrent |
| "simple" / "lightweight" | Express or Flask | Minimal overhead |

### Database inference

| Signal | Default |
|---|---|
| User accounts, persistent data | PostgreSQL |
| Small project, local-only, CLI | SQLite |
| Document-oriented, flexible schema | MongoDB — **only** if the user explicitly signals it |
| No data persistence mentioned | No database — do not add one |

### Auth inference

| Signal | Default |
|---|---|
| "Users", "accounts", "login" | Yes — session-based for web apps, JWT for APIs |
| "Admin panel", "roles" | Yes — role-based access |
| API with "API keys" | Yes — API-key middleware |
| No user-facing features | No auth — do not add it |

### Ask vs. infer vs. never ask

**Ask (at most 3 questions):** stack preference when the spec is genuinely ambiguous; database
choice when SQL and NoSQL are equally valid; deploy target when it materially changes the code
(serverless vs. container).

**Infer silently:** auth method, testing framework (stack's most popular), linter/formatter
(stack default), CSS approach (Tailwind for React/Next), package versions (latest stable).

**Never ask:** folder structure (use stack convention), TypeScript (always for JS projects),
error handling (always), tests (always).

Then present the interpretation back to the user before generating:

```
## Spec Interpretation

**App:** [name]
**Stack:** [framework + language]
**Features:**
1. [feature]
2. [feature]

**Database:** [yes/no — engine]
**Auth:** [yes/no — method]
**Deploy:** [target]

Does this match your intent? Any corrections before I generate?
```

Flag ambiguities. If the user says "just build it", proceed with best-guess defaults and state
which inferences you made.

## Phase 2 — Architecture

Design before writing any file.

1. **Select template** — match to a stack entry in `references/stack-templates.md`.
2. **Define file tree** — list every file that will be created.
3. **Map features to files** — each feature gets at minimum one file/component.
4. **Design database schema** — if applicable, tables/collections with fields and types. For
   non-trivial schemas, consult `database-designer`.
5. **Identify dependencies** — every package with version constraints.
6. **Plan API routes** — if applicable, every endpoint with method, path, request/response shape.

Present the file tree to the user before generating.

## Phase 3 — Generate

Write every file. These rules are non-negotiable.

- **Real code, not stubs.** Every function has a real implementation. No `// TODO: implement`,
  no `pass` placeholders, no empty bodies. If a function is complex, implement a working
  simplified version.
- **Syntactically valid.** Every file parses without errors in its language.
- **Imports match dependencies.** Every import corresponds to a package in the manifest
  (`package.json`, `requirements.txt`, `go.mod`, `Cargo.toml`, `pubspec.yaml`, `Gemfile`).
- **Types included.** TypeScript projects use types; Python uses type hints; Go uses typed
  structs; Rust uses typed structs with serde.
- **Environment variables.** If the code reads env vars, generate `.env.example` listing every
  one, commented with its purpose. If the code reads no env vars, omit the file.
- **README.md.** Project description, prerequisites, setup steps (clone, install, configure env,
  run), and available scripts/commands.
- **CI config.** Generate `.github/workflows/ci.yml` with install, lint (if a linter is in deps),
  test, build.
- **.gitignore.** Stack-appropriate ignores — see the table in `references/stack-templates.md`.

**File generation order:**

1. Manifest (`package.json` / `requirements.txt` / `go.mod` / `Cargo.toml` / `pubspec.yaml`)
2. Config files (`.env.example` if needed, `.gitignore`, CI)
3. Database schema / migrations
4. Core business logic
5. API routes / endpoints
6. UI components (if applicable)
7. Tests
8. `README.md`

## Phase 4 — Validate

Work through this checklist:

- [ ] Every imported package exists in the manifest
- [ ] Every file referenced by an import exists in the tree
- [ ] `.env.example` lists every env var used in code
- [ ] `.gitignore` covers build artifacts and secrets
- [ ] README has setup instructions that actually work
- [ ] No hardcoded secrets, API keys, or passwords
- [ ] At least one test file exists
- [ ] Build/start command is documented and would work

Then run the bundled validator against the generated directory:

```bash
python3 scripts/validate_project.py /path/to/generated-project            # text report
python3 scripts/validate_project.py /path/to/generated-project --format json
python3 scripts/validate_project.py /path/to/generated-project --strict    # warnings count as failures
```

The script checks: README present and non-empty, `.gitignore` present, package manifest present,
`.env.example` present when env vars are referenced, no `.env` committed, at least one test file,
and no TODO/FIXME/placeholder code. Treat any FAIL as a defect to fix before handing off.

**Known script limitations** (verified by reading `scripts/validate_project.py`) — the first two
checklist items above are *manual review*, the script does not perform them: it cannot verify
that imports resolve to declared dependencies, and it cannot confirm an import's target file
exists. Also, its placeholder detector flags any line ending in a bare Python `pass`, so a
legitimate `pass` in an empty `except:` block will surface as a warning — inspect and dismiss
those rather than rewriting valid code.

## Conflict Resolutions

These are the tensions found inside the source member, resolved as explicit decision rules.

**CR-1 — CLI tool default: Python, not "Go or Python".** The main file offered "Go or Python"
for CLI tools; the parsing guide specified Python only. *Resolution:* default to Python
(both sources agree it is fastest to ship); use Go only when the spec also carries a
performance or systems signal, which the "high performance / systems" row already covers.
Confidence: **high** — both sources agree on the reasoning, the disagreement was only about
whether to list a second option.

**CR-2 — Mobile default: Flutter, not "Flutter or React Native".** Same shape as CR-1.
*Resolution:* Flutter by default (single cross-platform codebase); React Native only when the
user's surrounding stack is already React/TypeScript. Confidence: **high.**

**CR-3 — CI is always generated; Docker and deploy config are staged.** Phase 3 says generate
`.github/workflows/ci.yml` unconditionally, while Mode B's stage 4 lists "CI" alongside Docker
and deploy config as a later optional addition. *Resolution:* CI is part of the core generation
in every mode — it is cheap, it enforces the mandatory-tests rule, and the validator depends on
tests existing. Only Dockerfiles, container manifests, and vendor-specific deploy configs
(Vercel/Render/Railway configs) are deferred to Mode B stage 4. Confidence: **high** — the
validator and the "always generate tests" rule both depend on CI existing.

**CR-4 — `.env.example` is conditional, not unconditional.** Phase 3 originally said always
generate `.env.example`; the validator only requires it when env vars are actually referenced,
and the CLI example correctly omits it. *Resolution:* generate `.env.example` only when the code
reads environment variables. Confidence: **high** — the validator's behavior confirms the
conditional reading.

**CR-5 — "Write every file" vs. staged delivery.** Phase 3 says write every file; Mode B says
build an MVP first. *Resolution:* Mode A writes everything in one pass; Mode B writes the MVP
first and checkpoints. The trigger in the Mode B definition (auth + db + 3+ feature areas, or
an "MVP" signal from the user) decides which. Confidence: **medium** — the boundary is a
judgment call, not something the source material pins down.

## Anti-Patterns

| Anti-pattern | Fix |
|---|---|
| **Placeholder code** — `// TODO: implement`, `pass`, empty function bodies | Every function gets a real implementation; if complex, implement a working simplified version |
| **Stack override** — picking Next.js when the user said Flask | Always honor explicit tech preferences; only infer when unspecified |
| **Missing .gitignore** — committing `node_modules` or `.env` | Generate stack-appropriate `.gitignore` as one of the first files |
| **Phantom imports** — importing packages not in the manifest | Cross-check every import against the manifest before finishing (manual — the validator cannot do this) |
| **Over-engineering MVP** — Redis caching, rate limiting, WebSockets in a v1 | Build the minimum that works; the user can iterate |
| **Ignoring stated preferences** — user says PostgreSQL, you generate MongoDB | Parse the spec carefully; explicit preferences are non-negotiable |
| **Missing env vars** — code reads `process.env.X` but `.env.example` omits it | Every env var used in code appears in `.env.example` with a comment |
| **No tests** — shipping a repo with zero test files | Minimum: one smoke test per API endpoint, or one test per core function |
| **Hallucinated APIs** — code calls library methods that don't exist | Stick to well-documented, stable APIs; when unsure, use the simplest approach |

## Output Format

The deliverable is a directory containing, at minimum: a package manifest, `.gitignore`,
`README.md`, `.github/workflows/ci.yml`, at least one test file, and — when the code uses env
vars — `.env.example`. Deliver as a created directory tree in the user's workspace, then report:
the tree, the chosen stack and *why*, which fields were inferred vs. explicit, the validation
result, and any inferences the user should confirm.

## Examples

### Example 1 — Task Management API (FastAPI)

> "Build me a task management API. Users can create, list, update, and delete tasks. Tasks have a
> title, description, status (todo/in-progress/done), and due date. Use FastAPI with SQLite. Add
> basic auth with API keys."

```
task-api/
├── README.md
├── .env.example              # API_KEY, DATABASE_URL
├── .gitignore
├── .github/workflows/ci.yml
├── requirements.txt          # fastapi, uvicorn, sqlalchemy, pytest
├── main.py                   # FastAPI app, CORS, lifespan
├── models.py                 # SQLAlchemy Task model
├── schemas.py                # Pydantic request/response schemas
├── database.py               # SQLite engine + session
├── auth.py                   # API key middleware
├── routers/
│   └── tasks.py              # CRUD endpoints
└── tests/
    └── test_tasks.py         # Smoke tests for each endpoint
```

### Example 2 — Recipe Sharing Web App (Next.js)

> "I want a recipe sharing website. Users sign up, post recipes with ingredients and steps, browse
> other recipes, and save favorites. Use Next.js with Tailwind. Store data in PostgreSQL."

```
recipe-share/
├── README.md
├── .env.example              # DATABASE_URL, NEXTAUTH_SECRET, NEXTAUTH_URL
├── .gitignore
├── .github/workflows/ci.yml
├── package.json              # next, react, tailwindcss, prisma, next-auth
├── tailwind.config.ts
├── tsconfig.json
├── next.config.ts
├── prisma/
│   └── schema.prisma         # User, Recipe, Ingredient, Favorite models
├── src/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx          # Homepage — recipe feed
│   │   ├── recipes/
│   │   │   ├── page.tsx      # Browse recipes
│   │   │   ├── [id]/page.tsx # Recipe detail
│   │   │   └── new/page.tsx  # Create recipe form
│   │   └── api/
│   │       ├── auth/[...nextauth]/route.ts
│   │       └── recipes/route.ts
│   ├── components/
│   │   ├── RecipeCard.tsx
│   │   ├── RecipeForm.tsx
│   │   └── Navbar.tsx
│   └── lib/
│       ├── prisma.ts
│       └── auth.ts
└── tests/
    └── recipes.test.ts
```

### Example 3 — CLI Expense Tracker (Python)

> "Python CLI tool for tracking expenses. Commands: add, list, summary, export-csv. Store in a
> local SQLite file. No external API."

Note: no `.env.example` — the code reads no environment variables (CR-4).

```
expense-tracker/
├── README.md
├── .gitignore
├── .github/workflows/ci.yml
├── pyproject.toml
├── src/
│   └── expense_tracker/
│       ├── __init__.py
│       ├── cli.py            # argparse commands
│       ├── database.py       # SQLite operations
│       ├── models.py         # Expense dataclass
│       └── formatters.py     # Table + CSV output
└── tests/
    └── test_cli.py
```

## Confidence & Unverified Claims

- **High confidence:** the four-phase workflow, the generation rules, and the validator's actual
  behavior — all verified by reading the source member and its script directly.
- **Opinionated defaults, not verified facts:** the stack/database/auth inference tables encode a
  practitioner's convenience defaults (e.g. "Next.js for web apps", "PostgreSQL for user
  accounts"). They are internally coherent and consistently applied, but they are choices, not
  empirically validated optima. Honor any explicit user preference over them, always.
- **Unverified:** package version lower bounds in `references/stack-templates.md`
  (e.g. `fastapi>=0.110.0`, `django>=5.0`) were not checked against current releases. They are
  written as permissive lower bounds so they age gracefully, but pin or refresh them if the
  generated install fails or a peer demands a newer major version.
- **Unverified:** no claim is made that generated code is *runtime-correct*, only that it is
  syntactically valid and internally consistent. Actual execution requires the target toolchain,
  which the validator does not invoke.
- **Judgment call (CR-5):** the Mode A / Mode B boundary is heuristic, derived from the source
  member's staging guidance rather than a measured threshold.

## Bundled Assets

- `scripts/validate_project.py` — structural validator (text/JSON output, `--strict` mode).
- `references/stack-templates.md` — per-stack file structures, manifests, run/test commands,
  CI template, and `.gitignore` essentials for Next.js, FastAPI, Express, Go, Rust, Flutter,
  Rails, and Django.
- `references/spec-parsing-guide.md` — deep dive on extraction priority, ambiguity resolution,
  and the four spec shapes summarized in Mode C.

## Cross-References

- `saas-scaffolder` — SaaS-specific scaffolding (Next.js + Stripe + Auth). Prefer it when the
  spec is explicitly a paid SaaS product.
- `spec-driven-workflow` — spec-first development methodology for the surrounding process.
- `database-designer` — database schema design patterns, for non-trivial schemas.
- `senior-fullstack` — full-stack implementation patterns, for deeper feature implementation
  after scaffolding.
