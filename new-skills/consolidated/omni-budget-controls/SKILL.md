---
name: omni-budget-controls
description: "Cost and usage controls for a self-hosted OmniRoute instance (the `omniroute` router on port 20128). Use whenever spend, quotas, or usage data on the router itself is the topic. Triggers: 'set a budget on OmniRoute', 'how much have I spent through the router', 'my OmniRoute costs are too high', 'cap spend per API key', 'token quota', 'rate limit a key', 'spend spike', 'why did cost jump', 'show me the call logs', 'which model is burning my budget', 'export usage logs', 'budget exceeded', 'degrade instead of failing when the limit is hit', 'how much quota do I have left', 'provider quota reset'. NOT for the `omniroute` CLI flag reference (use omni-cli). NOT for application-layer cost engineering such as designing model routing, prompt caching in your own code, semantic caches, or per-endpoint max_tokens (use llm-cost-optimization). NOT for per-key scopes, rotation, or expiration (use omni-api-keys)."
version: 1.0.0
metadata:
  merged_from_family: omni-budget-controls
  domain: devtools / LLM gateway cost controls
  members_read: 2
  members:
    - omni-budget
    - omni-usage-logs
  siblings_checked:
    - omni-cli          # merged; owns the `omniroute` CLI command/flag reference
    - llm-cost-optimization  # merged; owns provider-agnostic application-layer cost engineering
  referenced_non_member: omni-resilience   # source of the only curated budget-guard payload in the corpus
  verified_against: "no live instance reachable; all endpoint claims unverified — see Confidence"
---

# omni-budget-controls — cost, quota, and usage-log controls for OmniRoute

Merged from 2 members. Both members (`omni-budget`, `omni-usage-logs`) are auto-generated REST endpoint stubs from `src/lib/agentSkills/generator.ts`: they list routes and curl skeletons, and defer all payload schemas to `GET /api/openapi/spec` or `docs/openapi.yaml`. Neither contains curated workflow content.

So this skill does not try to be a second command reference. It owns what the stubs cannot convey: **what each control means, which one to reach for, how to size it, and how to read the usage data** — the decision logic. The single piece of curated content anywhere near this family is the budget-guard block migrated into `omni-resilience`; it is used here with credit and flagged as possibly stale.

---

## What this skill owns — and where the boundaries are

| You need to… | Use this skill | Otherwise hand off to |
|---|---|---|
| Understand what a budget / quota / rate-limit / budget-guard *is* on OmniRoute and which to pick | **here** | — |
| Read spend, token usage, and per-call logs off the router | **here** | — |
| Decide the enforcement action (degrade vs block vs alert) | **here** | — |
| Size a budget from historical usage | **here** | — |
| Run the exact `omniroute cost` / `usage` / `pricing` CLI commands and their flags | omni-cli (Mode 10) | — |
| Design model routing, prompt caching, semantic caching, per-endpoint `max_tokens` in *your own application* | llm-cost-optimization | — |
| Per-key spend ceilings (`--max-cost`), model allowlists, key scopes, rotation, expiration | omni-api-keys (CLI: omni-cli Mode 04) | — |
| Circuit breakers, cooldowns, lockouts, p50/p95/p99 latency | omni-resilience (CLI: omni-cli Mode 11) | — |
| Whether a cost number is *correct* (pricing table drift) | omni-cli Mode 10 — `pricing diff` | — |

The two boundaries that matter most:

1. **vs `omni-cli`:** that skill owns the CLI flag surface (verified against `omniroute@3.8.50` on the npm registry). This skill owns concepts and decisions. Every REST read below has a CLI equivalent — prefer the CLI when the `omniroute` binary is installed (`omniroute cost`, `omniroute usage`, `omniroute usage budget`); use the REST paths here when you are scripting from a machine without the CLI, or when a route has no CLI wrapper. No command syntax below contradicts omni-cli; where the two skills overlap, omni-cli's flag list is authoritative.
2. **vs `llm-cost-optimization`:** that skill's invariant is *"never change a prompt, model, or cache setting before per-request cost telemetry exists."* On OmniRoute that telemetry **already exists** — the call-log store is the per-request record it asks for. So the two skills compose rather than compete: this skill's Mode 1 is the cheap way to satisfy that skill's measure-gate, and that skill's techniques are what you reach for once the router's own controls are set and spend is still too high.

---

## When to use

- Spend through the router exists and nobody can say which provider, model, connection, or key drives it.
- Costs are known and rising, and the fix should be a **control** (a cap, a quota, a degradation rule) rather than an architecture change.
- You want to bound a specific risk: a runaway agent loop, a shared key, a free-tier user, an overnight batch job.
- A budget is already tripping and you need to diagnose it (is it real spend, a pricing-table error, or a quota reset timing problem?).
- You need per-call evidence — tokens, cost, status, latency — for one request or for an export.
- You are onboarding a new team/key and want to give it a ceiling before it can spend anything.

## When NOT to use

| Situation | Redirect to |
|---|---|
| The `omniroute` CLI is installed and you just need the exact flags for a cost/usage command | `omni-cli` (Mode 10) |
| Spend is high because every request hits one model, or prompts are huge, or outputs are unbounded | `llm-cost-optimization` — those are application-layer fixes the router cannot make for you |
| You need per-**key** ceilings, scopes, expiration, or rotation | `omni-api-keys` / omni-cli Mode 04 |
| A provider is erroring, not overspending — breakers, cooldowns, lockouts | `omni-resilience` / omni-cli Mode 11 |
| Cost numbers look simply wrong | `omni-cli` Mode 10 → `pricing diff --model <m>`; a stale local pricing table inflates reported spend without any real usage change |
| The router is not `omniroute`, or nothing is listening on port 20128 | confirm with `omniroute --version` / `omniroute doctor` (omni-cli) first |

---

## Prerequisites and connection

OmniRoute must be running locally (default `http://localhost:20128`). Two values drive every call:

```bash
export OMNIROUTE_BASE_URL="http://localhost:20128"   # plain HTTP by default — see R1
export OMNIROUTE_API_KEY="sk-..."                    # Dashboard → API Manager
export OMNIROUTE_TOKEN="$OMNIROUTE_API_KEY"          # alias: the member examples read $OMNIROUTE_TOKEN
```

Auth: a valid Bearer token or session cookie. Obtain one via `POST /api/auth/login`, or set `REQUIRE_API_KEY=false` for local development. A management-scoped key may be required for write routes.

Every example below uses `curl`. When the `omniroute` binary is present, the CLI equivalents in omni-cli Mode 10 are preferred for interactive use because they render tables and handle auth.

---

## The endpoint inventory (as the members document them)

### From `omni-budget` — limits, quotas, rate-limit policy

| Method | Path | Purpose |
|---|---|---|
| `GET`  | `/api/rate-limit` | Read the rate-limit configuration |
| `POST` | `/api/rate-limit` | Update the rate-limit configuration |

### From `omni-usage-logs` — usage data and the usage budget

| Method | Path | Purpose |
|---|---|---|
| `GET`  | `/api/usage/analytics` | Usage analytics (aggregates) |
| `GET`  | `/api/usage/call-logs` | Call logs (per-call records) |
| `GET`  | `/api/usage/call-logs/{id}` | One call log by id |
| `GET`  | `/api/usage/{connectionId}` | Usage for one connection |
| `GET`  | `/api/usage/history` | Usage history (time series) |
| `GET`  | `/api/usage/logs` | Usage logs |
| `GET`  | `/api/usage/proxy-logs` | Proxy logs |
| `GET`  | `/api/usage/request-logs` | Request logs |
| `GET`  | `/api/usage/budget` | Current budget limits and consumption |
| `POST` | `/api/usage/budget` | Set or update budget limits |

**Query/filter parameters are not documented by either member.** `omni-usage-logs`'s description promises filtering "by provider, model, time range, status, and cost" plus export, but shows no parameters. See [R6](#r6---the-promised-filters-have-no-documented-parameters) before writing any `?provider=…` by hand.

### From `omni-resilience` (curated block, not a member) — the session spend guard

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/budget/guard` | Session spending limit with an enforcement action |

Payload as documented there:

```json
{
  "limitUsd": 5.00,
  "action": "degrade",
  "degradeTo": "openai/gpt-4o-mini"
}
```

`action` values: `degrade` (switch to `degradeTo` when the limit is hit), `block` (return `429`), `alert` (continue, add an `X-Budget-Warning` header). Related error: `429 budget_exceeded`.

This is the only real payload in the corpus for a spending limit — and it sits inside a `<!-- Migrated from skills/omniroute-monitoring/SKILL.md -->` block, so it may lag the current API. **Verify against `GET /api/openapi/spec` before relying on it.** See [R3](#r3---three-different-spending-limit-surfaces).

---

## Concepts — the four control primitives

These are the decision objects. Getting the primitive wrong is the most common failure in this family: people set a *budget* when the problem is *call volume*, or a *rate limit* when the problem is *unit cost*.

| Primitive | What it bounds | Failure it prevents | Scope | Choose it when… |
|---|---|---|---|---|
| **Rate-limit policy** (`/api/rate-limit`) | Requests per unit of time | Runaway call volume — agent loops, retry storms, a misconfigured client hammering one key | Per key or global | The risk is *how many calls*, not how much each costs |
| **Usage budget** (`/api/usage/budget`) | Spend or tokens accumulated over a period | A day/week/month of accumulated spend silently exceeding what you meant to allow | Period-based | The risk is *accumulated* spend; you want a ceiling that resets on a calendar |
| **Budget guard** (`/api/budget/guard`) | Spend within a session, with an *action* | A hard wall that breaks the user experience | Session | You need **graceful degradation**, not a wall — keep serving, just cheaper |
| **Per-key cost ceiling + model allowlist** (`keys policy` — see omni-cli Mode 04 / omni-api-keys) | What one key may ever spend, and which models it may call | One key or one tenant blowing up the whole instance | Per key | The risk is a *specific* key, team, or tenant |

Two distinctions that resolve most "which control?" questions:

- **Quota ≠ budget.** A *quota* is provider-side: the provider's own token/request allowance for your account, resetting on the provider's clock (`omniroute usage quota --provider <id> --check` reports used/total and `resetAt`). A *budget* is router-side: a limit *you* set on spend through OmniRoute. **If you are burning budget because a provider quota reset is far away, the right move is to route to another provider, not to raise the budget.** Check `resetAt` before adjusting anything.
- **A cap is not a control strategy.** A cap converts overspend into errors. Only the budget guard's `degrade` action converts overspend into *cheaper successful requests*. If the thing being capped is user-facing and you cannot afford to fail it, you want `degrade`.

---

## Modes

Classify the mode from what the user has already said. Pull answers from the conversation; do not ask for what you already have.

| Mode | When | First deliverable |
|---|---|---|
| **1. Baseline & attribution** | Spend exists, breakdown unknown | A grouped spend report + the top 2-3 drivers |
| **2. Enforce a limit** | A risk is named and needs a ceiling | The chosen primitive, the enforcement action, and a sized limit |
| **3. Investigate one call / export** | Evidence needed for a specific request, or an export | The call record, or an exported log slice |
| **4. Recover from a tripped control** | `429 budget_exceeded`, a blocked key, or spend that won't stop | Diagnosis + the right release action |

---

### Mode 1 — Baseline & attribution

Instrumentation already exists; you are reading it. Do not change any control in this mode.

1. **Read the current state first**, before touching anything: `GET /api/usage/budget` (limits + consumption), `GET /api/usage/analytics` (aggregates), `GET /api/usage/history` (trend).
2. **Group by each dimension in turn** — provider, model, connection, API key, time — and rank. Use `jq`; table output is for humans only. Attribution answers come from `call-logs` (one row per call, with tokens and cost), aggregates come from `analytics`/`history`. See [R4](#r4---five-overlapping-log-endpoints) for which store to query.
3. **Find the 20% driving 80%.** Usually 2-3 models or connections dominate. Target those; ignore the long tail until it ranks.
4. **Check quota timing** for the top providers (`omniroute usage quota --provider <id> --json`, or `omniroute quota --provider <id> --json`). Note `resetAt` — a provider near its quota with a distant reset is a routing problem, not a budget problem.
5. **Validate the prices before believing the totals.** `omniroute pricing diff --model <m>` compares the local pricing table against the synced one. A stale local table produces a convincing, wrong spend number.
6. **Report the baseline** in the [output format](#output-format) and name the top 2-3 drivers with their evidence.

**The honest limit:** the router attributes by provider / model / connection / key. It cannot attribute by *feature* or *user intent* unless the calling application tags requests. If the question is "which of my product's features drives this spend" and nothing tags requests, Mode 1 cannot answer it — hand off to `llm-cost-optimization` Mode 1, whose per-request logging schema adds `feature`/`endpoint` and `user_segment` fields. Say this plainly rather than guessing.

---

### Mode 2 — Enforce a limit

1. **Name the risk precisely.** "Too much spend" is not a risk; "this key's agent loop can make unbounded calls overnight" is. The risk determines the primitive (table above).
2. **Choose the enforcement action** — this is a product decision, not a technical one:

   | Situation | Action | Why |
   |---|---|---|
   | User-facing traffic; a cheaper model is adequate and latency must not break | `degrade` | Keeps the request succeeding at lower cost; the only non-failing option |
   | Correctness requires the chosen model — downgrading would produce *wrong* answers; or compliance requires a hard stop | `block` | A cheap model answering wrongly is worse than a clear failure |
   | Baseline is still unknown; you are learning what normal looks like | `alert` | Observes without disrupting; converts into `degrade`/`block` once the pattern is stable |
   | The risk is one specific key or tenant, not the instance | per-key `--max-cost` + allowed-models (omni-api-keys / omni-cli Mode 04) | Scopes the blast radius; never cap the whole instance for one key's problem |

3. **Size the limit from data, never from intuition.**
   - Take a representative window from `usage history` (not a spike day, not a holiday).
   - Daily expected = p50 daily spend; **do not set the cap below p95** — a cap below normal p95 trips on ordinary traffic and reads as a bug.
   - Multiply by the period length, then add headroom (soft alert at ~80% of the cap, hard cap at 100% — the 80/100 split is the pattern `llm-cost-optimization` uses for budget envelopes; it is consistent here).
   - Round; a limit of 4.97 reads as guessed, 5.00 reads as intentional.
4. **Verify the payload shape** against `GET /api/openapi/spec` before the first write — the members document no request bodies (`-d '{}'` placeholders only). See [R3](#r3---three-different-spending-limit-surfaces) and [R6](#r6---the-promised-filters-have-no-documented-parameters).
5. **Apply the change**, scoped as narrowly as possible (one key or one connection, not the instance, unless the instance really is the risk).
6. **Verify** by re-reading `GET /api/usage/budget` and confirming the new limit and consumption appear.
7. **Set the alerting**, not just the cap. A cap that nobody watches fails silently on the day it matters. If `alert` is available, wire it even when the primary action is `degrade` or `block`.

**Anti-pattern:** applying a global instance cap to solve a per-key problem. It punishes every other consumer and does not fix the key. Reach for the per-key ceiling instead.

---

### Mode 3 — Investigate one call / export

- **One call:** `GET /api/usage/call-logs/{id}`. This is the per-request record — the object that satisfies "per-request cost telemetry."
- **A slice:** `GET /api/usage/call-logs`, filtered client-side with `jq` when server-side filter params are unknown ([R6](#r6---the-promised-filters-have-no-documented-parameters)). Example — the most expensive calls in the fetched window:

  ```bash
  curl -s "$OMNIROUTE_BASE_URL/api/usage/call-logs" \
    -H "Authorization: Bearer $OMNIROUTE_API_KEY" \
    | jq '[.[] ] | sort_by(.cost // .costUsd // 0) | reverse | .[0:10]
         | .[] | {id, provider, model, status, cost: (.cost // .costUsd), latencyMs}'
  ```

  Field names above are guesses with fallbacks, not verified schema. Confirm the real names from the OpenAPI spec or one returned record, then drop the `//` fallbacks.
- **A connection:** `GET /api/usage/{connectionId}` — use this when the question is about one wired-up provider connection, not the instance.
- **Export:** `omniroute usage logs --export <path>` / `audit export <file> --format <f>` (omni-cli Mode 12) is the supported export path; the members promise export but expose no parameters for it.

---

### Mode 4 — Recover from a tripped control

| Symptom | Meaning | Action |
|---|---|---|
| `429 budget_exceeded` | A budget guard `block` fired | Confirm it is the guard (`GET /api/usage/budget`); raise the limit, wait for reset, or switch the action to `degrade` |
| Requests silently getting slower / answers from a different model | A `degrade` action fired — this is *by design*, not a bug | Do not "fix" it by removing the guard; either raise the limit or accept the tier shift |
| `X-Budget-Warning` header on responses | An `alert` action fired | Treat as the signal to re-size the budget |
| Spend keeps climbing after a cap is set | The cap is on the wrong scope, or the traffic is on a route the cap does not cover | Re-baseline (Mode 1); check whether the traffic moved to a different key/connection |
| Totals look impossible | Local pricing table is stale | `omniroute pricing diff`, then `pricing sync --provider <p> --force` |
| A key is blocked but its traffic continues | The blocked key was rotated/replaced rather than fixed | `omniroute keys list` (omni-cli Mode 04) — find the active key actually carrying the traffic |

**Release discipline:** raising a limit is a valid response only after you know *why* it was hit. Re-baseline first; a limit raised blind is the original problem with a bigger number.

---

## Conflict resolutions

Each resolution is a decision rule. Apply it when the sources disagree.

### R1 — `https://` vs `http://` on localhost:20128
**Sources:** both members (every example uses `https://localhost:20128`) vs `omni-cli` (default `http://localhost:20128`; TLS only when the server is started with `--tls-cert` / `--tls-key`) and `omni-resilience`'s curated block (`$OMNIROUTE_URL`, plain http).

- *H1 (TLS is on by default):* refuted — no member documents a default TLS configuration, and `omni-cli`'s curated `cli-serve` states the plain-HTTP default explicitly.
- *H2 (the generator hardcodes https):* supported — both members are emitted by the same generator pass, so the scheme is a template artifact, not a fact about the server.

**Rule (confidence: medium-high):** use **`http://`** against a default local instance. The members' `https://localhost:20128` examples will fail with a connection/TLS error against a default install; substitute `http://`. Use `https://` only when you know the server was started with the TLS flags.

### R2 — three environment-variable conventions for the same two values
**Sources:** `omni-budget` / `omni-usage-logs` (`$OMNIROUTE_TOKEN`) vs `omni-cli` (`OMNIROUTE_BASE_URL` + `OMNIROUTE_API_KEY`, read by every CLI command) vs `omni-resilience`'s curated block (`$OMNIROUTE_URL` + `$OMNIROUTE_KEY`).

**Rule (confidence: medium):** the canonical pair is **`OMNIROUTE_BASE_URL` + `OMNIROUTE_API_KEY`** — chosen because the `omniroute` CLI itself reads those two (verified in `omni-cli` against the npm package), so a shell that works for CLI and REST alike uses them. Treat `OMNIROUTE_TOKEN`, `OMNIROUTE_URL`, and `OMNIROUTE_KEY` as aliases for the same values and export them alongside (`export OMNIROUTE_TOKEN="$OMNIROUTE_API_KEY"`) when copy-pasting an example from the older stubs.

### R3 — three different "spending limit" surfaces
**Sources:** `omni-budget` (`/api/rate-limit`, and a description claiming "spending limits, token quotas, and rate-limit policies per API key or globally") vs `omni-usage-logs` (`GET/POST /api/usage/budget`) vs `omni-resilience`'s curated block (`POST /api/budget/guard` with `limitUsd` / `action` / `degradeTo`).

- *H1 (three duplicates of one feature across versions):* refuted — all three paths come from the same generator/spec pass, and their verbs and payloads differ structurally.
- *H2 (three distinct layers):* supported — a rate-limit policy caps *call rate*, a usage budget caps *accumulated spend over a period*, and a budget guard caps *session spend and decides what happens at the limit*. Different risks, different objects.
- *H3 (one is the CLI surface of another):* refuted — all three are REST paths; the CLI equivalents are `omniroute usage set` and friends (omni-cli Mode 10).
- *H4 (`/api/budget/guard` is legacy):* partially supported — it arrives inside a `Migrated from skills/omniroute-monitoring` block, so it may predate the current API.

**Rule (confidence: medium):** they are three layers, not three competing implementations — keep all three with an explicit split:
- **Use `/api/rate-limit` when** the risk is request *volume* (agent loops, retry storms, a hammering client).
- **Use `/api/usage/budget` when** the risk is accumulated spend or tokens over a calendar period.
- **Use `/api/budget/guard` when** you need the limit to *do something other than fail* — `degrade` to a cheaper model, or `alert` without disrupting.
Because `/api/budget/guard` is migrated content, **confirm it still exists in `GET /api/openapi/spec` before the first use**, and fall back to the CLI (`omniroute usage set <amount> --scope <s> --period <p>`, omni-cli Mode 10) if it does not.

### R4 — five overlapping log endpoints
**Sources:** `omni-usage-logs` exposes `/api/usage/logs`, `/api/usage/call-logs`, `/api/usage/request-logs`, `/api/usage/proxy-logs`, and `/api/usage/history` with **no semantics and no distinguishing parameters**.

- *H1 (aliases of one store):* possible, unfalsifiable from the stubs.
- *H2 (distinct capture layers):* plausible by name — `call-logs` = one row per LLM call with tokens and cost; `request-logs` = raw HTTP through the proxy; `proxy-logs` = routing decisions, retries, latency; `history` = time-series aggregates; `logs` = generic. *Plausible is not verified.*
- *H3 (the generator emitted every route group without semantics):* supported by the `<!-- generated by … -->` header on both members.

**Rule (confidence: LOW — this is a triage rule, not a claim about implementation):** pick the store by the question, and resolve ambiguity against the spec:
- **Attribution of tokens/cost → `call-logs`** (it is the only one with a `{id}` detail route, which marks it as the per-record store — the strongest signal available).
- **Aggregates and trends → `analytics` / `history`.**
- **One connection → `/api/usage/{connectionId}`.**
- **A specific failing/misrouted request → `request-logs` / `proxy-logs`.**
- **Ambiguous → `GET /api/openapi/spec`, compare response schemas, pick the store whose schema has the fields you need.** This is the only universally correct resolver, since the members give nothing to verify against. Never assert a semantic distinction the members do not state.

### R5 — per-key spending limits: claimed here, owned elsewhere
**Sources:** `omni-budget`'s description claims "spending limits … per API key or globally," but its own endpoints are only `/api/rate-limit`. `omni-api-keys` (not a member) and omni-cli Mode 04 document the real per-key controls: `keys policy set <id> --rate-limit <n> --max-cost <n> --allowed-models <list>`.

**Rule (confidence: medium):** split by scope. **Instance-level and period-level budgets and rate-limit policies live here;** **per-key spend ceilings, model allowlists, scopes, expiration, and rotation live with the key surface** (`omni-api-keys` / omni-cli Mode 04). If the user asks for "a per-key spending limit," that is the key-policy command, not `/api/rate-limit` — route there rather than improvising a key-scoped body for the routes in this family.

### R6 — the promised filters have no documented parameters
**Sources:** `omni-usage-logs`'s description promises filtering "by provider, model, time range, status, and cost" and export, but every example is a parameterless `GET`, and both members defer all schemas to `GET /api/openapi/spec` / `docs/openapi.yaml`.

**Rule (confidence: high — this is a fact about the files):** **do not invent query parameters.** Discover them from the OpenAPI spec (or `omniroute usage logs --help`, which enumerates real flags such as `--since`, `--search`, `--limit`, `--follow`), and when no server-side filter exists, filter client-side with `jq` after fetching. Any `?provider=…` written from memory here would be a guess.

### R7 — "measure first" vs. "act now"
**Sources:** `llm-cost-optimization` forbids any change before per-request cost telemetry exists; a user in this family wants a budget set *now*.

**Rule (confidence: high):** the invariant is already satisfied — OmniRoute's `call-logs` **are** per-request cost telemetry (provider, model, tokens, cost, status, latency per call). So the router-side path is: read the baseline (Mode 1), *then* set the control (Mode 2). If the question the user actually wants answered needs *feature-level* attribution, the router cannot supply it and the invariant is not satisfiable here — hand off to `llm-cost-optimization` Mode 1 for app-side instrumentation.

### R8 — degrade before block, alert before either
**Sources:** `omni-resilience`'s curated guard lists `degrade` / `block` / `alert` with no ordering; `llm-cost-optimization` prescribes a graceful-degradation ladder (smaller model → cached response → queue) and hard limits plus soft alerts at 80%.

**Rule (confidence: medium-high):** adopt the ladder ordering as the default: **`alert` while the baseline is unknown → `degrade` when the traffic is user-facing and a cheaper model is adequate → `block` only when correctness or compliance requires a hard stop.** Never default to `block` for user-facing traffic; a degraded answer beats a failed one, and a failed one beats a silently wrong one. This is consistent with, not contradicted by, both siblings.

---

## Step-by-step procedure

A runbook that works for any task in this family.

1. **Confirm the router is up and is OmniRoute.** `omniroute --version` and `omniroute doctor --json` (omni-cli); if the binary is absent, `curl "$OMNIROUTE_BASE_URL/api/health"` and confirm `{"ok":true}`.
2. **Confirm auth.** Export `OMNIROUTE_BASE_URL` + `OMNIROUTE_API_KEY`. A `401` means a wrong, missing, or expired key — a management-scoped key may be required for write routes.
3. **Confirm the scheme.** `http://` unless TLS was explicitly enabled ([R1](#r1---https-vs-http-on-localhost20128)). A TLS error on a default install is this mistake, not a server problem.
4. **Read before you write.** `GET /api/usage/budget`, `/api/usage/analytics`, `/api/usage/history`, with `jq`. Never set a limit without a baseline ([R7](#r7---measure-first-vs-act-now)).
5. **Validate the numbers.** `omniroute pricing diff --model <m>` before believing any total — a stale pricing table manufactures fake spend.
6. **Check quota timing** for the top providers (`usage quota --check`). A provider near quota with a distant `resetAt` is a routing problem, not a budget problem.
7. **Diagnose, if this is a recovery.** Which scope is actually carrying the traffic? Confirm with `keys list` that the key you think is blocked is the one in use.
8. **Discover the real schema** for anything you intend to write or filter: `GET /api/openapi/spec` ([R3](#r3---three-different-spending-limit-surfaces), [R6](#r6---the-promised-filters-have-no-documented-parameters)).
9. **Choose the primitive and the action** from the concept tables, sized from the baseline, scoped as narrowly as the risk allows.
10. **Apply, then verify** by re-reading the step-4 reads and diffing.
11. **Wire the alerting.** A control nobody watches is a control that fails silently.
12. **Report** in the output format below, with confidence tags on every number.

### Failure ladder

| Symptom | First action | Then |
|---|---|---|
| `000` / connection refused on every curl | scheme or port: try `http://` (R1) | `omniroute doctor --json` (omni-cli) |
| `401 Unauthorized` | verify `OMNIROUTE_API_KEY` | `keys list` — is the key active and unexpired? |
| `404` on `/api/budget/guard` | migrated route may be gone (R3) | fall back to `omniroute usage set --scope --period` |
| `429 budget_exceeded` | `GET /api/usage/budget` | Mode 4 — re-baseline before raising anything |
| Totals look impossible | `pricing diff` | `pricing sync --force`, then re-read |
| Empty logs / no rows | wrong store (R4), or the window is empty | check `usage history` for any traffic at all |
| Cap trips on normal traffic | limit sized below p95 | re-baseline and raise to a p95-derived value |
| Spend continues after a block | traffic moved to another key | `keys list` + re-baseline per key |
| Any unknown filter/flag | `GET /api/openapi/spec` or `omniroute usage --help` | never guess a parameter (R6) |

---

## Output format

When this skill drives a task, report in this shape (deliberately the same shape as `omni-cli`, so reports from either skill compose):

```text
STATUS: ok | degraded | failed
CHECKS: <what was verified, each with its evidence — e.g. "budget read: $3.12 of $10.00, 31%">
DRIVERS: <top 2-3 spend drivers, each with its number and the store it came from>
CHANGED: <idempotent list of what was modified: scope, primitive, action, limit>
NEXT:    <one recommended action, or "none">
```

Tag every number: **measured** (read from the router just now), **estimated** (derived from a window), or **assumed**. Report the *actual* delta after a change, not the projected one — the same standard `llm-cost-optimization` applies.

For machine-readable handoff, pull JSON and project the fields that matter:

```bash
curl -s "$OMNIROUTE_BASE_URL/api/usage/budget" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" | jq '{limit, spent, percent: ((.spent // 0) / (.limit // 1) * 100 | floor)}'
```

---

## Bundled scripts

Copied into this skill so it is self-contained. POSIX-ish shell (`sh`, no bashisms); need `curl` and `jq` (`budget-guard.sh` also needs `awk`). Export `OMNIROUTE_BASE_URL` and `OMNIROUTE_API_KEY` first.

| Script | Purpose | Source |
|---|---|---|
| `scripts/usage-baseline.sh` | Read budget status + analytics + call-logs and emit the baseline report block, with the expensive calls ranked. Read-only; exits non-zero if the budget read itself fails, so it is safe to chain on. | synthesized from the `omni-usage-logs` route list |
| `scripts/budget-guard.sh` | Recommend a `limitUsd` from history, then (with `--apply`) POST the budget guard. Dry-run by default; with `--apply` it checks the HTTP status and exits 4 if the guard was rejected, because a cost control that "succeeded" silently is worse than none. | guard payload from the curated block in `omni-resilience`; sizing logic from Mode 2 |

Both scripts degrade explicitly when a field name is not what the server returns, instead of printing a wrong number, and both cap every request with `--max-time 30` so an unresponsive router cannot hang a report.

---

## Confidence and unverified claims

**No live OmniRoute instance was reachable while merging** (nothing listens on port 20128 here), so **not one endpoint, field name, or payload in this family could be executed or observed.** Everything below is reasoning about files, not testing of software.

One narrow exception, stated precisely: the two bundled scripts were exercised end-to-end against a local mock server (with a literal-matching `jq` stand-in), so their *shell plumbing* is verified — temp-file handling, HTTP-status separation, option validation, dry-run vs. apply, the arithmetic in the sizing step, and the not-applied exit code. The *API contract* those scripts depend on was not verified, because there was nothing real to verify it against.

**High confidence** (facts about the files, or consistent with a verified sibling):

- The route inventory is exactly what the two members document — transcribed, not inferred.
- Neither member documents request bodies or query parameters; both defer to `GET /api/openapi/spec` / `docs/openapi.yaml`. This is why R6 forbids guessing parameters.
- R1 (`http://` by default) follows `omni-cli`'s verified default; the members' `https://` examples are generator output.
- R7 (the router's call-logs satisfy the measure-first invariant) — internally consistent across this family and `llm-cost-optimization`.

**Medium confidence** (internally coherent, consistent with siblings, untested):

- R2's canonical env-var pair — chosen because the `omniroute` CLI reads it, not because the REST layer was observed rejecting the alternatives.
- R3's three-layer split — the strongest available reading, but the real distinction between `/api/rate-limit`, `/api/usage/budget`, and `/api/budget/guard` can only be confirmed from the spec.
- R5's scope split (instance budgets here vs. per-key ceilings on the key surface) — the per-key `--max-cost` flag is documented in `omni-api-keys` and omni-cli Mode 04, not in this family.
- R8's action ordering — adopted from `llm-cost-optimization`'s degradation ladder; a validated pattern from a sibling is preferred over inventing one here.
- The 80% soft-alert / 100% hard-cap split and the "size from p50, never below p95" sizing rule — standard budgeting practice, consistent with the sibling, not derived from OmniRoute's own docs.

**Low confidence / unverified — do not state as fact:**

- **R4's per-endpoint semantics** (`call-logs` = per-call attribution, etc.). This is a triage rule built on naming and the presence of an `{id}` detail route. Treat as a hypothesis; resolve against the OpenAPI spec.
- **The `/api/budget/guard` payload and its three actions** (`limitUsd` / `action` / `degradeTo`, `degrade`|`block`|`alert`, `429 budget_exceeded`, `X-Budget-Warning`). Sourced from a migrated curated block that may predate the current API. Verify before use.
- **All field names in the jq examples** (`cost`, `costUsd`, `spent`, `limit`, `latencyMs`). They carry `//` fallbacks precisely because they are unverified; replace them with the server's real names after one successful read.
- **Available filter and export parameters**, and the valid `--scope` / `--period` values for `omniroute usage set` — not enumerated by any member; discover via `GET /api/openapi/spec` or `omniroute usage --help`.
- **Which routes require a management-scoped key.** The members say any valid Bearer token suffices, but `omni-cli` Mode 18 documents management-scoped auth for adjacent management endpoints; assume a write route may need it and confirm empirically.
- **Current prices, model names, and quota windows.** This is a control skill, not a catalog snapshot. Always re-query (`pricing diff`, `usage quota --check`) rather than trusting any figure written here.

---

## Dropped content, and why

- **The duplicated auth boilerplate** ("All requests require a valid Bearer token or session cookie…") repeated verbatim in both members — consolidated once into Prerequisites.
- **The `Payloads` deferral paragraphs** ("See the full OpenAPI specification at `GET /api/openapi/spec`…") in both members — replaced by the concrete rule R6, which says *why* you must go there and *forbids guessing* in the meantime.
- **The empty `-d '{}'` POST examples** for `/api/rate-limit` and `/api/usage/budget` — an empty object teaches nothing and tempts copy-paste of a body that does not exist. Replaced by the OpenAPI-verification step in the procedure. The one real payload in the corpus (`/api/budget/guard`) is kept, with credit and a staleness flag.
- **The generator header comment** (`<!-- generated by src/lib/agentSkills/generator.ts; manual edits will be overwritten -->`) — provenance metadata, not operational content; its implication (these are stubs, not curated workflows) is stated in the intro instead.
- **The `https://localhost:20128` scheme** in every member example — superseded by R1; `http://` is used throughout.
- **External skill cross-links** to `https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/skills/…` — the merged skill is self-contained by requirement, and those URLs point at files this consolidation replaces.
