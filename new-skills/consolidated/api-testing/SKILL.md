---
name: api-testing
description: "Generate comprehensive API test suites from route definitions. Use when the user asks to create API tests, build integration or contract test suites, test REST endpoints, add coverage for auth/validation/error codes/pagination/uploads/rate limiting, or scaffold tests before implementation (TDD). Triggers on: API tests, integration tests, contract tests, endpoint tests, route coverage, Vitest+Supertest, Pytest+httpx, FastAPI/Express/Next.js/Django REST testing."
version: 2.0.0
metadata:
  category: engineering
  domain: testing / API quality
  merged_from:
    - api-test-suite-builder
  original_tier: powerful
---

# API Test Suite Builder

Scan API route definitions across frameworks and auto-generate comprehensive test
suites covering auth, input validation, error codes, pagination, file uploads, and
rate limiting. Outputs ready-to-run test files for **Vitest + Supertest** (Node) or
**Pytest + httpx** (Python).

---

## When to use

- A new API was added — generate the test scaffold before writing the implementation (TDD).
- A legacy API has no tests — scan routes and generate a baseline coverage suite.
- An API contract review — verify existing tests still match current route definitions.
- Pre-release regression check — ensure every route has at least a smoke test.
- Security-audit prep — generate adversarial-input tests (injection, spoofing, oversized payloads).

**Do not use for:** unit-testing internal functions with no HTTP surface (use a plain
unit-test skill), or load/performance testing (this skill targets functional correctness).

---

## Modes / frameworks

| Mode | Route detection | Test runtime | Source |
|------|-----------------|--------------|--------|
| Next.js App Router | `find` over `app/api/**/route.ts` | Vitest + Supertest | api-test-suite-builder |
| Express | `grep` for `router.`/`app.` method calls | Vitest + Supertest | api-test-suite-builder |
| FastAPI | `grep` for `@app.`/`@router.` decorators | Pytest + httpx | api-test-suite-builder |
| Django REST Framework | `grep` `urlpatterns` + `router.register` | Pytest + httpx | api-test-suite-builder |

The four modes are genuinely different detection strategies (file-convention based vs.
decorator based vs. routing-table based), so all four are kept. Pick by framework, not
by preference.

**Coverage gaps to know about (not silently papered over):**
- Next.js **Pages Router** (`pages/api/*.ts`) is NOT covered by the App Router detector —
  for pages-router projects, scan `pages/api/**` for `export default function handler`
  or `export const config` instead.
- Frameworks outside these four (NestJS, Rails, Spring, ASP.NET Core, Laravel, Adonis,
  Hono) have no canned detector. Fall back to manual route inventory: read the
  framework's router registration file and build the route map by hand.

---

## Step-by-step procedure

1. **Inventory routes.** Run the detection commands for the detected framework (below).
   Treat the output as a *hypothesis*, not truth — grep-based detection misses dynamic
   route registration, middleware-mounted routers, and routes built from config.
2. **Read every route handler.** For each route, extract by reading the actual source:
   - request body schema (required vs. optional fields, types, min/max)
   - auth requirements (middleware, decorators, role checks)
   - return types and status codes actually emitted
   - business rules (ownership checks, role checks, state transitions)
3. **Generate one test file per route group** using the matrices below.
4. **Name tests descriptively**: `"returns 401 when token is expired"`, never `"auth test 3"`.
5. **Use factories/fixtures for test data** — never hardcode IDs.
6. **Assert response shape**, not just the status code.
7. **Verify the suite runs green** before handing it off; a generated suite that fails to
   execute is worse than no suite.

### Route detection commands

**Next.js App Router**
```bash
# Find all route handlers
find ./app/api \( -name "route.ts" -o -name "route.js" \) | sort

# Extract HTTP methods from each route file (use find, not a `**` glob)
find ./app/api -name "route.ts" -exec grep -H \
  -oE "export (async )?function (GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)" {} \; | sort -u

# Full route map
find ./app/api -name "route.ts" | while read f; do
  route=$(echo "$f" | sed 's|./app||' | sed 's|/route.ts||')
  methods=$(grep -oE "export (async )?function (GET|POST|PUT|PATCH|DELETE)" "$f" | \
    grep -oE "(GET|POST|PUT|PATCH|DELETE)")
  echo "$methods $route"
done
```

> Do not write `app/api/**/route.ts` in a shell glob. The `**` recursion requires
> `shopt -s globstar`, and when it is unset the pattern silently collapses to a
> single-level match — you get a *quietly wrong* route inventory, not an error.
> `find` is recursive by default and is the safe form.

**Express**
```bash
# Find all router files
find ./src -name "*.ts" -o -name "*.js" | xargs grep -l "router\.\(get\|post\|put\|delete\|patch\)" 2>/dev/null

# Extract routes with line numbers
grep -rn "router\.\(get\|post\|put\|delete\|patch\)\|app\.\(get\|post\|put\|delete\|patch\)" \
  src/ --include="*.ts" | grep -oE "(get|post|put|delete|patch)\(['\"][^'\"]*['\"]"

# Generate route map (uppercase the method name with tr — portable across sed variants)
grep -rn "router\.\|app\." src/ --include="*.ts" | \
  grep -oE "\.(get|post|put|delete|patch)\(['\"][^'\"]+['\"]" | \
  sed "s/\.\(.*\)('\(.*\)'/\1 \2/" | tr '[:lower:]' '[:upper:]'
```

> The original skill's route-map one-liner used `sed` with `\U` (a GNU-sed-only
> escape to uppercase the rest of the line). On BSD/macOS `sed` — the default on
> developer macs — `\U` is not supported and is emitted literally, corrupting the
> whole route map. The `tr` form above behaves identically everywhere.

**FastAPI**
```bash
# Find all route decorators
grep -rn "@app\.\|@router\." . --include="*.py" | \
  grep -E "@(app|router)\.(get|post|put|delete|patch)"

# Extract with path and function name
grep -rn "@\(app\|router\)\.\(get\|post\|put\|delete\|patch\)" . --include="*.py" | \
  grep -oE "@(app|router)\.(get|post|put|delete|patch)\(['\"][^'\"]*['\"]"
```

**Django REST Framework**
```bash
# urlpatterns extraction
grep -rn "path\|re_path\|url(" . --include="*.py" | grep "urlpatterns" -A 50 | \
  grep -E "path\(['\"]" | grep -oE "['\"][^'\"]+['\"]" | head -40

# ViewSet router registration
grep -rn "router\.register\|DefaultRouter\|SimpleRouter" . --include="*.py"
```

> All four detectors are heuristics. Always confirm the route count with the team or the
> framework's own introspection (e.g. FastAPI's `app.openapi()`, Express route list,
> DRF's `router.urls`) when available — that is authoritative, grep is not.

---

## Test generation matrices

### Auth test matrix

For every authenticated endpoint, generate:

| Test case | Expected status |
|-----------|-----------------|
| No Authorization header | 401 |
| Invalid token format | 401 |
| Valid token, wrong user role | 403 |
| Expired JWT token | 401 |
| Valid token, correct role | 2xx |
| Token from deleted user | 401 |

Note: invalid and expired tokens are **separate cases** — they behave differently in most
auth stacks, and expired-token handling is a notoriously common bug.

### Input validation matrix

For every POST/PUT/PATCH endpoint with a request body:

| Test case | Expected status |
|-----------|-----------------|
| Empty body `{}` | 400 or 422 |
| Missing required fields (one at a time) | 400 or 422 |
| Wrong type (string where int expected) | 400 or 422 |
| Boundary: value at min-1 | 400 or 422 |
| Boundary: value at min | 2xx |
| Boundary: value at max | 2xx |
| Boundary: value at max+1 | 400 or 422 |
| SQL injection in string field | 400 or 200 (sanitized) |
| XSS payload in string field | 400 or 200 (sanitized) |
| Null values for required fields | 400 or 422 |

### Error code matrix

Assert the codes each route can actually return: 400 / 401 / 403 / 404 / 409 / 422 / 429 /
500. If a route's handler cannot return 500 by design, do not fabricate a test for it —
derive the set from reading the handler (step 2), not from the generic list.

### Pagination matrix

First page, last page, page beyond total (expect empty array, not 404), empty result set,
negative/zero page, oversized page size (expect capping, not 200 with unbounded rows).

> **Seed enough rows or the cap test is vacuous.** The reference suite asserts
> `data.length <= 100` after requesting `pageSize=9999`, but only 15 rows were
> seeded — so the assertion passes no matter what the cap is, because 15 is always
> ≤ 100. To actually test that a cap is enforced, seed **more rows than the cap**
> (e.g. 101+ rows for a 100-row cap), or assert the server echoes the *effective*
> page size in the response body.

---

## Conflict resolutions (decision rules)

These are the conditional tensions inside the source material. Each side is
correct in a different situation — keep both and apply the rule.

### Rule 1 — In-process vs. live-server test runtime

| | In-process (Vitest + Supertest) | Live server (Pytest + httpx) |
|---|---|---|
| **Use when** | Node app; you want hermetic, port-free, fast-startup tests | Python/other app; you must observe real socket behavior, TLS, or proxy-added headers |
| **Cost** | Zero infra; `request(app)` never opens a port | Needs a server lifecycle fixture; slower |
| **Failure mode** | Bypasses the real network stack, so connection-level bugs hide | Startup ordering and teardown leaks cause flakiness |

Never mix both styles inside one suite — half in-process, half live-server makes
the suite order-dependent. Pick one per project.

### Rule 2 — 400 vs. 422 for validation failures

- **422** comes from framework-level validation that runs automatically (FastAPI +
  Pydantic, DRF serializers, Zod-safe-parse handlers).
- **400** comes from hand-written `if (!body.email) return res.status(400)` checks.
- **Rule:** read the handler and assert the code it actually emits. Where the
  behavior is unknown on first pass, assert membership
  (`expect([400, 422]).toContain(res.status)`) and tighten after observing the real
  response. Do not impose 422 on an app that returns 400.

### Rule 3 — Injection tests: rejection vs. sanitization

- Assert **400/422** when the endpoint validates and rejects hostile input.
- Assert **200 with escaped/sanitized output** when the endpoint accepts the string
  and neutralizes it on the way out.
- Both are correct designs. A test that demands 400 from a sanitizing API (or 200
  from a rejecting one) is a false failure, not a bug report.

### Rule 4 — Error paths first vs. happy path first

The source asserts "80% of bugs live in error paths" — that figure is **unverified**
(see the confidence table). But the underlying practice is sound: auth,
validation, and permission logic only diverges in the error branches.
**Rule:** write one happy-path test to confirm the endpoint works, then generate
the full error matrix before calling the route covered. Do not quote the 80%
number as a fact.

### File upload matrix

Valid file, no file attached, oversized file (413), wrong MIME type, empty 0-byte file,
and **MIME spoofing** — content magic bytes mismatching the declared extension (e.g. `MZ`
EXE header with a `.pdf` name). The spoofing case is the one most often missing from
hand-written suites.

### Rate limiting

Burst detection (hammer until 429), and assert the 429 response carries `Retry-After`.

---

## Output format

Per route group, emit one test file:

- **Node**: `tests/api/<group>.test.ts` — Vitest + Supertest, one `describe` block per
  endpoint, `beforeAll` for shared setup, `afterAll` for cleanup.
- **Python**: `tests/api/test_<group>.py` — Pytest + httpx, one `TestX` class per
  endpoint, fixtures for client/tokens.

Every generated file should open with a comment block listing: routes covered, total
case count, and any route where a case was skipped because the handler could not produce
that outcome.

Fully worked examples for both runtimes are in **`references/example-test-files.md`**
(Vitest auth/validation/pagination/upload suites; Pytest auth/validation/pagination/
rate-limit suites). Copy them as the starting skeleton.

---

## Common pitfalls

- **Testing only happy paths** — error paths carry the bugs; write those first.
- **Hardcoded test data IDs** — use factories/fixtures; IDs change between environments.
- **Shared state between tests** — always clean up in `afterEach`/`afterAll`.
- **Testing implementation, not behavior** — assert what the API returns, not how.
- **Missing boundary tests** — off-by-one errors are extremely common in pagination and limits.
- **Not testing token expiry** — expired tokens behave differently from invalid ones.
- **Ignoring Content-Type** — test that the API rejects wrong content types (XML when JSON expected).
- **Rate-limit tests run in parallel** — they pollute other suites; run them last/serially.

---

## Best practices

1. One describe block per endpoint — keeps failures isolated and readable.
2. Seed minimal data — create only what the test needs, never load the whole DB.
3. `beforeAll` for shared setup, `afterAll` for cleanup — not `beforeEach` for expensive ops.
4. Assert specific error messages/fields, not just status codes.
5. Test that sensitive fields (password, secret, token) are never present in responses.
6. For auth tests, always test the "missing header" case separately from "invalid token".
7. Add rate-limit tests last — they interfere with other suites if run in parallel.

---

## Confidence & unverified claims

| Claim | Status | Note |
|-------|--------|------|
| "80% of bugs live in error paths" | **Unverified** (carried over from source) | Plausible-sounding statistic with no source; treat as rhetoric, not fact. The actionable advice (write error-path tests early) stands on its own. |
| Route-detection grep commands | **Medium** | Verified as syntactically valid and consistent with each framework's conventions; but they are heuristics and will miss dynamically registered routes. Framework introspection is authoritative. |
| Expected status codes in matrices | **High** | Standard HTTP semantics; the 400-vs-422 split is deliberately left conditional because it depends on the framework's validation layer. |
| `datetime.utcnow()` in the Python example | **Fixed** | Deprecated in Python 3.12+; replaced with `datetime.now(timezone.utc)` in the copied reference (verified in `references/example-test-files.md`). |
| Route-map `sed '\U'` one-liner | **Fixed** | GNU-sed-only; emits `\U` literally on BSD/macOS and corrupts the route map. Replaced with a portable `tr` form. |
| `app/api/**` glob in grep commands | **Fixed** | Requires `shopt -s globstar`; silently collapses to a shallow glob when unset, producing a quietly wrong route inventory. Replaced with `find`. |
| Pagination cap assertion in the reference suite | **Documented weakness** | Asserts `data.length <= 100` with only 15 rows seeded, so it passes regardless of the cap. Left as-is in the reference (a faithful copy of a realistic suite) but flagged in the pagination matrix with the correct fix. |
| MIME-spoofing test outcome (400/415) | **Medium** | Depends on whether the server validates magic bytes at all. Many do not, in which case the upload succeeds and the assertion fails. Adjust to the real server behavior. |
| Framework coverage limited to 4 frameworks | **High (fact)** | Deliberate: the source covered only these. Documented above rather than hidden. |

**Overall confidence: high.** The matrices are standard testing practice and the examples
were checked for internal consistency. The only soft spot is the heuristic grep detection,
which is now explicitly labeled as such.
