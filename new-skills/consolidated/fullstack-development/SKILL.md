---
name: fullstack-development
description: Fullstack development toolkit — project scaffolding for Next.js, FastAPI+React, MERN, and Django+React stacks, code quality analysis with security and complexity scoring, and stack selection guidance. Use when the user asks to "scaffold a new project", "create a Next.js app", "set up FastAPI with React", "build a MERN app", "analyze code quality", "audit my codebase", "check for security issues in codebase", "what stack should I use", "generate project boilerplate", or mentions fullstack development, project setup, tech stack comparison, or monorepo/backend+frontend structure.
version: 2.0.0
metadata:
  domain: engineering
  source_members:
    - senior-fullstack
  consolidation: single-member family; member audited, defects fixed, structure upgraded
  tools:
    - scripts/project_scaffolder.py
    - scripts/code_quality_analyzer.py
  references:
    - references/tech_stack_guide.md
    - references/architecture_patterns.md
    - references/development_workflows.md
---

# Fullstack Development

One toolkit covering the three distinct jobs a fullstack engineer hits repeatedly: **start a
project**, **judge an existing codebase**, and **choose a stack**. Each job has its own tool and
its own mode — they are not interchangeable.

Consolidated from `senior-fullstack`. During audit the member's scaffolder was found to be
**non-functional** (it crashed on every invocation) and to silently emit wrong content into
several files; both defects are fixed here. Details in [Fixed Defects](#fixed-defects).

---

## When to use

Reach for this skill when the request is one of:

| Intent | Signal words | Mode |
|--------|--------------|------|
| Greenfield project | "scaffold", "bootstrap", "generate boilerplate", "create a … app", "set up a fullstack project" | **Scaffold-First** |
| Judging existing code | "audit my codebase", "analyze code quality", "check for security issues", "how good is this code", "what's the tech debt" | **Audit-First** |
| Choosing technology | "what stack should I use", "Next.js or React+Vite", "Postgres or Mongo", "which framework" | **Advisory** |

Do **not** use this skill for: writing application feature code inside an existing scaffold
(that's ordinary engineering, no toolkit needed), or for CVE scanning at scale — the analyzer's
dependency check is a small hardcoded list, not a vulnerability database. For real CVE work use
`npm audit` / `pip-audit` / `osv-scanner` or a dedicated security skill.

---

## Modes

### Mode 1 — Scaffold-First (greenfield)

**Source:** `senior-fullstack` → `scripts/project_scaffolder.py`

Generates a runnable project skeleton: source layout, config files, Dockerfile per service,
docker-compose for the database, `.env.example`, and a README describing the services it ships.

**Templates:**

| Template | Stack | Services |
|----------|-------|----------|
| `nextjs` | Next.js 14+ App Router, TypeScript, Tailwind | one |
| `fastapi-react` | FastAPI + SQLAlchemy + React/Vite + PostgreSQL | two |
| `mern` | Express + Mongoose + React/Vite + MongoDB | two |
| `django-react` | Django REST Framework + React/Vite + PostgreSQL | two |

```bash
python scripts/project_scaffolder.py --list-templates
python scripts/project_scaffolder.py nextjs my-app
python scripts/project_scaffolder.py mern my-app --output ./projects
python scripts/project_scaffolder.py nextjs my-app --json
```

Every scaffold ends with printed **next steps** — the exact commands that bring that template up.
Follow them; do not improvise the startup sequence.

### Mode 2 — Audit-First (existing codebase)

**Source:** `senior-fullstack` → `scripts/code_quality_analyzer.py`

Static analysis producing a 0–100 score with letter grade, security findings by severity,
complexity hotspots, dependency health, coverage estimate, and documentation completeness.

```bash
python scripts/code_quality_analyzer.py /path/to/project --verbose
python scripts/code_quality_analyzer.py . --json --output audit.json
```

Reads source only; no network, no package installation. Safe to point at a repo you don't trust.

### Mode 3 — Advisory (stack selection)

**Source:** `senior-fullstack` → the three reference guides.

Use the reference that matches the question:

- `references/tech_stack_guide.md` — "which framework / database / ORM / auth / platform?"
- `references/architecture_patterns.md` — "how should I structure this?" (components, clean
  architecture, REST/GraphQL, caching, auth flows)
- `references/development_workflows.md` — "how do we run this day to day?" (Docker Compose dev,
  git workflow, CI/CD, testing pyramid, deploy strategies, observability)

---

## Conflict resolutions

Two pieces of the member give different answers for the same question. Both are right under
different conditions, so the rule is which one wins when.

### CR-1: "Rapid prototype" — Next.js API routes, or Express/Django?

- `SKILL.md` Stack Decision Matrix says: rapid prototype → **Next.js API routes**.
- `tech_stack_guide.md` Framework Selection says: rapid prototype → **Express or Django**.

**Decision rule — use A when / use B when:**

- **Use Next.js API routes when** the prototype is UI-first and the team writes TypeScript. One
  deployment, one repo, zero inter-service CORS or auth plumbing. Time-to-demo is the constraint.
- **Use Express or Django when** the prototype is data- or integration-first (many endpoints,
  background jobs, third-party API orchestration, heavy ORM work). Shoving that into API routes
  fights the framework; the separate process is cheaper than the workaround.

The tiebreaker question: *what is the prototype mostly doing when the user is not looking?*
Rendering → Next.js routes. Talking to other systems → separate backend.

### CR-2: Monolith vs microservices for a new fullstack app

`architecture_patterns.md` lists both with honest costs (microservices = high complexity, "large
orgs, diverse tech"). The scaffolder only emits single-repo multi-service layouts.

**Decision rule:** default to monolith or modular monolith unless two of these are true —
multiple teams, independently-scaling load on one part, or polyglot requirements. A scaffolded
`fastapi-react` / `mern` split is *two deployables in one repo*, which is not microservices; do
not let the two-service layout trick you into adding service-mesh machinery.

### CR-3: Which database — PostgreSQL or MongoDB?

Both the matrix and the guide agree; the rule that makes it actionable:

- **PostgreSQL** unless you have a specific reason. JSONB covers most schema-flexibility wants,
  and complex queries, transactions, and joins are where Postgres pays rent.
- **MongoDB** when the schema is genuinely document-shaped *and* changes shape frequently *and*
  you rarely join. "It feels more flexible" is not a reason — it is a schema you have not
  designed yet, and you will pay for it at report time.

### CR-4: Auth — buy it or build it?

- **Buy (Auth.js / Clerk / hosted IdP)** for anything user-facing going to production soon, and
  for anything needing MFA, SSO, or enterprise IdP federation.
- **Build (custom JWT + refresh)** when you are a microservices backend consumed by your own
  frontends, or when compliance forbids a third party seeing tokens.

`architecture_patterns.md` gives the correct JWT+refresh flow: **access token in memory (15 min),
refresh token in an httpOnly cookie (7d), token version for revocation**. Do not store access
tokens in localStorage — that detail is load-bearing, not stylistic.

---

## Step-by-step procedures

### Scaffold-First

1. **Pick the template** using the [decision matrix](#quick-reference) and CR-1/CR-3 above.
2. **Scaffold** into a fresh directory (the tool refuses to overwrite an existing dir — that
   refusal is a safety feature, not an error).
3. **Verify the scaffold**: confirm a manifest exists at the project root
   (`package.json`, or `requirements.txt` in `backend/`).
4. **Copy environment**: `cp .env.example .env.local` (or `.env` for Python services).
5. **Run the Audit-First mode on the fresh scaffold.** This is not busywork: every template ships
   deliberate **placeholder secrets** (flagged with `⚠️ SCAFFOLDING PLACEHOLDER`), and the
   analyzer will report them as high-severity findings. Replacing them is the acceptance gate for
   step 6 — a scaffold you cannot pass an audit on is not done.
6. **Install and start** using the printed next steps, in the terminals the README specifies.

### Audit-First

1. Run `code_quality_analyzer.py <path> --verbose` and read the summary first, then the findings.
2. **Triage by severity, not by score.** Score is a coarse aggregate; a single P0 dominates a
   room full of P3s.
3. **Fix all critical (P0) findings immediately**, then re-run the analyzer and confirm they are
   gone. A finding you did not re-verify is a finding you did not fix.
4. **File P1/P2 as tickets** — do not let them block the current change.
5. For anything you intend to act on, **read the actual code at the reported line** before
   believing the finding. The analyzer is a heuristic scanner (see Confidence); it produces false
   positives, particularly on prose values assigned to secret-named keys.

### Advisory

1. Restate the constraint that actually binds: SEO? team skills? compliance? budget? scale?
2. Open the matching reference guide and read the **comparison matrix**, not just the
   recommendation line — the trade-off columns are where the decision is made.
3. State the choice as: *chosen option, the constraint it satisfies, and the cost accepted*.
   A recommendation that cannot name its cost is not a decision.

---

## Output format

- **Scaffold-First** prints next steps to stdout; with `--json` returns
  `{success, project_name, template, description, location, files_created, directories_created, next_steps}`.
  Failure is `{success: false, error: "..."}` with a non-zero exit — check `success`, do not
  grep the prose.
- **Audit-First** prints a bordered report: overall score/grade, per-category sections, and a
  numbered prioritized recommendation list (`[P0] SECURITY` …). Verbose mode appends per-file
  finding lines `[SEVERITY] path:line - message`. `--json` returns the same data structured;
  `--output` writes it to a file.
- **Advisory** has no tool output — deliver the decision in the form given in step 3 above.

---

## Quick reference

### Stack decision matrix

| Requirement | Recommendation |
|-------------|---------------|
| SEO-critical site | Next.js with SSR |
| Internal dashboard | React + Vite |
| API-first backend | FastAPI or Fastify |
| Enterprise scale | NestJS + PostgreSQL |
| Rapid prototype, UI-first | Next.js API routes |
| Rapid prototype, integration-first | Express or Django (see CR-1) |
| Document-heavy, join-light data | MongoDB |
| Complex queries / transactions | PostgreSQL |
| Real-time features | Add a WebSocket layer (or Redis pub/sub) |

### Common issues

| Issue | Solution |
|-------|----------|
| N+1 queries | DataLoader (GraphQL) or eager loading / `include` (Prisma/SQLAlchemy) |
| Slow builds | Check bundle size; lazy-load routes and heavy components |
| Auth complexity | Prefer Auth.js / Clerk over hand-rolled (see CR-4) |
| Type errors | Enable `strict` in tsconfig; the scaffolds already do |
| CORS issues | Configure the backend CORS middleware; the Vite dev proxy handles local dev |

### Scaffold-to-audit gate (the loop that makes the two tools one skill)

```
scaffold  →  .env.example contains PLACEHOLDER secrets
analyze   →  reports them as HIGH "hardcoded default secret/key"
replace   →  move values to environment, no literal fallback in source
re-run    →  finding cleared  →  scaffold accepted
```

---

## Fixed defects

Everything under `/root/.claude/skills/senior-fullstack` is untouched; these fixes exist only in
this merged copy.

**In `project_scaffolder.py`:**

1. **Crash on every invocation.** `create_project` computed
   `str(dir_path / filename)` where both operands were `str`, raising `TypeError: unsupported
   operand type(s) for /: 'str' and 'str'`. No template could be generated at all. Fixed by
   passing `dir_path` and `filename` separately.
2. **Wrong content written to same-named files.** Content dispatch keyed on bare filename, so
   files sharing a basename across a template got whichever entry was declared last. Concretely
   broken before the fix: a Node `Dockerfile` written into Python backends; an Express server
   written into the Next.js `src/types/index.ts`; a Next.js `package.json` (with `next dev`
   scripts and no Express/Mongoose deps) written into the MERN `server/`; Django backends
   receiving the FastAPI `requirements.txt`; MERN projects receiving a PostgreSQL
   `docker-compose.yml` while their next steps said `docker compose up -d mongo`. Fixed with
   exact `(template, dir, filename)` dispatch that wins over the basename fallback.
3. **Unbuildable Vite frontends.** The React frontends emitted `@tailwind` directives and Tailwind
   classes but shipped no Tailwind/PostCSS config or dev dependencies. Added
   `tailwind.config.ts` and `postcss.config.js` plus the matching dev dependencies to all three
   Vite frontends.
4. **READMEs and `.env.example` contradicted the services.** Multi-service templates got a
   single-service README ("open http://localhost:3000") and MERN got a Postgres-flavored env
   file. Both are now template-aware.

**In `code_quality_analyzer.py`:**

5. **Secret detector could not see the scaffolder's own placeholders.** The `hardcoded_secret`
   pattern only matched `NAME = "literal"`, so the annotated form (`SECRET_KEY: str = "..."`),
   the fallback form (`JWT_SECRET: process.env.X || "..."`), and the default-argument form
   (`getenv("DJANGO_SECRET_KEY", "change-me")`) all went undetected — which meant the
   scaffold→audit gate in the loop above could never fire. Widened the existing pattern and added
   a `hardcoded_secret_default` pattern (severity **high**, one notch below a directly embedded
   secret, since a fallback default is a weaker finding) that catches all three shapes.

Verification: all four templates generate, every generated `package.json`/`tsconfig.json` parses
as JSON, every generated Python file compiles, no cross-stack contamination remains (no `express`
in Next.js output, no `next dev` in MERN server, no FastAPI deps in Django backend), and the
analyzer now reports the placeholder secrets in each scaffolded backend.

---

## Confidence & unverified claims

**High confidence.** Both scripts were executed end-to-end in this consolidation — every
template, every CLI flag (`--list-templates`, `--json`, `--output`, `--verbose`, error paths for
unknown template and existing directory). The five defects above were reproduced before fixing and
verified absent after. The tool behavior described here is observed, not asserted.

**Medium confidence.** The reference guides' pattern guidance (clean architecture layout, JWT +
refresh flow, cache-aside, testing pyramid, blue-green/canary) is sound standard practice and
internally coherent, but was **not** executed against a real codebase during this consolidation —
treat the snippets as starting points to adapt, not as verified-working code.

**Low confidence / known-stale specifics** in the reference guides — verify against current
docs before relying on them:

- `development_workflows.md` uses `npm ci --only=production`; that flag was removed in npm 9+.
  Use `npm ci --omit=dev` (or `npm ci --production` in npm 8).
- `development_workflows.md` pins `postgres:16` in Compose while the scaffolder emits
  `postgres:15-alpine`. Harmless, but pick one per project.
- `development_workflows.md` uses `codecov-action@v3`, which is deprecated.
- `tech_stack_guide.md` FastAPI examples use SQLAlchemy legacy `db.query(...)` style against a
  `sqlalchemy>=2.0` pin. It still runs under 2.0's legacy compatibility layer, but new code
  should use the 2.0 `select()` API.
- The analyzer's dependency check compares against a **hardcoded list of four packages**
  (lodash, axios, minimist, jsonwebtoken). It is a smoke check, not a CVE database — a clean
  dependency report means "none of these four", not "no known vulnerabilities".
- The analyzer's coverage metric is a **file-count heuristic** (ratio of test files to source
  files), not measured coverage. Treat the percentage as a coarse signal only.

**Known false-positive class** in the analyzer: a secret-named key assigned a long prose value
(e.g. `errors: { secret: "too short" }`) is reported as a hardcoded secret. This was accepted
deliberately — tightening the pattern further would weaken detection of real secrets, and every
finding is advisory and must be confirmed against the source line anyway.

**Versioning note:** the member shipped no version field. This merged skill is `2.0.0` because
the scaffolder was non-functional before the fix; the member's original content is `1.0.0`.
