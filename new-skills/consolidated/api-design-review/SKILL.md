---
name: api-design-review
description: "Reviews and scores REST API designs for conventions, consistency, security, and evolution safety. Use when designing a new REST API, reviewing an OpenAPI/Swagger spec, linting endpoint naming and status codes, detecting breaking changes between two spec versions, scoring API design quality (A-F), or hardening an existing API's error handling, pagination, auth, and rate limiting."
license: MIT
metadata:
  version: 2.0.0
  author: Alireza Rezvani (merged & corrected)
  category: engineering
  updated: 2026-09-17
  source_members:
    - api-design-reviewer (v1.0.0)
  aliases:
    - api-design-reviewer
---

# API Design Review

Comprehensive analysis and review of REST API designs: convention linting,
breaking-change detection between spec versions, and a multi-dimensional design
scorecard. Helps engineering teams build consistent, maintainable, and
well-designed APIs.

## When to Use

- "Review this API design" / "is this API well designed?"
- "Lint my OpenAPI spec" / "check my endpoint naming conventions"
- "Did this API change break anything?" / "compare two OpenAPI versions"
- "Score this API" / "what grade is my API?"
- Designing a new REST API and wanting the conventions decided up front
- Hardening error responses, pagination, auth, or rate limiting

**Trigger phrases:** API design, REST conventions, OpenAPI, Swagger, endpoint
naming, kebab-case, breaking change, API scorecard, API linting, versioning
strategy, pagination, idempotency, HATEOAS, rate limiting, backward
compatibility, API anti-patterns.

**Inputs:** an OpenAPI/Swagger JSON spec. All three tools consume JSON; YAML
specs must be converted first (e.g., with a YAML-to-JSON step).

## What the Three Tools Do (verified by running them)

| Tool | Purpose | Key flags |
|------|---------|-----------|
| `scripts/api_linter.py` | Convention compliance: naming, methods, status codes, error formats, docs completeness | `--format {text,json}`, `--raw-endpoints`, `--output` |
| `scripts/breaking_change_detector.py` | Diff two spec versions; classify every change as breaking / potentially breaking / non-breaking / enhancement; generate migration guidance | `--format {text,json}`, `--output`, `--exit-on-breaking` |
| `scripts/api_scorecard.py` | Multi-dimensional design quality scoring with an A-F grade | `--format {text,json}`, `--output`, `--min-grade {A,B,C,D,F}` |

**The linter score and the scorecard grade are different scales.** The same
spec can lint at 91/100 (conventions mostly fine) yet scorecard to an F (design
weaknesses across security, usability, performance). The linter measures
*hygiene*; the scorecard measures *design quality*. Report both, and never trend
one against the other.

Worked example: a minimal spec with 3 endpoints, a bearer scheme defined in
`components.securitySchemes`, minimal docs, and no pagination or caching linted
at **91.67** but scorecarded to **F (54.17)** — consistency B (80.95),
documentation D (61.67), security F (56.00), usability F (28.33), performance F
(14.00). Note especially the security F **despite a defined auth scheme**: a
scheme defined in `components` but not *applied* to operations does not score.

---

## Modes

### Mode 1 — Lint (source: api-design-reviewer, capability 1)

```bash
python3 scripts/api_linter.py openapi.json
python3 scripts/api_linter.py openapi.json --format json
python3 scripts/api_linter.py openapi.json --output lint-report.txt
```

**Without an OpenAPI spec** — lint a raw endpoint list:

```bash
python3 scripts/api_linter.py endpoints.json --raw-endpoints
```

where `endpoints.json` has the shape:

```json
{
  "endpoints": {
    "/api/v1/users": { "methods": ["GET", "POST"], "description": "..." },
    "/api/v1/users/{id}": { "methods": ["GET", "PUT", "DELETE"] }
  }
}
```

**JSON output shape:**

```json
{
  "summary": { "total_endpoints": 3, "endpoints_with_issues": 2,
               "total_issues": 11, "errors": 0, "warnings": 7, "info": 4,
               "score": 91.67 },
  "issues": [ { "severity": "warning", "category": "documentation",
                "message": "Missing recommended info field: description",
                "path": "/info/description", "suggestion": "..." } ]
}
```

**What it checks:** resource naming (kebab-case paths, camelCase fields), HTTP
method semantics, status-code appropriateness, error-format consistency, and
documentation completeness (missing descriptions, contact, license).

### Mode 2 — Breaking Change Detection (source: api-design-reviewer, capability 2)

```bash
python3 scripts/breaking_change_detector.py openapi-v1.json openapi-v2.json
python3 scripts/breaking_change_detector.py v1.json v2.json --format json
python3 scripts/breaking_change_detector.py v1.json v2.json --exit-on-breaking
```

`--exit-on-breaking` returns exit code 1 when breaking changes are found — use
it as a CI gate on PRs that modify the spec.

Every change is classified into one of four buckets:

| Bucket | Meaning |
|--------|---------|
| 🔴 Breaking | Clients will break — removed endpoints, removed/retyped fields, new required fields |
| 🟡 Potentially breaking | Depends on client behavior — changed status codes, loosened validation |
| 🟢 Non-breaking | Safe — added optional fields, added endpoints |
| ✨ Enhancement | New capability, no compatibility impact |

With severity critical / high / medium / low / info, plus per-finding impact and
migration guidance (e.g., "Clients using this endpoint will receive 404 errors —
consider alternative endpoints: /api/v1/user-profiles").

### Mode 3 — Score (source: api-design-reviewer, capability 3)

```bash
python3 scripts/api_scorecard.py openapi.json
python3 scripts/api_scorecard.py openapi.json --min-grade B    # CI gate
python3 scripts/api_scorecard.py openapi.json --format json
```

`--min-grade B` exits 1 if the grade is below the minimum — a design-quality CI
gate distinct from the breaking-change gate.

The five weighted dimensions (verified against the source):

| Dimension | Weight | What it assesses |
|-----------|--------|------------------|
| Consistency | 30% | Naming conventions, response patterns, structural consistency |
| Documentation | 20% | Completeness and clarity of descriptions, examples |
| Security | 20% | Auth schemes **and their application to operations**, headers |
| Usability | 15% | Discoverability, error quality, developer experience |
| Performance | 15% | Caching, pagination, field selection, compression, async patterns |

**JSON output shape:**

```json
{
  "overall": { "score": 54.17, "grade": "F", "totalEndpoints": 3 },
  "api_info": { "title": "...", "version": "...", "total_paths": 2,
                "openapi_version": "3.0.0" },
  "categories": {
    "consistency":     { "score": 80.95, "grade": "B", "weight": 30.0,
                         "weightedScore": 24.29, "issues": [],
                         "recommendations": ["..."] },
    "documentation":   { "...": "..." },
    "security":        { "...": "..." },
    "usability":       { "...": "..." },
    "performance":     { "...": "..." }
  },
  "topRecommendations": ["Consistency: ...", "..."]
}
```

---

## REST Design Rules (source: `references/rest_design_rules.md`)

### Resources, not actions

```
✅ GET /users          ❌ POST /getUsers
✅ POST /users         ❌ POST /createUser
✅ DELETE /users/123   ❌ GET /deleteUser/123
```

### Naming conventions — one rule, consistently applied

- **URL paths: kebab-case** — `/user-profiles`, `/order-items`,
  `/shipping-addresses`. Not `/userProfiles`, not `/user_profiles`.
- **JSON fields: camelCase** — `userId`, `firstName`, `isActive`. Choose one
  convention and enforce it everywhere; mixing snake_case, kebab-case,
  PascalCase, and UPPER_CASE in one response is the anti-pattern.

> The source was internally split on field casing ("camelCase for fields" in the
> main doc, "camelCase recommended" in the anti-patterns reference). They agree;
> this merge states it once. If your platform convention is snake_case (common
> in Python/Ruby ecosystems), that is defensible — the requirement is
> *consistency*, but then use snake_case everywhere, and say so in the API
> style guide.

### Collections and nesting

```
Collection:     /users
Individual:     /users/123
Sub-resource:   /users/123/orders
Action:         /users/123/activate (POST)
Filtering:      /users?status=active&role=admin
```

Use **plural nouns for collections**. Singular nouns are only for true
singletons (`/current-session`, `/user-profile` for "the one profile of the
authenticated user"). Avoid nesting beyond 3-4 levels — a deep path like
`/companies/123/departments/456/teams/789/members/012/tasks/345` should become
`/tasks/345?member=012&team=789`.

### HTTP method semantics

| Method | Safe | Idempotent | Purpose |
|--------|------|------------|---------|
| GET | Yes | Yes | Retrieve (cacheable; no request body) |
| POST | No | No | Create; non-idempotent operations |
| PUT | No | Yes | Replace the entire resource |
| PATCH | No | Not necessarily | Partial update |
| DELETE | No | Yes | Remove |

For idempotent creates or safe retries, use an idempotency key:

```
POST /api/v1/payments
Idempotency-Key: 123e4567-e89b-12d3-a456-426614174000
```

### Versioning strategies

| Strategy | Example | Trade-off |
|----------|---------|-----------|
| **URL versioning** (recommended default) | `/api/v1/users` | Explicit and easy to route; URL proliferation, caching complexity |
| Header versioning | `Accept: application/vnd.api+json;version=1` | Clean URLs; less visible, harder to test manually |
| Media type versioning | `Accept: application/vnd.myapi.v1+json` | RESTful, multiple representations; complex to implement |
| Query parameter | `/api/users?version=1` | Simple; not RESTful, can be ignored by clients |

Pick URL versioning unless you have a specific reason otherwise, and decide
before v1 ships.

### Pagination

Offset-based, cursor-based, and page-based are all valid; **cursor-based is
preferred for large or volatile collections** (stable under concurrent writes,
cheaper at deep offsets):

```json
{ "data": [...], "pagination": { "nextCursor": "eyJpZCI6MTIzfQ==", "hasMore": true } }
```

Never return an unpaginated list endpoint.

### Error responses

One standard envelope, always:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The request contains invalid parameters",
    "details": [ { "field": "email", "code": "INVALID_FORMAT",
                   "message": "Email address is not valid" } ],
    "requestId": "req-123456",
    "timestamp": "2024-02-16T13:00:00Z"
  }
}
```

Status codes: 400 bad request, 401 unauthenticated, 403 forbidden, 404 not
found, 409 conflict, 422 unprocessable entity (valid syntax, semantic failure),
429 rate limited, 500 server error.

### Rate limiting

```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1640995200
```

Return 429 with a `retryAfter` when exceeded.

### Backward compatibility

**Safe (no version bump):** adding optional request fields, adding response
fields, adding endpoints, making required fields optional, adding enum values
with graceful handling.

**Breaking (version bump required):** removing response fields, making optional
fields required, changing field types, removing endpoints, changing URL
structure, changing the error envelope.

### HATEOAS (optional maturity)

```json
{
  "id": "123", "name": "John Doe",
  "_links": {
    "self":      { "href": "/api/v1/users/123" },
    "orders":    { "href": "/api/v1/users/123/orders" },
    "deactivate": { "href": "/api/v1/users/123/deactivate", "method": "POST" }
  }
}
```

Include hypermedia links when clients navigate dynamically; it is a maturity
choice, not a requirement for a good API.

### Performance patterns

- Caching: `Cache-Control`, `ETag`, `Last-Modified`, conditional requests
- Field selection: `?fields=id,name,email`
- Compression (gzip), efficient pagination, partial updates via PATCH
- Avoid N+1 queries; batch operations; async processing for heavy work

### Security

HTTPS everywhere; validate all input and request sizes; parameterized queries;
least privilege with resource-based permissions; token expiration and refresh;
audit access patterns; never expose internal structure as the public API.

---

## Step-by-Step Procedure

1. **Locate the spec.** Confirm an OpenAPI/Swagger JSON file exists. If the spec
   is YAML, convert it to JSON first. If there is no spec at all, offer to
   review raw endpoints via `--raw-endpoints`, or to draft the spec from the
   routes.
2. **Lint (Mode 1).** Run `api_linter.py`. Fix errors first, then warnings. The
   lint score is your hygiene baseline.
3. **Score (Mode 3).** Run `api_scorecard.py`. Read the five category scores,
   not just the grade — the grade hides which dimension is failing. Weighted
   contributions tell you where a small improvement moves the overall score
   most (consistency at 30% has the most leverage).
4. **Interpret security carefully.** A defined `securitySchemes` entry that is
   not applied to operations still scores poorly. Check that auth is attached
   per-path/per-operation, not just declared.
5. **Check evolution (Mode 2).** If a previous spec version exists, run the
   breaking change detector. Treat any 🔴 critical finding as a gate: either
   fix the change or bump the version and write the migration guide.
6. **Apply the design rules above** for whatever the scorecard flagged —
   pagination, error envelope, versioning, naming.
7. **Report** (see the output format below).
8. **Prevent regression.** Add the CI gates below so the next spec change is
   checked automatically.

## CI/CD Integration

```yaml
- name: "api-linting"
  run: python scripts/api_linter.py api/openapi.json

- name: "breaking-change-detection"
  run: python scripts/breaking_change_detector.py api/openapi-v1.json api/openapi.json --exit-on-breaking

- name: "api-scorecard"
  run: python scripts/api_scorecard.py api/openapi.json --min-grade B
```

Pre-commit hook (note the script path — use the path relative to *your* repo,
e.g. `scripts/` if the skill is vendored there):

```bash
#!/bin/bash
python scripts/api_linter.py api/openapi.json
if [ $? -ne 0 ]; then
  echo "API linting failed. Please fix the issues before committing."
  exit 1
fi
```

## Output Format

1. **Summary** — spec name/version, endpoint count, and the three headline
   numbers: lint score, scorecard grade, breaking-change count
2. **Lint findings** — table: severity | category | path | issue | suggestion
3. **Scorecard breakdown** — dimension | score | grade | weight | weighted
   contribution, with the per-dimension recommendations
4. **Breaking changes** (if compared) — bucket, severity, change, impact, and
   the migration guidance, with an explicit verdict: safe to ship / needs
   version bump / needs client migration
5. **Prioritized recommendations** — ordered by (weighted impact on score ×
   severity), each with the concrete change
6. **Design rules violated** — name the anti-pattern from
   `references/api_antipatterns.md` for each recurring issue

## Common Anti-Patterns (source: `references/api_antipatterns.md`)

1. **Verb-based URLs (the RPC trap)** — `/getUsers`, `/createUser`. Use
   resources + HTTP methods.
2. **Inconsistent naming conventions** — mixing cases in one response.
3. **Over-nesting** — deep hierarchies beyond 3-4 levels.
4. **Ignoring HTTP status codes** — returning 200 with an error body.
5. **Poor error messages** — "Something went wrong" is not actionable.
6. **Missing pagination** on list endpoints.
7. **No versioning strategy** — plan for evolution from day one.
8. **Exposing internal structure** — design for external consumption, not
   internal convenience.
9. **Missing rate limiting** — protect the API from abuse and overload.
10. **Inadequate testing** — including error cases and edge conditions.

## References

| Reference | Contents |
|-----------|----------|
| [rest_design_rules.md](references/rest_design_rules.md) | Full REST rule set: naming, methods, nesting, versioning, pagination, errors, auth, caching |
| [api_antipatterns.md](references/api_antipatterns.md) | The 10 anti-patterns with bad/good examples and solutions |

## Related Skills

- `api-test-suite-builder` — build contract and functional test suites for the
  API this skill reviews
- `security-pen-testing` — offensive testing of the API's auth and input
  validation layers
- `code-reviewer` — include design-rule checks in code review
- `senior-architect` — architecture-level review this skill does not cover

## Confidence & Unverified Claims

**High confidence:** the REST design rules, anti-patterns, compatibility rules,
and convention guidance are standard industry practice and internally
consistent across the source documents. All three tool CLIs, their JSON output
shapes, the scorecard weights (30/20/20/15/15), the `--exit-on-breaking` and
`--min-grade` gate behavior, and the "defined-but-unapplied security scheme
scores poorly" behavior were **verified by running the tools** on a real spec.

**Corrections made in this merge:**
- **Frontmatter rebuilt.** The source had `description: "API Design Reviewer"`
  — no trigger phrases, no version, no metadata. A skill with that description
  is effectively undiscoverable; the new frontmatter names the concrete jobs.
- **Script documentation was incomplete.** The source listed only the script
  names and a single example each; `--format`, `--output`, `--raw-endpoints`,
  `--exit-on-breaking`, and `--min-grade` were all undocumented, including the
  two that make CI gates possible. All now documented with verified shapes.
- **Pre-commit hook path fixed.** The source hard-coded
  `engineering/api-design-reviewer/scripts/api_linter.py`, a path that only
  works in one specific repo layout; it now says to use the path relative to
  your repo.
- **Field-casing guidance reconciled.** The main doc and the anti-patterns
  reference stated the field-casing rule differently (one prescriptive, one
  "recommended"); merged into a single rule with the honest caveat that
  consistency is the real requirement and snake_case is defensible if that is
  your platform convention.
- **Singleton/plural naming clarified.** The source's "singular nouns for
  single resources" rule could be misread as contradicting "plural for
  collections"; it now explicitly applies only to true singletons.

**Low confidence / unverified:**
- **The scorecard's category weights (30/20/20/15/15) are the tool's fixed
  defaults, not an industry standard.** They are a defensible opinion
  (consistency and documentation weighted heavily), but if your organization
  cares more about security, a 20% ceiling on security will under-represent it.
  Report the weights alongside the grade so readers can challenge them.
- **Score thresholds and letter-grade boundaries are internal to the tool**, not
  calibrated against any external benchmark. An "F" is a signal to investigate,
  not a certification of bad design — and a "B" is not a certification of good
  design. Two of the five dimensions (usability, performance) are inferred from
  the spec, not measured against real traffic; real usability comes from
  developer feedback and real performance from production metrics.
- **HATEOAS is presented as optional**, which reflects mainstream practice; a
  strict REST purist would disagree. That is a deliberate, defensible call, not
  an oversight.
- **The tools consume JSON only.** A YAML OpenAPI spec requires conversion
  first — easy to forget, and the failure mode is a confusing parse error rather
  than a clear message.
