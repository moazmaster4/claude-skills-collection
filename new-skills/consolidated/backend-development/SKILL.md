---
name: backend-development
description: Designs and implements backend systems — REST/GraphQL APIs, microservices, PostgreSQL query optimization, schema migrations, JWT/API-key authentication, RBAC/ABAC authorization, OWASP hardening, and API load testing. Use when the user asks to "design REST APIs", "build an API", "scaffold routes from OpenAPI", "optimize database queries", "fix slow queries", "fix N+1 queries", "design database schema or indexes", "generate migrations", "implement authentication", "implement JWT or API keys", "add rate limiting", "harden API security", "review backend code", "set up GraphQL", "paginate API results", or "load test APIs". Ships three working Python CLI tools (no pip dependencies) plus Node.js/Express reference implementations.
version: 2.0.0
metadata:
  family: backend-development
  domain: engineering
  merged_from:
    - senior-backend
  source_skill_dir: /root/.claude/skills/senior-backend
  consolidation_notes: >
    Single-member family. Member read in full (SKILL.md + 3 reference docs + 3 scripts).
    All three scripts were executed to verify their real CLI surfaces. The source SKILL.md
    documented several CLI flags that do not exist in the shipped scripts; those usages were
    corrected here (see "Corrections to the source documentation" below). No member files
    under /root/.claude/skills were modified.
---

# Backend Development

Backend development patterns, API design, PostgreSQL database optimization, security
hardening, and three working CLI tools. Consolidated from the `senior-backend` skill.

The three scripts are **pure Python standard library** (verified: `argparse`, `urllib`,
`threading`, `statistics`, `re`, `dataclasses` only — no `psycopg2`, no `sqlalchemy`, no
`requests`). Run them with `python3` directly; nothing to install.

---

## When to use

Reach for this skill when the task is server-side:

- Designing or refactoring a REST or GraphQL API (resources, versioning, errors, pagination).
- Scaffolding route handlers + validation + TypeScript types from an OpenAPI spec.
- Diagnosing or fixing slow PostgreSQL queries, missing indexes, or N+1 query patterns.
- Designing indexes, or generating migration + rollback files from a schema diff.
- Implementing authentication (JWT, API keys, sessions) or authorization (RBAC / ABAC).
- Hardening an API before production (OWASP Top 10, headers, rate limiting, secrets).
- Load testing an endpoint to measure throughput and latency percentiles.

Do **not** use for frontend/UI work, infrastructure-as-code, or CI/CD pipeline setup.

---

## Tools (verified CLI reference)

> Every command below was executed against the shipped script. Flags listed here are the
> real flags. If you reach for a flag that is not listed, it does not exist.

### 1. API Scaffolder — `scripts/api_scaffolder.py`

Generates route handlers, validation middleware, and TypeScript types from an OpenAPI
spec (YAML or JSON). Direction is **spec → code only**; it cannot reverse-engineer a spec
from existing route files, and it cannot introspect a live database.

```bash
python3 scripts/api_scaffolder.py openapi.yaml --output src/routes/
python3 scripts/api_scaffolder.py spec.json --framework fastify --output src/api/
python3 scripts/api_scaffolder.py openapi.yaml --types-only --output src/types/
```

| Flag | Values | Notes |
|------|--------|-------|
| `spec` (positional) | path | OpenAPI spec, YAML or JSON |
| `--output`, `-o` | dir | Default `./generated` |
| `--framework`, `-f` | `express` \| `fastify` \| `koa` | Default `express` |
| `--types-only` | flag | Emit only TypeScript types |
| `--verbose`, `-v` | flag | |
| `--json` | flag | Emit machine-readable summary |

Verified output for a 2-path spec: `types.ts`, `validators.ts`, `default.routes.ts`,
`index.ts` ("Generated 2 route handlers").

### 2. Database Migration Tool — `scripts/database_migration_tool.py`

A **static SQL schema file analyzer**. It parses `.sql` files, suggests indexes, and
generates migration + rollback files. It has **no database connectivity** — there is no
`--connection` flag, no driver import, and it cannot run or dry-run a migration against a
live database.

```bash
python3 scripts/database_migration_tool.py schema.sql --analyze
python3 scripts/database_migration_tool.py old.sql --compare new.sql --output migrations/
python3 scripts/database_migration_tool.py schema.sql --suggest-indexes --output migrations/
```

| Flag | Values | Notes |
|------|--------|-------|
| `schema` (positional) | path to `.sql` | Not a connection string |
| `--analyze` | flag | Report issues and optimizations |
| `--compare` | path to `.sql` | Diff two schema files, emit migration + rollback |
| `--suggest-indexes` | flag | Emit `CREATE INDEX` statements |
| `--output`, `-o` | dir | |
| `--verbose`, `--json` | flags | |

Verified: `--analyze --suggest-indexes` on a two-table schema produced 3 index suggestions;
`--compare` produced `YYYYMMDD_HHMMSS_migration.sql` and a paired `_rollback.sql`.

Known quirk (accept it, don't chase it): the tool can emit **duplicate** suggestions for the
same column — e.g. `orders.user_id` once as "Foreign key" and again as "Likely foreign key".
Deduplicate before applying.

### 3. API Load Tester — `scripts/api_load_tester.py`

Threaded HTTP load tester reporting throughput, latency percentiles, and recommendations.
`--compare` takes **two URLs**, not a baseline file.

```bash
python3 scripts/api_load_tester.py https://api.example.com/users --concurrency 50 --duration 30
python3 scripts/api_load_tester.py https://api.example.com/orders --method POST \
  --header "Authorization: Bearer token123" --body '{"product_id": 1}' --concurrency 100
python3 scripts/api_load_tester.py https://api.example.com/v1/users https://api.example.com/v2/users \
  --compare --concurrency 50 --duration 30
python3 scripts/api_load_tester.py https://api.example.com/users --json --output run.json
```

| Flag | Values | Notes |
|------|--------|-------|
| `urls` (positional) | 1+ URLs | Two required with `--compare` |
| `--method`, `-m` | `GET`\|`POST`\|`PUT`\|`PATCH`\|`DELETE` | Default `GET` |
| `--body`, `-b` | JSON string | |
| `--header`, `-H` | `"Name: Value"` | Repeatable |
| `--concurrency`, `-c` | int | Default `10` |
| `--duration`, `-d` | seconds | Default `10` |
| `--timeout`, `-t` | seconds | Default `30` |
| `--compare` | flag | Requires exactly 2 URLs |
| `--no-verify-ssl` | flag | For self-signed test targets |
| `--verbose`, `--json`, `--output` | flags / path | `--json` emits parseable results |

Output includes total/successful/failed requests, requests/sec, and latency
min/avg/**P50/P90/P95/P99**/max/stddev, plus threshold recommendations.

Two behaviors to know so you don't misread results:
- The reported `Duration` is **wall-clock elapsed time**, not the `--duration` you asked
  for. Throughput (requests/sec) is computed on elapsed time, which is correct — just don't
  expect the two numbers to match when latency is high.
- Against a high-latency target, the tool fires at most as many requests as the concurrency
  window allows within the window; requests in flight still complete and are counted.

---

## Modes (named approaches, each credited to its source)

The source member solves several jobs via genuinely different methods. Each is kept as a
named mode with an explicit pick-rule.

### M1. API style: REST vs GraphQL vs Hybrid
*(from `references/api_design_patterns.md` §1)*

- **Use REST when:** simple CRUD, public APIs, file uploads/downloads, service-to-service
  calls, HTTP caching matters.
- **Use GraphQL when:** bandwidth-constrained mobile clients, complex nested data in one
  round trip, fast-moving frontend requirements, many client shapes, real-time subscriptions.
- **Use Hybrid when:** both apply — REST at `/api/v1/*` and `/files/*`, GraphQL at
  `/graphql`, behind one gateway.

### M2. Pagination: offset vs cursor
*(from `references/api_design_patterns.md` §5 and `references/database_optimization_guide.md` §5)*

- **Use offset when:** you need random access (jump to page N) and the dataset is small or
  admin-internal. Tolerate inconsistency under concurrent writes.
- **Use cursor when:** the table is large, the feed is real-time, or you are paginating deep
  (`OFFSET 10000+` forces the DB to scan and discard rows it never returns).
- Never expose unbounded `limit`; cap it (e.g. `.max(100)`).

### M3. N+1 fix: JOIN vs batch loading vs ORM eager load
*(from `references/database_optimization_guide.md` §3)*

- **JOIN** — one query. Best for to-one. Caution on to-many: a join fans out and
  multiplies rows (a user with 100 orders returns 100 user-duplicated rows), which inflates
  payload and can blow up on large fan-out.
- **Batch loading (DataLoader pattern)** — two queries, `WHERE user_id = ANY($1)`, then
  group in application memory. Best for to-many at scale; avoids fan-out duplication.
- **ORM eager loading** (`prisma include`, TypeORM `relations`, Sequelize `include`) —
  least code, but you must confirm it emits a JOIN or a batch, not a hidden per-row query.

### M4. Authentication: JWT vs API key vs server session
*(from `references/api_design_patterns.md` §6 and `references/backend_security_practices.md` §5)*

- **JWT** — stateless, for distributed/mobile clients. Access token 15m, RS256, refresh
  token rotated with family detection.
- **API key** — service-to-service. Store and look up the **SHA-256 hash**, never the
  plaintext key.
- **Server session** (Redis-backed `express-session`) — browser apps. Regenerate the
  session on login and on privilege change to prevent fixation.

### M5. Authorization: RBAC vs ABAC
*(from `references/backend_security_practices.md` §6)*

- **RBAC** — role → permission map, checked in middleware. Use when access is coarse and
  role-shaped (`user`/`moderator`/`admin`).
- **ABAC** — policy list evaluated over a context (owner, department, time, IP). Use when
  access depends on resource attributes or environment, e.g. "no high-sensitivity reads
  outside business hours".
- Always pair with **ownership checks** (A01): never return a resource by ID without
  confirming `req.user.id === id` or an admin role.

---

## Conflict resolutions (explicit decision rules)

Internal contradictions found inside the source member, and the resolution adopted:

**C1 — JWT access-token lifetime.** The security workflow showed `expiresIn: '1h'`; the
reference doc and its own checklist say 15–30 min.
**Resolution:** **15 minutes** for access tokens, **7 days** for rotated refresh tokens.
The shorter value is the internally consistent and standard one; the `1h` line was the
outlier. *Confidence: high.*

**C2 — Helmet `crossOriginEmbedderPolicy`.** The workflow set it to `true`; the reference
doc set it to `false` with the note "Enable if using SharedArrayBuffer".
**Resolution:** **`false` by default.** COEP `true` blocks loading any cross-origin
resource that does not also send CORP headers — it will silently break images, scripts,
and iframes from CDNs. Enable it only when you specifically need `SharedArrayBuffer`.
*Confidence: high.*

**C3 — Response envelope `meta` key casing.** SKILL.md used `meta: { requestId }`
(camelCase); the reference doc's error handler used `meta: { request_id, timestamp }`
(snake_case).
**Resolution:** **snake_case** — `request_id` and `timestamp`, matching the more complete
error-handler implementation in the reference. Pick one and apply it everywhere; the
envelope must not switch casing between endpoints. *Confidence: medium* (either is
defensible; consistency is the actual requirement).

**C4 — Assertion flags on the load tester.** The security workflow called for
`--expect-rate-limit` and `--expect-status 400`. **Neither flag exists** (verified against
the source and by running `--help`).
**Resolution:** assert via output, not flags. Run with `--json --output run.json`, then
read `failed_requests`, the latency percentiles, and per-URL status counts from the JSON.
To exercise rate limiting, hammer the endpoint (`--concurrency 200 --duration 10`) and
confirm 429s appear in the results; to exercise input validation, `POST` an invalid
`--body` and confirm 400s. *Confidence: high.*

**C5 — Live-database operations.** The source documented
`--connection postgres://... --migrate file.sql --dry-run`. **None of those flags exist and
the tool imports no database driver** — it is a static `.sql` file analyzer.
**Resolution:** the tool owns *static analysis, schema diff, and migration file
generation*. For anything against a live database (running `EXPLAIN ANALYZE`, reading
`pg_stat_statements`, applying `CREATE INDEX CONCURRENTLY`), execute the SQL recipes in
`references/database_optimization_guide.md` §1, §2, §7 through your own client. Do not
invent a `--connection` flag. *Confidence: high.*

**C6 — Spec round-tripping.** The source documented `--from-db` (scaffold from a live
database) and `src/routes/ --generate-spec` (reverse-engineer a spec from routes). **Neither
exists.**
**Resolution:** the OpenAPI spec is the **source of truth**, authored by hand using the
resource-naming and versioning rules in `references/api_design_patterns.md` §2–§3;
scaffolding is one-way from spec to code. To regenerate after edits, update the spec, then
re-run the scaffolder. *Confidence: high.*

**C7 — `--compare` argument shape.** The source's "Common Commands" showed
`--compare baseline.json`. **Wrong on two counts:** `--compare` is a boolean flag and it
requires **two URLs** (it errors otherwise: "Error: --compare requires two URLs").
**Resolution:** pass two URLs positionally, as in the verified example above.
*Confidence: high.*

**C8 — Corrupted validation snippet.** The security workflow contained the malformed line
`name: "zstringmin1max100"`.
**Resolution:** corrected to `name: z.string().min(1).max(100).trim()`, matching the
complete Zod schema in `references/backend_security_practices.md` §2. *Confidence: high.*

---

## Step-by-step procedures

### Workflow A: Design and build an API

1. **Model resources.** Plural nouns, lowercase, hyphenated, no verbs, no extensions:
   `/users`, `/users/{id}/orders`, `POST /orders/{id}/cancel` for non-CRUD actions.
2. **Write the OpenAPI spec** by hand (`openapi.yaml`) — this is the source of truth. Define
   paths, request bodies, query params, and `$ref` component schemas.
3. **Choose versioning.** URL path (`/api/v1`) is the default recommendation — explicit and
   easy to route. Add `Deprecation`, `Sunset`, and `Link rel="successor-version"` headers
   when superseding a version. Classify changes: adding endpoints/optional fields is
   non-breaking; removing/renaming/re-typing is breaking and needs a new version.
4. **Scaffold.**
   ```bash
   python3 scripts/api_scaffolder.py openapi.yaml --framework express --output src/routes/
   ```
5. **Implement business logic** in the generated handlers; leave the auto-generated
   validation middleware in place (it is derived from your spec).
6. **Choose pagination** per M2 — cursor for large/high-churn, offset for random access.
7. **Wrap errors in the standard envelope** (see Output format below), with distinct error
   codes per category and a `request_id` on every response.

### Workflow B: Optimize a slow database

1. **Find the slow queries.** Against the live DB, read `pg_stat_statements` ordered by
   `total_exec_time`, and check `pg_stat_activity` for queries over 5 minutes.
2. **Read the plan.** `EXPLAIN (ANALYZE, BUFFERS)` the worst offender. Scan-type ladder,
   best→worst: Index Only Scan → Index Scan → Bitmap Index Scan → Index Scan + Filter →
   Seq Scan (small table, fine) → Seq Scan (large table, bad) → Nested Loop over large
   inputs (very bad). Warning signs: `Rows Removed by Filter` in the millions, or a Nested
   Loop whose inner side runs per outer row.
3. **Static-analyze the schema** for structural issues and index suggestions:
   ```bash
   python3 scripts/database_migration_tool.py schema.sql --analyze --suggest-indexes --output migrations/
   ```
   Deduplicate repeated suggestions before applying.
4. **Design indexes** correctly: composite column order is `=` columns first, then
   range/sort columns (`(user_id, status, created_at DESC)`); a leftmost-prefix query that
   skips the first column cannot use the index. Add partial indexes for filtered queries,
   covering indexes (`INCLUDE`) to get Index Only Scans, and `GIN`/`GiST` for JSONB, arrays,
   and geometric data.
5. **Fix N+1** per M3 — detect it in production with a query-counting wrapper that warns
   past a threshold per request.
6. **Diff and generate the migration**, then review:
   ```bash
   python3 scripts/database_migration_tool.py old.sql --compare new.sql --output migrations/
   ```
7. **Apply safely against the live DB.** `CREATE INDEX CONCURRENTLY` (never plain
   `CREATE INDEX` on a large table; note `CONCURRENTLY` cannot run inside a transaction).
   Prefer nullable column adds or PG11+ constant defaults to avoid a table rewrite. Drop
   columns in three phases: stop writing → wait for deployments → drop.
8. **Re-measure.** Re-run the plan and `pg_stat_statements`; confirm improvement, and drop
   indexes with `idx_scan = 0` that are not constraint-backed.

### Workflow C: Harden an API for production

1. **Secrets.** Validate all env vars at startup with a Zod schema (`min(32)` for
   `JWT_SECRET`, `sk_`/`whsec_` prefixes for Stripe). Never log secrets; redact
   `authorization`, `cookie`, `password`, `token`, `*.secret`, `*.apiKey` in the logger.
   Support a previous-and-current key list during rotation.
2. **Authentication.** bcrypt with cost ≥ 12 (bcrypt truncates at 72 bytes — cap password
   length there); RS256 access tokens at 15m with `issuer`/`audience` verified; refresh
   tokens stored hashed, rotated, with family detection; regenerate sessions on login.
3. **Authorization.** RBAC middleware or ABAC policies (M5), plus an explicit ownership
   check on every object-by-ID route.
4. **Input validation.** Zod schema per endpoint; `safeParse` and map errors to `details`.
   Parameterize every query (never string interpolation — `$1` placeholders, or
   `$queryRaw` not `$queryRawUnsafe`); allowlist dynamic column names; sanitize file paths
   against a base dir to stop traversal; sanitize rich text with DOMPurify.
5. **Rate limit.** Tiered limits (anonymous / authenticated / premium), Redis-backed at
   scale. Most aggressive on sensitive endpoints: forgot-password at 3 per 15 minutes, with
   constant response body and a padded minimum response time to defeat enumeration and
   timing attacks.
6. **Headers.** Helmet with HSTS (`max-age=31536000; includeSubDomains; preload`), CSP,
   `nosniff`, `X-Frame-Options: DENY`, strict referrer policy; COEP `false` unless you need
   `SharedArrayBuffer` (C2). CORS with an explicit origin list, never `*` with credentials.
7. **Verify by load.** Exercise limits and validation under load and read the results from
   JSON (C4):
   ```bash
   python3 scripts/api_load_tester.py https://api.example.com/login --concurrency 200 --duration 10 --json --output login.json
   python3 scripts/api_load_tester.py https://api.example.com/users --method POST --body '{"email": "not-an-email"}' --json --output val.json
   ```
8. **Dependencies and audit trail.** `npm audit --audit-level=high` in CI, lock file
   committed, automated dependency updates. Log every security event
   (`AUTH_SUCCESS`/`AUTH_FAILURE`/`PERMISSION_DENIED`/`RATE_LIMIT_EXCEEDED`/…) with IP,
   user agent, path, and `request_id`.

---

## Output format

Standard success and error envelopes (snake_case `meta`, per C3):

```json
{
  "data": { "id": 1, "name": "John" },
  "meta": { "request_id": "req_abc123", "timestamp": "2024-01-15T10:30:00Z" }
}
```

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": [
      { "field": "email", "code": "INVALID_FORMAT", "message": "Must be a valid email address" }
    ],
    "documentation_url": "https://api.example.com/docs/errors#validation"
  },
  "meta": { "request_id": "req_abc123", "timestamp": "2024-01-15T10:30:00Z" }
}
```

Error handler rules: log full detail server-side for 5xx; return a generic message to the
client in production and only expose `err.message`/stack in development. Rate-limit
responses use `RATE_LIMIT_EXCEEDED` with `limit`, `window`, and `retry_after`, and should
carry `X-RateLimit-Limit` / `X-RateLimit-Remaining` / `X-RateLimit-Reset` / `Retry-After`.

Status codes: 200 success, 201 created, 204 no content, 400 validation, 401 authentication
required (distinct codes: `AUTHENTICATION_REQUIRED` / `TOKEN_EXPIRED` / `INVALID_TOKEN`),
403 permission denied, 404 not found, 409 conflict, 429 rate limit, 500/502/503 server-side.

Rate-limit payload for POSTs must be idempotent-safe: accept an `Idempotency-Key` header,
cache the response keyed on it (24h), and replay the cached status+body on repeat submits.

---

## Reference documentation

| File | Contains | Use when |
|------|----------|----------|
| `references/api_design_patterns.md` | REST vs GraphQL, resource naming, versioning, error envelope, pagination, JWT/API-key auth, rate limiting, idempotency, HTTP method semantics | Designing or versioning an API |
| `references/database_optimization_guide.md` | EXPLAIN reading, index types and composite order, N+1 fixes, connection pooling and pool sizing, query patterns, safe migrations, monitoring/alerting thresholds | Fixing slow queries or planning migrations |
| `references/backend_security_practices.md` | OWASP Top 10 mitigations, Zod validation and sanitization, SQLi/XSS prevention, auth/session security, RBAC/ABAC, Helmet+CORS, secrets and Vault, security logging | Hardening before production |

---

## Corrections to the source documentation

For the record — these usages appeared in the source `senior-backend/SKILL.md` but **do not
exist in the shipped scripts**. They were removed or replaced here; the originals under
`/root/.claude/skills/senior-backend/` are untouched.

| Removed / replaced | Why |
|---|---|
| `api_scaffolder.py --from-db postgres://...` | Flag does not exist |
| `api_scaffolder.py src/routes/ --generate-spec` | Flag does not exist; tool is one-way spec→code |
| `database_migration_tool.py --connection ...` | Flag does not exist; no DB driver imported |
| `database_migration_tool.py --migrate file.sql` / `--dry-run` | Flags do not exist |
| `api_load_tester.py --expect-rate-limit` / `--expect-status` | Flags do not exist |
| `api_load_tester.py --compare baseline.json` | `--compare` is a boolean needing two URLs |
| `name: "zstringmin1max100"` | Corrupted line; corrected to a real Zod chain |

---

## Confidence & unverified claims

**High confidence.** Every CLI flag, output filename, and behavior attributed to the three
scripts was verified by reading the source and by executing the tool (scaffolder against a
test OpenAPI spec, migration tool against a two-table schema in `--analyze`,
`--suggest-indexes`, and `--compare` modes, load tester against both a remote and a local
HTTP server). The reference-document patterns (index ordering, N+1, OWASP mitigations,
Helmet/CORS, pagination, idempotency) are internally coherent and mutually consistent once
the conflicts C1–C3 were resolved. All three scripts are pure Python stdlib with no
third-party dependencies — confirmed by import inspection.

**Medium confidence.**
- The choice of snake_case for the `meta` envelope keys (C3) is a convention call, not a
  fact; the value is consistency, and either casing works if applied uniformly.
- No benchmark was run to justify the specific alert thresholds in the reference docs
  (query P95 > 500ms warning / > 2s critical, cache hit ratio < 95%, failed-logins > 5/15min,
  etc.). They are reasonable defaults, not measured baselines — calibrate them to your own
  traffic before wiring them to pagers.
- The connection-pool sizing formula `(CPU cores × 2) + effective_spindle_count` is the
  widely-cited PostgreSQL heuristic, not a measured optimum for any specific workload;
  treat it as a starting point and adjust from observed queueing.

**Low confidence / not verified.**
- Framework output other than `express` was not executed end-to-end. `--framework fastify`
  and `koa` are accepted by the CLI and the code branches on them, but only the Express
  generator's output was inspected. Verify the generated file layout before relying on them.
- The `npx snyk test` and `node-vault` snippets were not executed; they are illustrative
  integrations, not tested code.
- The example values in the reference docs (hosts like `api.example.com`, the `Sunset`
  date `Sat, 01 Jun 2025`) are placeholders — the Sunset date in particular is in the past
  relative to this skill's version date and must be regenerated when used.
- The `parseDuration` helper referenced by the Redis rate-limiter snippet is not defined in
  the reference; supply your own implementation.

**No web searches were performed.** The factual claims above are either verified directly
from the shipped scripts or are standard, long-established practice (bcrypt's 72-byte
truncation, PG11 constant-default optimization, `CREATE INDEX CONCURRENTLY` semantics,
composite-index leftmost-prefix behavior) that did not warrant a lookup.
