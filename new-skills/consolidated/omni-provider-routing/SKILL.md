---
name: omni-provider-routing
description: Wire providers into OmniRoute and decide how traffic routes between them — provider connections and multi-account nodes, outbound proxies, routing combos with 14 strategies, model-level fallback chains, and dry-run simulation. Use whenever the question is "which provider should this go to, what happens when it fails, and how do I configure that" rather than "which model should I pick".
version: 1.0.0
metadata:
  merged_from_family: omni-provider-routing
  domain: devtools / LLM gateway configuration
  members_read: 4
  members_present: 3
  members:
    - omni-providers
    - omni-proxies
    - omni-combos-routing
  member_missing: omni-routing
  member_missing_note: "Listed in the family but absent on disk. Its curated content was already migrated into omni-combos-routing (which carries the marker 'Migrated from skills/omniroute-routing/SKILL.md'), so nothing was lost — see R1."
  sibling_skills:
    - omni-cli
    - omni-inference-api
  boundary: "This skill owns provider/proxy/routing CONFIGURATION and DECISION logic over REST. The omni-cli sibling owns the `omniroute` CLI command surface; the omni-inference-api sibling owns model/inference/A2A/MCP concepts and the 'which combo should I use' recommendation surfaces. No contradictions between the three."
---

# omni-provider-routing — providers, proxies, combos and fallback, consolidated

Merged from 4 members (3 present on disk). Only one member — `omni-combos-routing` — carries human-authored curated content; `omni-providers` is a generated endpoint list with a small curated extension, and `omni-proxies` is a **stub with no endpoints mapped at all**. Where generated stubs and curated content disagree, **curated content wins** and the disagreement is recorded in [Conflict resolutions](#conflict-resolutions).

This skill is the *configuration and decision layer* for "where does this request go and what if that fails". It deliberately does not duplicate two siblings:

- **`omni-cli`** is authoritative for the `omniroute` CLI command surface (`providers`, `nodes`, `combo`, `suggest`, `resilience`, …). Where this skill needs a CLI equivalent it names it and links to the sibling's mode number rather than restating flags.
- **`omni-inference-api`** is authoritative for model/inference concepts and for the three *recommendation surfaces* (A2A `smart-routing`, the MCP routing tools, `omniroute combo suggest`). Asking "which combo fits this task?" is answered there; *building and tuning* the combo is answered here.

---

## When to use

Use this skill when the user needs to:

- **Onboard a provider** — add an API-key or OAuth connection, validate credentials without spending tokens, or bulk-import Antigravity (`agy`) token files.
- **Scale one provider** — attach a second account/key to an existing connection as a *node* for round-robin or failover within a single provider.
- **Route egress** — send upstream provider traffic through an HTTP/HTTPS/SOCKS proxy, globally or per-provider, and decide whether the answer is a proxy or a node.
- **Build a routing combo** — a named group of provider/model targets behind one model id, with a strategy: `priority`, `weighted`, `round-robin`, `fill-first`, `least-used`, `cost-optimized`, `auto`, `random`, `strict-random`, `p2c`, `reset-aware`, `lkgp`, `context-optimized`, `context-relay`.
- **Choose a strategy** — given cost, latency, quota, context-length and failover requirements, pick one of the 14 rather than defaulting to `auto`.
- **Register model-level failover** — a fallback chain so that calling a plain model id still fails over to ordered alternates.
- **Test routing without paying** — dry-run a routing decision, batch-test every connection, and read the health matrix before blaming a provider.
- **Observe routing** — per-provider metrics (request counts, error rates, p50/p99 latency, token usage) and per-combo metrics to justify a config change.

**Do not use** for: installing or operating the server (`omni-cli` Modes 01–02); the `omniroute` CLI flag reference (`omni-cli` Modes 03–05 and 11); discovering models or alias resolution (`omni-inference-api` Mode 01); sending a completion (`omni-inference-api` Mode 02); asking an engine to *recommend* a combo (`omni-inference-api` Mode 09); cost budgets and pricing (`omni-cli` Mode 10); exposing OmniRoute itself to the internet via a tunnel (`omni-tunnels` — tunnels are inbound, proxies are outbound, see [Mode 03](#mode-03--outbound-proxies-for-upstream-traffic)).

---

## Prerequisites and connection

Two values drive every REST call in this family. Members name them inconsistently — [R2](#r2--three-names-for-the-same-two-values) reconciles.

```bash
export OMNIROUTE_URL="http://localhost:20128"
export OMNIROUTE_KEY="sk-..."
```

| Value     | REST (this skill)                          | `omniroute` CLI (sibling)               |
| --------- | ------------------------------------------ | --------------------------------------- |
| Base URL  | `OMNIROUTE_URL`                            | `OMNIROUTE_BASE_URL` or `--base-url`    |
| API key   | `OMNIROUTE_KEY` (sent as `Authorization: Bearer …`) | `OMNIROUTE_API_KEY` or `--api-key` |

Base URL is **`http://`**, not `https://` — see [R3](#r3--http-vs-https-on-localhost20128).

**Auth alternatives** (all members): a Bearer token, a dashboard session cookie obtained via `POST /api/auth/login`, or `REQUIRE_API_KEY=false` for local development.

**Schemas:** request/response bodies for every endpoint below are defined in the OpenAPI spec at `GET /api/openapi/spec` (or `docs/openapi.yaml`). Where a member showed only a placeholder body (`-d '{}'`), this skill says so instead of inventing a payload. Every endpoint in this family sits under the `/api` management plane — there is no `/api/v1` vs `/v1` ambiguity here, unlike the inference sibling's R1, which concerns the inference endpoints only.

**One probe before you trust any path.** Management endpoints are documented by generated stubs derived from the route registry, but the curated sections add endpoints the generator never saw (`/api/providers/{id}/refresh`, `/api/provider-metrics`, `/api/providers/health-matrix`). Confirm before relying:

```bash
curl -s -o /dev/null -w "%{http_code}\n" "$OMNIROUTE_URL/api/providers" \
  -H "Authorization: Bearer $OMNIROUTE_KEY"     # expect 200, not 401/404
```

---

## The four routing units — read this first

Every mode below is one of these four units. Most routing problems are a *pick the right unit* problem, not a config problem.

| Unit | What it is | Answers the question | Configured via |
| --- | --- | --- | --- |
| **Connection** | One credential for one provider | "Can I call provider X at all?" | `POST /api/providers` |
| **Node** | A second credential attached to an existing connection | "Provider X rate-limits me per account — how do I get more headroom?" | `POST /api/provider-nodes` |
| **Combo** | A named group of provider/model targets with a strategy, called by one model id | "How do I spread load, chase cost, or fail over *across* providers behind one name?" | `POST /api/combos` |
| **Fallback chain** | An ordered alternates list keyed by *model*, applying when you call that model id directly | "I call `claude-opus-4-7` by name — if its provider is down, try these in order" | `POST /api/fallback/chains` |

**The decision rule:** *combo* hides multi-provider routing behind an alias you choose; *fallback chain* keeps a model's own name and adds ordered backups; *node* adds capacity inside one provider; *proxy* changes the network path, never the credential. If the caller already addresses a model id you do not control, a fallback chain is the only unit that applies.

---

## Modes / frameworks

Each mode is credited to its source member. Endpoints appear in the canonical form decided by [R2](#r2--three-names-for-the-same-two-values) and [R4](#r4--generated-vs-curated-endpoint-sets-in-one-member).

### Mode 01 — Provider connections: add, test, refresh
*Credited to: `omni-providers` (generated list + curated extension).*

```bash
# What is configured right now
curl "$OMNIROUTE_URL/api/providers" -H "Authorization: Bearer $OMNIROUTE_KEY"

# Client-side view (what the dashboard sees, no upstream calls)
curl "$OMNIROUTE_URL/api/providers/client" -H "Authorization: Bearer $OMNIROUTE_KEY"

# Create a connection — payload per OpenAPI spec, member showed only '{}'
curl -X POST "$OMNIROUTE_URL/api/providers" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{}'

# Structural validation, no upstream HTTP at all — use before spending tokens
curl -X POST "$OMNIROUTE_URL/api/providers/validate" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{}'

# Real connectivity test against one connection
curl -X POST "$OMNIROUTE_URL/api/providers/{id}/test" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{}'

# Every active connection at once
curl -X POST "$OMNIROUTE_URL/api/providers/test-batch" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{}'

# Rotate / refresh OAuth tokens or re-validate credentials, without deleting the connection
curl -X POST "$OMNIROUTE_URL/api/providers/{id}/refresh" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{}'

curl -X PATCH "$OMNIROUTE_URL/api/providers/{id}" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" -d '{}'
curl -X DELETE "$OMNIROUTE_URL/api/providers/{id}" -H "Authorization: Bearer $OMNIROUTE_KEY"
```

**`refresh` vs `rotate` — different operations** ([R6](#r6--refresh-vs-rotate-vs-oauth-refresh)): REST `POST /api/providers/{id}/refresh` renews *that connection's* OAuth token or re-validates its credentials. The CLI `omniroute providers rotate <id>` swaps an *API key*; `omniroute oauth refresh` force-refreshes *all* OAuth tokens. Match the verb to the credential kind.

**Antigravity (`agy`) bulk import** — four endpoints, one workflow:

```bash
# Extract .json token files from an uploaded ZIP, then bulk-import (up to 50)
curl -X POST "$OMNIROUTE_URL/api/providers/agy-auth/zip-extract" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" -d '{}'
curl -X POST "$OMNIROUTE_URL/api/providers/agy-auth/import-bulk" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" -d '{}'
curl -X POST "$OMNIROUTE_URL/api/providers/agy-auth/import" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" -d '{}'
# Auto-detect the local agy login from disk — the zero-argument path
curl -X POST "$OMNIROUTE_URL/api/providers/agy-auth/apply-local" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" -d '{}'
```

Order matters: `zip-extract` → `import-bulk`. For a single machine's own login, `apply-local` short-circuits both.

### Mode 02 — Provider nodes: capacity inside one provider
*Credited to: `omni-providers` (generated list); concept wording from the `omni-cli` sibling Mode 03.*

A node is a second key/account attached to an existing connection. Nodes exist so one logical provider can round-robin or fail over between accounts.

```bash
curl "$OMNIROUTE_URL/api/provider-nodes" -H "Authorization: Bearer $OMNIROUTE_KEY"
curl -X POST "$OMNIROUTE_URL/api/provider-nodes" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" -d '{}'
curl -X POST "$OMNIROUTE_URL/api/provider-nodes/validate" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" -d '{}'
curl -X PATCH  "$OMNIROUTE_URL/api/provider-nodes/{id}" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" -d '{}'
curl -X DELETE "$OMNIROUTE_URL/api/provider-nodes/{id}" -H "Authorization: Bearer $OMNIROUTE_KEY"
```

**Use a node when** the limit is per-account (rate limits, quotas, a free tier you have several of). **Do not use a node when** the limit is per-IP or per-network — that is a proxy, see [Mode 03](#mode-03--outbound-proxies-for-upstream-traffic). Adding a node to work around a per-IP block just gets both accounts blocked.

CLI equivalent: `omniroute nodes add <provider> --api-key <key>` (`omni-cli` Mode 03).

**Which models does a provider actually expose?**

```bash
curl "$OMNIROUTE_URL/api/provider-models" -H "Authorization: Bearer $OMNIROUTE_KEY"
curl "$OMNIROUTE_URL/api/providers/{id}/models" -H "Authorization: Bearer $OMNIROUTE_KEY"
```

Use `/api/providers/{id}/models` when you already know the connection and want only its catalog; use `/api/provider-models` when you are auditing the whole fleet for a capability.

### Mode 03 — Outbound proxies for upstream traffic
*Credited to: `omni-proxies` (stub).*

> **Honest state of this mode.** `omni-proxies` is a generated stub: its overview promises per-provider and global proxy rules, connectivity tests and proxy rotation, but its Endpoints section reads *"_No endpoints mapped for this area yet."_ — there is no REST surface to document and none is invented here. What this mode supplies is the **decision logic** plus how to find the live surface on your install. Everything here is low confidence until you confirm it against your own server.

**The decision logic (this is the valuable part):**

| Question | Answer | Reasoning |
| --- | --- | --- |
| Is the provider unreachable, or is it *blocking you*? | Test raw connectivity first | A 401 is a credential problem, a network problem is a proxy problem. Conflating them wastes an hour. |
| Is the limit per-account or per-IP? | per-account → **node** (Mode 02); per-IP → **proxy rotation** | Nodes change the credential; proxies change the network path. They are not interchangeable. |
| Corporate egress / geo-restricted provider | **Global** proxy | Every upstream must leave through the same egress, so configure once at the global level. |
| One provider needs a proxy, the rest must not | **Per-provider** proxy | A global proxy applied to a provider that cannot reach it breaks every other call. |
| Non-HTTP upstream, or a proxy that only speaks SOCKS | **SOCKS5** | HTTP(S) proxies tunnel TLS via `CONNECT`; if the upstream is not HTTP(S), `CONNECT` does not apply. |
| Audit / tap all upstream traffic | **Global** proxy | Centralising egress is the only way to observe it uniformly. |

**Rotation vs. nodes vs. fallback** — three different failure modes:

- **Proxy rotation** hides one credential behind many egress IPs. Buys you nothing if the provider rate-limits per-account.
- **Nodes** hide many credentials behind one provider. Buys you nothing if the provider rate-limits per-IP.
- **A combo / fallback chain** moves the request to a *different provider* when one fails. Proxies and nodes cannot do this.

**Finding the real proxy surface on your install**, in order:

1. Check the OpenAPI spec — it is generated from the route registry, so it is truer than this skill:
   ```bash
   curl "$OMNIROUTE_URL/api/openapi/spec" -H "Authorization: Bearer $OMNIROUTE_KEY" \
     | jq '[.paths | keys[] | select(test("proxy"; "i"))]'
   ```
2. Inspect the connection and node payloads for proxy fields — proxy config may be a property of a connection rather than its own endpoint:
   ```bash
   curl "$OMNIROUTE_URL/api/providers/{id}" -H "Authorization: Bearer $OMNIROUTE_KEY" | jq
   ```
3. Fall back to the CLI (`omni-cli` Mode 03–04) or the dashboard's provider settings.

**Boundary:** `omni-tunnels` (inbound — ngrok/Cloudflare, exposing OmniRoute to the internet) is the mirror image of this mode (outbound — OmniRoute reaching providers). Do not route an inbound exposure question here.

### Mode 04 — Combos: one model id, many targets, one strategy
*Credited to: `omni-combos-routing` (generated list + curated section migrated from `omniroute-routing`).*

A combo is a named group of providers/models with a routing strategy. The caller uses a single model id like `my-combo`; OmniRoute distributes, fails over and load-balances.

```bash
# List — response carries id, name, strategy, enabled, per-target stats
curl "$OMNIROUTE_URL/api/combos" -H "Authorization: Bearer $OMNIROUTE_KEY"

curl -X POST "$OMNIROUTE_URL/api/combos" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{
    "name": "my-combo",
    "strategy": "priority",
    "targets": [
      { "provider": "anthropic", "model": "claude-opus-4-7", "weight": 1 },
      { "provider": "openai",    "model": "gpt-4o",          "weight": 1 }
    ]
  }'

curl -X PATCH  "$OMNIROUTE_URL/api/combos/{id}" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" -d '{}'
curl -X DELETE "$OMNIROUTE_URL/api/combos/{id}" -H "Authorization: Bearer $OMNIROUTE_KEY"

# Activate / deactivate — note the curated section's path, see R4
curl -X PUT "$OMNIROUTE_URL/api/combos/{id}/toggle" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -d '{ "enabled": true }'
```

**The 14 strategies** (identical inventory in the `omni-cli` sibling — two independent members agree):

| Strategy | Semantics |
| --- | --- |
| `priority` | Always use `targets[0]`; fall back on error |
| `weighted` | Distribute by weight percentage |
| `round-robin` | Rotate targets in order |
| `fill-first` | Fill target[0]'s quota before spilling to the next |
| `least-used` | Route to the target with fewest active requests |
| `cost-optimized` | Pick the cheapest target for the token estimate |
| `auto` | Multi-factor scoring: cost + latency + quota + circuit state |
| `random` | Uniform random selection |
| `strict-random` | Random without repeating until all targets used |
| `p2c` | Power-of-2-choices: sample 2, pick the better |
| `reset-aware` | Prefer targets near their quota reset time |
| `lkgp` | Last-known-good-provider sticky routing |
| `context-optimized` | Pick the best model for the context length |
| `context-relay` | Chain models for very long contexts |

**Auto-combo** is the strategy the curated member recommends for production — it scores every candidate on each request rather than on a fixed rule:

```bash
curl -X POST "$OMNIROUTE_URL/api/combos" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{
    "name": "prod-auto",
    "strategy": "auto",
    "targets": [
      { "provider": "anthropic", "model": "claude-sonnet-4-6" },
      { "provider": "openai",    "model": "gpt-4o-mini" },
      { "provider": "google",    "model": "gemini-2.0-flash" }
    ]
  }'
```

Then call it as a model id — the routing is invisible to the caller:

```bash
curl -X POST "$OMNIROUTE_URL/v1/chat/completions" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{ "model": "prod-auto", "messages": [{ "role": "user", "content": "Hello" }] }'
```

> **Model ids in these examples are shapes, not recommendations.** Both members wrote specific ids (`claude-opus-4-7`, `gpt-4o`, `gemini-2.0-flash`) as illustrations. Re-query `/api/provider-models` before copying any of them.

**Errors the curated member documents:**

- `404 combo not found` → check the `id` from `GET /api/combos`
- `400 invalid strategy` → use one of the 14 above
- `409 name conflict` → combo name already exists

### Mode 05 — Which strategy? A decision table
*Credited to: synthesis across `omni-combos-routing` (curated strategy table) and `omni-providers` (the metrics auto-combo consumes).*

The default reflex is `auto`. It is often right and sometimes exactly wrong. Pick by the requirement that is actually load-bearing:

| Load-bearing requirement | Strategy | Why this one | Do **not** use when |
| --- | --- | --- | --- |
| Cost above all, traffic is predictable | `cost-optimized` | Picks cheapest for the token estimate, deterministically | Latency or quota limits matter — it will cheerfully pick a saturated cheap target |
| Mixed production workload, want it handled | `auto` | Scores cost + latency + quota + circuit state per request | You need to *explain* each decision to an auditor — `priority` is auditable, `auto` is not |
| Strict preference, regulated or pinned model | `priority` | Always `targets[0]`, falls back on error — behaviour is one sentence | You need load distribution — `priority` will starve every target but the first |
| Even spread across equal accounts | `round-robin` | Rotates in order, no weighting | Targets differ in capacity — use `weighted` |
| Targets differ in capacity or budget share | `weighted` | Distributes by weight percentage | Weights are stale — re-check after any quota change |
| Quota-limited free / subscription tiers | `fill-first` | Fills target[0]'s quota before spilling | Combined with `lkgp` — the two fight over target selection |
| Same, but you want to burn the reset window | `reset-aware` | Prefers targets near quota reset | Targets have no meaningful quota clock |
| Many concurrent requests, hot load | `least-used` | Fewest active requests | Targets have very different speeds — slow targets accumulate queue, use `p2c` |
| Same, but targets are heterogeneous | `p2c` | Samples 2, picks the better — cheaper than scanning all | Target count is 2 (degenerate) or you need determinism |
| Sticky sessions, prompt-cache locality | `lkgp` | Last-known-good-provider sticky | Failover speed matters more than locality |
| A/B test or canary across targets | `random` / `strict-random` | Uniform random; `strict-random` guarantees full coverage | You need reproducible per-request routing |
| Very long contexts | `context-optimized` | Picks the best model for the context length | Contexts are uniformly short |
| Contexts exceeding any single model's window | `context-relay` | Chains models for very long contexts | You need one round-trip — relay adds hops |

**Two cross-cutting rules:**

1. **Failover is not a strategy, it is a property of all of them.** Every strategy in the table falls back on error; a strategy choice is about *distribution among healthy targets*, not about rescue. If your real problem is "provider X is down", the answer is a combo with a `priority` order or a fallback chain — not a cleverer distribution strategy.
2. **`auto` consumes metrics.** Auto-combo scoring reads the provider metrics surface in [Mode 08](#mode-08--observe-what-routing-actually-did). If metrics are absent or stale for a provider, `auto` is scoring on noise — prefer an explicit strategy until the metrics exist.

To ask an engine for a recommendation instead of choosing yourself, use the surfaces in `omni-inference-api` Mode 09 (A2A `smart-routing`, the MCP routing tools, or `omniroute combo suggest --task "…" --explain --switch`). This skill configures the answer; that one asks for it.

### Mode 06 — Fallback chains: failover without an alias
*Credited to: `omni-combos-routing` (generated list).*

A fallback chain is registered **for a model**, so it applies when you call that model id directly rather than through a combo alias.

```bash
curl "$OMNIROUTE_URL/api/fallback/chains" -H "Authorization: Bearer $OMNIROUTE_KEY"
curl -X POST "$OMNIROUTE_URL/api/fallback/chains" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" -d '{}'
curl -X DELETE "$OMNIROUTE_URL/api/fallback/chains" -H "Authorization: Bearer $OMNIROUTE_KEY"
```

> All three bodies are `'{}`' in the member — the payloads were never documented. **Look them up in `GET /api/openapi/spec` before calling.** This is the least-documented surface in the family.

**Combo vs. fallback chain — the decision rule** ([R7](#r7--combo-vs-fallback-chain-overlapping-failover-surfaces)):

- **You control the model id the caller uses** → use a **combo**. You get an alias, a strategy, per-target metrics, and a dry run.
- **You do not control the model id** (a client sends `claude-opus-4-7` verbatim, or a tooling integration addresses models by name) → use a **fallback chain**. It is the only unit that intercepts a bare model id.
- **Both** is valid and often correct: a chain as the safety net for direct model calls, a combo as the preferred path.

### Mode 07 — Test routing without paying for it
*Credited to: `omni-combos-routing` (curated) + `omni-providers` (test surfaces).*

Three levels of "does this work", cheapest first:

```bash
# 1. Structural — no upstream HTTP at all
curl -X POST "$OMNIROUTE_URL/api/providers/validate" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" -d '{}'

# 2. Real connectivity, one connection / every connection
curl -X POST "$OMNIROUTE_URL/api/providers/{id}/test" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" -d '{}'
curl -X POST "$OMNIROUTE_URL/api/providers/test-batch" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" -d '{}'

# 3. Dry-run the routing decision itself — no API call is made
curl -X POST "$OMNIROUTE_URL/api/routing/simulate" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{ "comboId": "{id}", "messages": [{ "role": "user", "content": "test" }] }'
```

`/api/routing/simulate` **returns which provider would be selected and why**. It is the single most useful endpoint in this family for debugging a routing complaint, because it answers the question without spending a token or disturbing state. Use it before changing any config — the majority of "routing is wrong" reports are routing working as configured.

**Also available as MCP tools** (if OmniRoute is your MCP server) — inventory unverified, see [R8](#r8--mcp-tool-inventory):

```
omniroute_list_combos              omniroute_switch_combo
omniroute_set_routing_strategy     omniroute_simulate_route
omniroute_best_combo_for_task
```

`omni-inference-api` Mode 07 is authoritative for the MCP tool surface as a whole; the list above is what this family's curated member documented.

### Mode 08 — Observe what routing actually did
*Credited to: `omni-providers` (curated extension).*

Metrics are what justifies a change to Modes 01–06. Without them, `auto` vs. `cost-optimized` is a guess.

```bash
# Per-combo: p50/p95/p99 latency, success rate, cost, per-target breakdown
curl "$OMNIROUTE_URL/api/combos/{id}/metrics" -H "Authorization: Bearer $OMNIROUTE_KEY"

# Per-provider aggregate
curl "$OMNIROUTE_URL/api/provider-metrics" -H "Authorization: Bearer $OMNIROUTE_KEY"
```

Example `provider-metrics` response shape:

```json
{
  "providers": [
    {
      "id": "my-openai",
      "requestCount": 1240,
      "errorRate": 0.02,
      "p50LatencyMs": 340,
      "p99LatencyMs": 1200,
      "tokensIn": 500000,
      "tokensOut": 250000
    }
  ]
}
```

**Health matrix** — the debugging view, for when routing is misbehaving:

```bash
curl "$OMNIROUTE_URL/api/providers/health-matrix" -H "Authorization: Bearer $OMNIROUTE_KEY"
```

It returns per-connection status, **circuit-breaker state and cooldown expiry**. Read it before you delete or recreate a connection: an open breaker on an otherwise-valid credential is not a credential problem, and recreating the connection will not close the breaker. To reset a stuck breaker or expired cooldown, use the CLI (`omni-cli` Mode 11: `omniroute resilience reset --connection-id <id> --all-cooldowns --yes`) — this skill does not own that surface.

**Metric-driven loop:** read `health-matrix` → read `combos/{id}/metrics` → if p99 is dominated by one target, reorder `priority` targets or drop the target → dry-run with `/api/routing/simulate` → observe again. Never change routing config without a before-metric.

---

## Conflict resolutions

Each resolution is a decision rule. Apply it when the sources disagree.

### R1 — The `omni-routing` member does not exist
**Sources:** the family roster lists four members; `/root/.claude/skills/omni-routing/` is absent.

- **H1 (never created):** *Weakened.* The curated block inside `omni-combos-routing` opens with `<!-- Migrated from skills/omniroute-routing/SKILL.md (preserved curated content) -->` — a migration marker names a source that existed.
- **H2 (deleted after migration):** *Supported.* The migration marker plus the absence of any second routing skill in the catalogue (only `omni-combos-routing` carries routing content) is consistent with a completed migration. Nothing in the family references `omni-routing` by name.
- **H3 (renamed to `omni-combos-routing`):** *Plausible and immaterial* — the curated routing content demonstrably survives either way.

**Rule (confidence: high):** treat `omni-combos-routing` as the sole carrier of routing content. Nothing was lost; the merge proceeded on three members, not four. Recorded as a family-roster discrepancy rather than a content gap.

### R2 — Three names for the same two values
**Sources:** `omni-providers` generated stubs use `$OMNIROUTE_TOKEN`; `omni-combos-routing` curated uses `$OMNIROUTE_URL` + `$OMNIROUTE_KEY`; the `omni-cli` sibling uses `OMNIROUTE_BASE_URL` + `OMNIROUTE_API_KEY`.

- **H1 (`OMNIROUTE_TOKEN` is a generator placeholder):** *Supported.* It appears only in generated blocks, never in curated ones, and is used exactly where a Bearer header is needed.
- **H2 (it is a real third variable):** *Unsupported* — no curated member references it.
- **H3 (per-surface tokens):** *Unsupported* — nothing distinguishes its use from the ordinary key.

**Rule (confidence: medium-high, inherited from `omni-inference-api` R2):** use **`OMNIROUTE_URL` + `OMNIROUTE_KEY`** for every REST call in this family; treat `OMNIROUTE_TOKEN` as a placeholder for `OMNIROUTE_KEY`. If you mix REST with CLI work, export all three names pointing at the same two values. Every example in this skill already uses the canonical pair.

### R3 — `http` vs `https` on `localhost:20128`
**Sources:** `omni-providers` writes `https://localhost:20128` in every example; `omni-combos-routing` writes `$OMNIROUTE_URL` with no scheme.

- **H1 (http is the default):** *Supported* by the `omni-cli` sibling's `cli-serve` explicit default and by the absence of any default TLS configuration in the family; *contradicted* by `omni-providers`' examples.
- **H2 (https is the default):** *Supported* by `omni-providers`' examples being uniform; *contradicted* by the sibling that actually documents the server's default.
- **H3 (both, via TLS termination):** *Plausible but immaterial* — probing settles it in one request.

**Rule (confidence: medium, inherited from `omni-cli` R2 / `omni-inference-api` R3):** assume **`http://`** on localhost, since the member documenting the server's own default says so and `omni-providers`' examples are generator output. Verify in one request and move on — do not file an issue over this.

### R4 — Generated vs curated endpoint sets in one member
**Sources:** `omni-combos-routing`'s generated list vs its curated block disagree on three surfaces:

| Surface | Generated | Curated |
| --- | --- | --- |
| Combo metrics | `GET /api/combos/metrics` (no id) | `GET /api/combos/{id}/metrics` |
| Testing | `POST /api/combos/test` ("Test a combo configuration") | `POST /api/routing/simulate` (dry run with messages) |
| Toggle | *absent* | `PUT /api/combos/{id}/toggle` |

- **H1 (duplicates of the same endpoint):** *Refuted.* The paths differ structurally, and the descriptions differ in kind — a metrics aggregate vs. a per-combo record, a config test vs. a routing dry run.
- **H2 (distinct endpoints, complementary):** *Supported.* `/api/combos/metrics` reads as fleet-wide, `/api/combos/{id}/metrics` as per-combo; `/api/combos/test` validates a configuration while `/api/routing/simulate` answers "what would be picked and why".
- **H3 (one set is stale):** *Unfalsifiable* without a running server.

**Rule (confidence: medium):** keep **all of them**, and use each for its own job:

- Fleet-wide combo metrics → `GET /api/combos/metrics`. One combo → `GET /api/combos/{id}/metrics`.
- Validate a combo configuration you have not saved → `POST /api/combos/test`. Dry-run routing *as the engine would decide it*, with messages → `POST /api/routing/simulate`.
- Enable/disable a saved combo → `PUT /api/combos/{id}/toggle` (curated-only path — probe before relying on it).

This is an asset, not a conflict: the two testing endpoints cover different moments in the lifecycle, and only `simulate` explains its own choice.

### R5 — Curated-only endpoints in `omni-providers`
**Sources:** `POST /api/providers/{id}/refresh`, `GET /api/provider-metrics`, `GET /api/providers/health-matrix` appear only inside `omni-providers`' `skill:custom` block, not in its generated list.

- **H1 (real endpoints added by hand):** *Supported* by the block being human-authored with a worked response example for `provider-metrics`.
- **H2 (aspirational, never shipped):** *Possible* — a custom block is exactly where unverified additions live.
- **H3 (generated from a later route registry):** *Unsupported* — the generated list would then include them.

**Rule (confidence: medium):** treat the three as **documented but unverified against the route registry**. They are load-bearing for Mode 08, so probe once before building a workflow on them:

```bash
for p in api/providers/health-matrix api/provider-metrics; do
  printf "%s -> %s\n" "$p" "$(curl -s -o /dev/null -w '%{http_code}' \
    "$OMNIROUTE_URL/$p" -H "Authorization: Bearer $OMNIROUTE_KEY")"
done
```

### R6 — `refresh` vs `rotate` vs `oauth refresh`
**Sources:** this family's `POST /api/providers/{id}/refresh` vs the `omni-cli` sibling's `omniroute providers rotate` and `omniroute oauth refresh`.

- **H1 (three names, one operation):** *Refuted.* The descriptions differ: renew a connection's token/credentials vs. swap an API key vs. force-refresh all OAuth tokens.
- **H2 (three operations, one per credential kind):** *Supported* and operationally the safest reading.
- **H3 (`refresh` is a REST alias of the CLI `rotate`):** *Unfalsifiable*, and conflating them risks revoking a live key when you meant to renew a token.

**Rule (confidence: medium):** match the verb to the credential. Renew an OAuth token for one connection → REST `POST /api/providers/{id}/refresh`. Swap an API key → CLI `providers rotate`. Refresh every OAuth token at once → CLI `oauth refresh`. When unsure which credential kind a connection uses, `GET /api/providers/{id}` first.

### R7 — Combo vs. fallback chain: overlapping failover surfaces
**Sources:** `POST /api/combos` and `POST /api/fallback/chains` both configure failover, in one member, with no stated relationship.

- **H1 (fallback chains are legacy, superseded by combos):** *Unsupported* — nothing deprecates them, and the generated list registers them as current.
- **H2 (aliases for one mechanism):** *Refuted.* Combos are named groups with a strategy and a callable alias; chains are keyed by model and have no strategy or alias.
- **H3 (complementary layers):** *Supported.* A chain intercepts a bare model id; a combo only applies to its own alias.

**Rule (confidence: medium-high):** keep both. **You control the model id → combo. You do not → fallback chain.** Both is valid. Never delete a chain on the assumption a combo covers it — a combo does not intercept direct model-id calls.

### R8 — MCP tool inventory
**Sources:** the curated block in `omni-combos-routing` lists five routing tools (`list_combos`, `switch_combo`, `set_routing_strategy`, `simulate_route`, `best_combo_for_task`); `omni-inference-api` Mode 07 lists a routing group including `get_combo_metrics` and `explain_route` but not `set_routing_strategy`.

- **H1 (either list is complete):** *Refuted* — neither is a subset of the other.
- **H2 (both are partial snapshots of a versioned tool set):** *Supported.* The inference sibling's own R4 flags tool counts as unverified (37/16/13/26 all appear).
- **H3 (tools differ by MCP scope):** *Plausible* — scopes are a documented mechanism — but unverifiable from these files.

**Rule (confidence: low):** **never quote a tool count or assert a specific tool exists.** Present the union as "tools this family documented", defer to `omni-inference-api` Mode 07 for the MCP surface as a whole, and discover the real set at runtime from a connected MCP client. `omniroute_set_routing_strategy` is the one tool only this family documents — try it, do not assume it.

---

## Step-by-step procedure

The canonical workflow for "route this workload across providers".

1. **Establish you are talking to the right thing.** Probe `/api/providers` for a 200. A 401 is a key problem, a 404 or connection-refused is a server problem — solve that first.
2. **Inventory.** `GET /api/providers` (configured connections) and `GET /api/providers/client` (client-side view). Note which are OAuth vs API-key, and which are enabled.
3. **Validate before you spend.** `POST /api/providers/validate` — structural only, no upstream call. Then `POST /api/providers/{id}/test` per connection, or `test-batch` for all of them.
4. **Read the health matrix.** `GET /api/providers/health-matrix`. Note open breakers and cooldowns *before* designing routing — you are routing around a known-bad target, and you should say so.
5. **Decide the unit.** Per-account limit → add a **node** (Mode 02). Per-IP or network limit → **proxy** (Mode 03). Cross-provider distribution behind one alias → **combo** (Mode 04). Failover for a model id you do not control → **fallback chain** (Mode 06).
6. **Choose the strategy** using the [Mode 05](#mode-05--which-strategy-a-decision-table) table, not the default. State which requirement is load-bearing.
7. **Dry-run before you trust it.** `POST /api/routing/simulate` with realistic messages. Confirm it picks what you expect, and read the *why*.
8. **Create and activate.** `POST /api/combos`, then `PUT /api/combos/{id}/toggle` with `enabled: true`.
9. **Send one real request** through the combo alias. One. Then stop.
10. **Measure.** `GET /api/combos/{id}/metrics` and `GET /api/provider-metrics`. Compare against the pre-change baseline from step 4.
11. **Iterate or revert.** If p99 or errorRate regressed, reorder targets or change strategy, dry-run again, re-measure. Reverting to the previous combo is `PATCH` + `toggle` — do not delete the experiment, disable it.

### Failure ladder

| Symptom | First check | Then |
| --- | --- | --- |
| `401` on every call | `OMNIROUTE_KEY` set and exported | `POST /api/auth/login` for a session, or `REQUIRE_API_KEY=false` locally |
| One provider `401` but others fine | `GET /api/providers/{id}` — credential kind | API-key → CLI `providers rotate`; OAuth → `POST /api/providers/{id}/refresh` ([R6](#r6--refresh-vs-rotate-vs-oauth-refresh)) |
| `404 combo not found` | `id` from `GET /api/combos` | Recreate; check for a `409` name conflict |
| `400 invalid strategy` | Spelling against the 14 in [Mode 04](#mode-04--combos-one-model-id-many-targets-one-strategy) | Use the exact lowercase token |
| Requests to the wrong provider | `POST /api/routing/simulate` — read the reason | It is usually configured correctly and your expectation was wrong |
| Provider "down" but key valid | `GET /api/providers/health-matrix` — breaker state | CLI `resilience reset` (`omni-cli` Mode 11); do **not** recreate the connection |
| All targets rate-limited | Is the limit per-account or per-IP? | per-account → add a node; per-IP → proxy (Modes 02 / 03) |
| `503 circuit_open` / `429` from a provider | Honour `Retry-After` | Route via a combo for auto-fallback (`omni-inference-api` error table) |

### Secrets hygiene

- Every example reads `$OMNIROUTE_KEY` from the environment. **Never paste a key into a `-d` body or a `-H` header inline** — argv and shell history both retain it.
- `POST /api/provider-nodes` and `POST /api/providers/agy-auth/import*` accept credentials; keep them in files or stdin, not on the command line.
- `GET /api/providers/{id}` may return credential material. Pipe through `jq` and select fields explicitly rather than dumping the whole body into a log or a chat transcript.
- Bulk `agy` import handles up to 50 token files at once — scope the ZIP to exactly the accounts you intend to import; a broad ZIP imports everything in it.

---

## Output format

When this skill drives a task, report results in this shape:

```text
STATUS: ok | degraded | failed
CHECKS: <what was verified, each with its evidence>
CHANGED: <idempotent list of what was modified>
NEXT:    <one recommended action, or "none">
```

A routing audit lands like this:

```text
STATUS: degraded
CHECKS: 4 connections listed; 3 tested ok, 1 breaker open (anthropic-prod, cooldown expires in 8m);
        combo prod-auto simulated -> selects openai/gpt-4o-mini (reason: anthropic circuit open)
CHANGED: fallback chain for claude-sonnet-4-6 registered (anthropic -> openai -> google)
NEXT:    re-run health-matrix in 8m; if the breaker has not closed, CLI `resilience reset`
```

For machine-readable handoff, keep the JSON and project it:

```bash
curl -s "$OMNIROUTE_URL/api/providers/health-matrix" -H "Authorization: Bearer $OMNIROUTE_KEY" \
  | jq '[.[] | {id, status, breaker: .circuitBreakerState, cooldownExpiresAt}]'
```

---

## Bundled scripts and templates

Copied into this skill so it is self-contained. All are plain POSIX-ish shell and need `curl` + `jq`. Export `OMNIROUTE_URL` and `OMNIROUTE_KEY` first.

| Path | Purpose | Source |
| --- | --- | --- |
| `scripts/providers-audit.sh` | One-pass fleet audit: connections, breaker/cooldown state, then a batch connectivity test. Prints the `STATUS/CHECKS/NEXT` block. | `omni-providers` (test + health-matrix) |
| `scripts/combo-build-and-simulate.sh` | Create (or reuse) a combo from a JSON template, simulate routing with sample messages, then report which target would be chosen and why — before any real request. | `omni-combos-routing` (curated) |
| `scripts/fallback-bootstrap.sh` | Build an ordered fallback chain from live per-provider model availability, so the chain only names models that actually resolve. Detects an empty chain and says so instead of registering nothing. | `omni-combos-routing` + `omni-providers` |
| `templates/combo-target-sets.json` | Four named combo shapes — `cost-first`, `latency-first`, `long-context`, `resilient` — each with the strategy that fits it and the trade-off to expect. Edit providers/models before use. | Synthesis for [Mode 05](#mode-05--which-strategy-a-decision-table) |

`templates/combo-target-sets.json` is the fast path for step 6 of the procedure: pick a shape, edit the targets to providers you actually have, then run `combo-build-and-simulate.sh` on it.

---

## Confidence and unverified claims

**High confidence** (internally consistent, or agreed by independent members):

- **The four routing units** (connection / node / combo / fallback chain) and their separation of concerns — the distinctions are structural and consistent across this family and both siblings.
- **The 14-strategy inventory** — documented identically and independently by `omni-combos-routing`'s curated table and the `omni-cli` sibling's Mode 05.
- **R1** (`omni-routing`'s content survives in `omni-combos-routing`) — the migration marker is direct evidence.
- **R7** (combo vs. fallback chain is a model-id-control question) — the two surfaces differ structurally on alias, strategy and key.
- The auth model (Bearer token, session cookie, or `REQUIRE_API_KEY=false`) — stated identically by every member.
- That `omni-proxies` documents **no endpoints** — its own Endpoints section says so. This is a fact about the file, not a claim about the server.

**Medium confidence** (coherent and consistent with the curated members, but not tested against a running server):

- **R2** (env-var reconciliation) — the curated members agree, but `OMNIROUTE_TOKEN` was never confirmed as an alias; inherited from `omni-inference-api` R2.
- **R3** (`http` by default) — inherited from the `omni-cli` sibling, which reasoned it rather than observed it; `omni-providers`' uniform `https` examples are the counter-evidence.
- **R4** (generated and curated combo endpoints are distinct) — strongly supported by the differing descriptions; never confirmed to be separate routes.
- **R5** (`refresh`, `provider-metrics`, `health-matrix` are real) — human-authored with a worked example, but absent from the generated route list. Probe before building on them.
- **R6** (three credential operations) — the safest operational reading, unverified.
- **The strategy semantics in the Mode 05 table** — as documented by the project's own curated content; the mapping of requirement → strategy is this skill's synthesis, reasoned from those semantics, not observed.
- **Auto-combo scoring** reads cost + latency + quota + circuit state (the curated member's summary) and consumes the `provider-metrics` surface (the curated extension's claim). **The exact number of scoring factors is never enumerated anywhere and is not stated here.**
- **The `agy` import workflow order** (zip-extract → import-bulk; apply-local short-circuits) — inferred from the endpoint names and descriptions, not documented as a sequence.
- **The metrics response shape** for `provider-metrics` — one worked example in one curated block.

**Low confidence / unverified**:

- **The entire proxy surface** (Mode 03). `omni-proxies` is a stub with no endpoints; everything in that mode is reasoned decision logic, and the actual configuration surface — whether it is its own endpoint set or fields on a connection — is unknown. **Discover it from `/api/openapi.spec` on your install before asserting anything.** A web search for the project's proxy documentation returned nothing.
- **MCP tool names and counts** ([R8](#r8--mcp-tool-inventory)) — two partial, non-subset lists; `omniroute_set_routing_strategy` appears only here. Never quote a tool count.
- **Every request body shown as `-d '{}'`** — `POST /api/combos`, `POST /api/fallback/chains` (all three verbs), `POST /api/providers`, `POST /api/provider-nodes`, the `agy` endpoints, and `POST /api/routing/simulate`'s shape. The members deferred to the OpenAPI spec; so does this skill. Look them up before calling.
- **The fallback-chain payload** in particular — the least-documented surface in the family; not even a field name is known.
- **`PUT /api/combos/{id}/toggle`** — curated-only; not in the generated route list.
- **"160+ providers"** in `omni-providers`' description — a vendor figure with no corroboration. Do not repeat it.
- **Any model id written anywhere in this skill** (`claude-opus-4-7`, `gpt-4o`, `gpt-4o-mini`, `gemini-2.0-flash`, `claude-sonnet-4-6`) — illustrations of shape from the members, not recommendations. Always re-query `/api/provider-models`.
- **Whether OmniRoute is the product on your port 20128 at all.** Confirm before trusting any of this.

---

## Dropped content, and why

Removed as noise rather than merged:

- **The identical auth boilerplate** repeated verbatim in all three members ("All requests require a valid Bearer token or session cookie…"). Consolidated once into Prerequisites.
- **The identical "See the full OpenAPI specification" paragraph** in all three members. Consolidated into one reference, and turned into an actual instruction where bodies are unknown.
- **The `<!-- generated by src/lib/agentSkills/generator.ts … -->` banners and `<!-- skill:custom-start/end -->` markers** — build artifacts with no operational value.
- **`omni-proxies`' empty Endpoints section** ("_No endpoints mapped for this area yet._") — kept as a *fact about the member* in [Mode 03](#mode-03--outbound-proxies-for-upstream-traffic) and the confidence section, but not reproduced as if it were content.
- **Placeholder curl bodies** (`-d '{}'`) — kept where the endpoint is real and the payload is genuinely unknown, and explicitly marked *see OpenAPI* rather than invented. No payload was fabricated for this merge.
- **`omni-providers`' duplicate `curl` blocks** for `GET`/`POST`/`PATCH`/`DELETE` on the same resource — collapsed into one lifecycle block per resource.
- **The external skill cross-link** (`https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/skills/omniroute/SKILL.md`) — the merged skill is self-contained by requirement, and the link points at files this consolidation replaces.
- **The `omni-providers` description's "160+" provider count** — unverified vendor figure.
- **A fabricated proxy endpoint set.** The obvious move was to invent plausible `/api/proxies` routes to fill the stub. It was not done: an unverified endpoint in an advisory file is worse than an admitted gap, because it gets copied into real commands.
