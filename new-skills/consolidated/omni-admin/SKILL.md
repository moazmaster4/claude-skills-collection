---
name: omni-admin
description: "Administer a self-hosted OmniRoute instance (the `omniroute` router on port 20128): global settings, embedded service lifecycle, cloud sync, tunnels, usage-data retention, and webhooks. Use whenever the user needs to change server configuration rather than use it — system prompt or thinking-budget settings, IP filters, require-login, payload rules, proxy, compression defaults, quota store, Qdrant/memory settings, install/start/stop/restart/update the embedded services (9Router, CLIProxyAPI, Mux, Bifrost), rotate an embedded service key, read service logs, sync config to/from cloud, expose the instance over a tunnel, purge request or usage history, or set up webhooks. NOT the `omniroute` CLI flag reference (use omni-cli). NOT credentials, API-key issuance/scoping/rotation for clients, or the no-auth hardening decision (use omni-access-keys). NOT cost limits, budgets, quota values, or reading usage/call logs for spend analysis (use omni-budget-controls)."
version: 1.0.0
metadata:
  merged_from_family: omni-admin
  domain: devtools / OmniRoute server administration
  members_read: 6
  members:
    - omni-settings
    - omni-sync-cloud
    - omni-tunnels
    - omni-usage-logs
    - omni-version-manager
    - omni-webhooks
  generated_members: 6   # all six are `src/lib/agentSkills/generator.ts` output; two are empty stubs
  empty_stubs:
    - omni-tunnels      # description promises ngrok/Cloudflare/custom tunnels; body has zero endpoints
    - omni-webhooks     # description promises register/list/test/remove + event subscriptions; body has zero endpoints
  shared_member:
    - omni-usage-logs   # ALSO a member of the omni-budget-controls family — see R1
  siblings_checked:
    - omni-cli              # owns the `omniroute` CLI command/flag reference
    - omni-access-keys      # owns credentials, auth, API-key security
    - omni-budget-controls  # owns cost, quotas, usage-log reading
  adjacent_families_referenced:
    - omni-context-compression  # owns /api/cache*, /api/compression/*, /api/context/rtk/* operational surface
    - omni-db-backups           # owns backup/restore strategy; explicitly defers cloud-sync REST to omni-sync-cloud
  verified_against: "member files only; no live instance and no web access in this environment — all endpoint claims unverified, see Confidence"
---

# omni-admin — OmniRoute server administration

Merged from 6 members. All six are auto-generated REST endpoint references emitted by `src/lib/agentSkills/generator.ts`; none carries human-curated workflow content. Two of the six (`omni-tunnels`, `omni-webhooks`) are empty stubs — a description that promises a surface and a body that maps zero endpoints. One (`omni-usage-logs`) is double-assigned: it is also a member of the `omni-budget-controls` family, where its whole endpoint surface has already been consumed (see [R1](#r1--omni-usage-logs-is-double-assigned)).

So, like its siblings, this skill does not try to be a second command reference. `omni-cli` already owns that. What this skill owns is the **admin decision logic the stubs cannot convey**: which settings surface to reach for, what changes the moment a setting flips, how to sequence a service restart or a key rotation without breaking the clients that depend on it, when it is and is not safe to expose the instance, and which of the overlapping surfaces owns which knob.

**The scope bargain, stated once.** This skill owns *server-management and settings decision logic* for OmniRoute. It does not own: the `omniroute` CLI flags (`omni-cli`), credentials and key security (`omni-access-keys`), or cost/quota/usage-reading logic (`omni-budget-controls`). Where an admin action has a CLI equivalent, this skill points at the `omni-cli` mode number rather than duplicating the flag table. Where a security decision is involved, it points at `omni-access-keys`. Nothing here contradicts the three; where a member of this family disagreed with them, the sibling won (see [R2](#r2--https-vs-http-on-localhost20128), [R5](#r5--two-rotation-workflows)).

---

## When to use

Use this skill when the user needs to *change or operate the server* rather than use it for inference:

- Read or change a global setting: system prompt injection, thinking/reasoning budget, IP filter (blacklist/whitelist/temp bans), require-login, payload rules, combo defaults, proxy, global compression defaults, quota store driver, Qdrant/memory configuration.
- Lifecycle an **embedded service** — install, start, stop, restart, update, toggle auto-start, or read status/logs for `9router`, `cliproxy`, `mux`, or `bifrost`.
- Rotate an embedded service's own API key (e.g. `9router`).
- Diagnose whether a setting took effect, or a service is healthy, before blaming routing or providers.
- Sync configuration, connections, or settings to/from the cloud worker; initialize cloud sync; manage cloud model aliases.
- Expose the instance to the internet or to remote agents / CI over a tunnel, and wants to know what must be true *before* doing that.
- Purge request history or usage history (retention, cleanup, storage pressure).
- Register, test, or remove a webhook endpoint, or decide which events to subscribe to.

**Do not use** for:

| Task | Goes to |
|---|---|
| The `omniroute` CLI command/flag reference (`serve`, `doctor`, `status`, `autostart`, `update`, `sync`, `tunnel`, `logs` …) | `omni-cli` (Modes 01, 02, 12, 14, 15) |
| Starting/stopping/restarting the **OmniRoute host process** itself | `omni-cli` Mode 01 (`omniroute serve` / `stop` / `restart`) — see [R4](#r4--host-process-vs-embedded-services-two-restart-buttons) |
| Issuing, scoping, rotating, or revoking an OmniRoute **client API key** | `omni-access-keys` (Mode 03 / Mode 04) |
| Deciding whether `REQUIRE_API_KEY=false` is acceptable, or hardening an exposed instance | `omni-access-keys` Mode 06 — this skill only flips the switch |
| Reading spend, call logs, or usage analytics; setting budget limits; quota *values* and enforcement actions | `omni-budget-controls` |
| Compression/cache *behaviour*, engine choice, previews, RTK filters | `omni-context-compression` (CLI: `omni-cli` Mode 13) — see [R6](#r6--three-compression-configuration-surfaces) |
| Backup/restore strategy, snapshot retention, encryption-key continuity, SQLite repair | `omni-db-backups` |
| Provider connections, model catalog, routing combos | `omni-cli` (Modes 03, 05) |

---

## Prerequisites and connection

Every endpoint in this skill is on the **management surface** (`/api/*`), not the inference surface (`/v1/*`). Two consequences:

1. **Two credential tiers exist, and some endpoints need the stronger one.** All requests accept a Bearer token or session cookie. But the *management* endpoints — payload rules and require-login, and the dashboard-only purges — require a **dashboard management session cookie** when management auth is enabled; a Bearer API key alone is not enough (see [R9](#r9--two-purge-endpoints-and-two-auth-tiers)). Get a session token from `POST /api/auth/login` (`omni-access-keys` Mode 02), or set `REQUIRE_API_KEY=false` for local development — which is safe only on loopback (`omni-access-keys` Mode 06).

2. **Use `http://`, not `https://`.** Every curl example in all six members hardcodes `https://localhost:20128`; that is a generator template artifact and it fails against a default install. See [R2](#r2--https-vs-http-on-localhost20128).

```bash
# Canonical pair — the same two the `omniroute` CLI reads (omni-cli, "Connection")
export OMNIROUTE_BASE_URL="http://localhost:20128"
export OMNIROUTE_API_KEY="sk-..."      # Dashboard → API Manager

# The generated examples in this family use this alias; export it alongside
# so copy-pasted curls from the older stubs still work (budget-controls R2).
export OMNIROUTE_TOKEN="$OMNIROUTE_API_KEY"
```

Schemas for every request/response below are deferred by the members to `GET /api/openapi/spec` or `docs/openapi.yaml`. **None of the members documents a request body.** Before writing any `PUT`/`PATCH`/`POST` body by hand, fetch the spec — the members' `{}` placeholder bodies are not schemas.

Note on this environment: the reachable local endpoint is the embedded **9Router** service at `127.0.0.1:20128` (per the project's own config), i.e. one of the services this skill manages, not a separately installed router. Treat that as context, not as a claim about a general install.

---

## The admin map — five surfaces, one responsibility

| Surface | Source member | Verb set | Exposure |
|---|---|---|---|
| Global settings | `omni-settings` | read / write / purge | management API; some routes need a dashboard session |
| Embedded services | `omni-version-manager` | install / start / stop / restart / update / status / auto-start / rotate-key / logs | **LOCAL_ONLY — loopback only**, on every route |
| Cloud sync | `omni-sync-cloud` | auth / resolve / alias / sync / initialize | management API |
| Tunnels | `omni-tunnels` | *(no endpoints mapped)* | — |
| Usage-data retention | `omni-usage-logs` (shared — see R1) | read (owned elsewhere) / **purge** / quota store (here) | dashboard-only for purge |
| Webhooks | `omni-webhooks` | *(no endpoints mapped)* | — |

One invariant runs through all of them: **the service-lifecycle routes are `LOCAL_ONLY`.** They are reachable only from loopback. If you need to trigger one from a remote machine, you need a tunnel first (Mode 4) — and a tunnel changes the security posture of the whole instance (see [R7](#r7--tunnels-the-stub-vs-omni-cli-mode-15)).

---

## Modes / frameworks

Each mode is credited to its source member. Read-only diagnostics come first within each mode; destructive verbs come last and are never scripted (see [Bundled scripts](#bundled-scripts)).

### Mode 1 — Settings administration
*Credited to: `omni-settings` (30+ routes under `/api/settings`).*

The settings split into eight groups. Reach for the group, not the route:

**1a. Model behaviour** — how the router shapes requests before they hit a provider.

| Route | What it controls | Admin note |
|---|---|---|
| `GET`/`PUT` `/api/settings/system-prompt` | System prompt injection | A change here affects every completion until reverted. Diff before/after. |
| `GET`|`PUT` `/api/settings/thinking-budget` | Thinking/reasoning token budget | **Not a cost control** — it is a quality knob. Do not conflate with a usage budget ([R10](#r10--thinking-budget-vs-usage-budget-two-different-budgets)) |
| `GET`|`PUT` `/api/settings/payload-rules` | Mutates outgoing payloads upstream | Legacy input field `default-raw` is accepted on write and normalized to `defaultRaw` in responses/runtime. **Requires a dashboard management session cookie** when management auth is enabled. Persists *and hot-reloads*. |
| `GET` `/api/settings/combo-defaults` | Default routing-combo settings | Read-only in this member |

**1b. Memory and retrieval** — the extended memory settings and the Qdrant backend.

| Route | Purpose |
|---|---|
| `GET`/`PUT` `/api/settings/memory` | Extended memory settings; seven fields added in "plan 21": `embeddingSource`, `embeddingProviderModel`, `transformersEnabled`, `staticEnabled`, `rerankEnabled`, `rerankProviderModel`, `vectorStore`. All optional on write — partial updates are supported. |
| `GET`/`PUT` `/api/settings/qdrant` | Qdrant configuration. **The `apiKey` is never returned raw** — read `hasApiKey` / `apiKeyMasked` instead. Pass `apiKey: ""` to remove the stored key. |
| `GET` `/api/settings/qdrant/health` | Liveness probe — returns latency and a **sanitized** connection error (no stack traces) |
| `POST` `/api/settings/qdrant/search` | Test semantic search — use it to validate the integration end-to-end after any memory-settings change |
| `POST` `/api/settings/qdrant/cleanup` | Remove points for expired/over-retention memories |
| `GET` `/api/settings/qdrant/embedding-models` | Embedding models available for Qdrant |

**1c. Access control** — the security surface. *The decision of whether to enable these belongs to `omni-access-keys` Mode 06; this mode is only how you flip them.*

| Route | Purpose |
|---|---|
| `POST` `/api/settings/require-login` | Toggle the login requirement |
| `GET`/`PUT` `/api/settings/ip-filter` | Blacklist/whitelist modes, add/remove individual IPs, manage temp bans |
| `GET`/`PATCH` `/api/settings/proxy`, `POST` `/api/settings/proxy/test` | Egress proxy configuration and a connection test — **test before you apply**, a broken proxy silently breaks every upstream call |

**1d. Global defaults**

| Route | Purpose |
|---|---|
| `GET`/`PATCH` `/api/settings` | The application settings object, wholesale |
| `GET`/`PUT` `/api/settings/compression`, `GET`/`PUT` `/api/settings/compression/mcp-accessibility` | Global compression defaults. The `mcp-accessibility` update is a **partial merge**; numeric floors (e.g. a `maxTextChars` below the truncation-tail reserve) are folded back to safe defaults server-side, so **the response, not the request, is the effective config**. See [R6](#r6--three-compression-configuration-surfaces) for which of the three compression surfaces this is. |
| `GET`/`PUT` `/api/settings/quota-store` | Quota store **driver** settings. The Redis URL is masked in the response (scheme+host only). See [R11](#r11--quota-store-driver-vs-quota-limits). |

**1e. Diagnostics / compatibility**

| Route | Purpose |
|---|---|
| `GET` `/api/tags` | Models in Ollama `/api/tags` format, for Ollama-client compatibility |

**1f. Destructive purges** — both live under `/api/settings`, both delete data, and they are *not* the same thing. See [R9](#r9--two-purge-endpoints-and-two-auth-tiers).

```bash
# Read-only baseline before touching anything (see Bundled scripts)
curl "$OMNIROUTE_BASE_URL/api/settings" -H "Authorization: Bearer $OMNIROUTE_API_KEY"

# Flip require-login ON — but confirm the hardening decision first
# (omni-access-keys Mode 06); locking out every client is the failure mode
curl -X POST "$OMNIROUTE_BASE_URL/api/settings/require-login" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" -H "Content-Type: application/json" -d '{}'
```

### Mode 2 — Embedded service lifecycle
*Credited to: `omni-version-manager`. Four supervised services, one uniform verb set, all routes `LOCAL_ONLY` (loopback).*

| Service | npm package | Notes specific to it |
|---|---|---|
| `9router` | `9router` | The router itself. Installs under `DATA_DIR/services/9router/`. **Only service with `rotate-key`.** |
| `cliproxy` | `CLIProxyAPI` | Installs under `DATA_DIR/services/cliproxy/`. Status returns **no** `apiKeyMasked` — CLIProxyAPI does not use an injected key. |
| `mux` | `mux` (coder/mux — local agent-orchestration daemon) | Start spawns `mux server --host 127.0.0.1 --port <port>` |
| `bifrost` | `@maximhq/bifrost` | **Downloads the Go binary on first run.** `install` accepts an optional `version` (semver or `latest`). |

The verb set is identical across services, so learn it once (`/api/services/{name}/…`):

| Verb | Semantics |
|---|---|
| `POST install` | Install from npm. Uses `execFile` — **no shell interpolation** (the project's hard rule #13). Bifrost accepts `version`. |
| `POST start` | Spawn the process. **Idempotent** — safe to call when already running. |
| `POST stop` | Graceful: `SIGTERM` → **15 s** → `SIGKILL`. Idempotent. |
| `POST restart` | `stop()` then `start()` **under the operation lock** — not two independent calls. |
| `POST update` | Stop (if running) → install newer version → restart. Bifrost restarts only if it was previously running. |
| `GET status` | Combined live supervisor state + DB metadata (`9router` also returns `apiKeyMasked`). |
| `POST auto-start` | Starts automatically on the **next OmniRoute boot** (not this one). |
| `GET /{name}/logs` | **SSE stream** from an in-memory ring buffer (5 MB, circular): a `snapshot` event with history first, then live `log` events, plus a `heartbeat` every 15 s. |
| `POST 9router/rotate-key` | **9router only.** Generates a new key, encrypts it at rest, restarts the service to apply it. **The plaintext key is never returned.** |

```bash
# The safe ordering for any service change: status → (change) → status → logs
curl "$OMNIROUTE_BASE_URL/api/services/9router/status" -H "Authorization: Bearer $OMNIROUTE_API_KEY"
curl -X POST "$OMNIROUTE_BASE_URL/api/services/9router/restart" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" -H "Content-Type: application/json" -d '{}'
# Then watch the ring buffer come back up
curl -N "$OMNIROUTE_BASE_URL/api/services/9router/logs" -H "Authorization: Bearer $OMNIROUTE_API_KEY"
```

**Decision rules for this mode:**

- **Prefer `restart` over `stop`+`start`.** The single call holds the operation lock; two hand-rolled calls can interleave with another operator's.
- **`update` is the destructive verb, not `install`.** An update stops a running service and changes its version. Check `status` first so you know whether you are taking something down.
- **`rotate-key` is a scheduled outage.** It restarts the service *and* invalidates the old key. Any client still holding the old key breaks at that moment — see [R5](#r5--two-rotation-workflows).
- **`auto-start` does nothing now.** It changes the next boot. Do not call it and expect a running service.
- **Do not reach for these to fix the OmniRoute host.** They manage the children, not the parent ([R4](#r4--host-process-vs-embedded-services-two-restart-buttons)).

### Mode 3 — Cloud sync and remote targets
*Credited to: `omni-sync-cloud`. The REST surface for moving configuration between machines.*

| Route | Purpose |
|---|---|
| `POST` `/api/cloud/auth` | Authenticate with the OmniRoute cloud worker for remote access |
| `PUT` `/api/cloud/credentials/update` | Update the cloud worker credentials |
| `POST` `/api/cloud/model/resolve` | Resolve a model request through the cloud worker |
| `GET`/`PUT` `/api/cloud/models/alias` | Read / write cloud model aliases |
| `POST` `/api/sync/cloud` | Sync with cloud |
| `POST` `/api/sync/initialize` | Initialize cloud sync |

**Decision rules:**

- **`initialize` before `sync`.** This member documents both, and initializing a sync target is the setup step; syncing against an uninitialized target is the classic way to get a full-replace instead of a merge.
- **Sync is not backup.** Sync moves current configuration between machines and can overwrite; backup snapshots and retains. If the goal is recovery or retention, that is `omni-db-backups` (`omniroute backup …`, `omni-cli` Mode 14).
- **The CLI is the richer surface.** `omniroute sync bundle|import|push|pull|diff|status|resolve` supports `--dry-run`, and this REST surface documents no such flag (`omni-cli` Mode 14). **Prefer the CLI whenever you can dry-run** — for a destructive merge, run `sync diff` / `sync import --dry-run` first.
- **Cloud model aliases overlap the model catalog.** Changing an alias changes routing behaviour. `omni-cli` Mode 05 owns the catalog and combos; keep the two consistent.

### Mode 4 — Exposure and tunnels
*Credited to: `omni-tunnels` — **a stub: zero mapped endpoints.** This mode is therefore decision logic only, and the actual commands live in `omni-cli` Mode 15.*

The member's description promises ngrok, Cloudflare Tunnel, and *custom* tunnels to "expose OmniRoute to the internet or share access with remote agents and CI pipelines." Its body maps no routes. The CLI, by contrast, has real commands for three concrete providers: `omniroute tunnel create cloudflare|tailscale|ngrok`, plus `list`, `status`, `info`, `logs`, `rotate`, and `stop` (`omni-cli` Mode 15).

**Decision rules:**

1. **To create or manage a tunnel, use `omni-cli` Mode 15.** This skill does not invent REST equivalents for routes no member documents. The one exception is the *reason* you are opening one: remote access to the `LOCAL_ONLY` service routes in Mode 2, which no other skill connects.
2. **Run the pre-exposure gate before opening anything.** Opening a tunnel converts a loopback-only service into an internet-reachable one. Before `omniroute tunnel create`, confirm:
   - `require-login` is **ON** (`POST /api/settings/require-login`) — a tunnel with `REQUIRE_API_KEY=false` exposes an unauthenticated gateway. Whether that tradeoff is acceptable is `omni-access-keys` Mode 06's call, not this skill's.
   - `ip-filter` is configured with a whitelist, not an empty blacklist (`GET /api/settings/ip-filter`).
   - The egress proxy, if set, still reaches the providers (`POST /api/settings/proxy/test`) — a tunnel changes ingress, not egress, and a half-broken instance is a bad thing to publish.
   - The API key in `OMNIROUTE_API_KEY` is scoped and rotatable (`omni-access-keys` Mode 03/04); you will want `omniroute tunnel rotate` in reach.
3. **`custom` tunnels are unverified.** Only `cloudflare`, `tailscale`, and `ngrok` are documented with commands. Treat the member's "custom" promise as aspirational and confirm from `omniroute tunnel create --help`.
4. **A tunnel URL is a credential.** Anyone holding it reaches your instance. Rotate it (`omniroute tunnel rotate <type>`) when it leaks or when access changes hands — and revoke/rotate the API keys that travelled with it (`omni-access-keys` Mode 04).

### Mode 5 — Usage-data retention and quota storage
*Credited to: `omni-usage-logs` — **a shared member; see [R1](#r1--omni-usage-logs-is-double-assigned).** This mode deliberately keeps only the admin slice.*

The member documents ten `/api/usage/*` routes: `analytics`, `call-logs`, `call-logs/{id}`, `{connectionId}`, `history`, `logs`, `proxy-logs`, `request-logs`, and `GET`/`POST` `budget`. **All ten are already consumed by `omni-budget-controls`**, which owns reading them and the cost decision logic. This skill does not re-document them. What stays here:

| Route | Purpose | Why it is admin, not cost |
|---|---|---|
| `POST` `/api/settings/purge-request-history` | Deletes `call_logs`, legacy `request_detail_logs`, and local artifact files under `DATA_DIR/call_logs` | Retention/storage hygiene, not spend analysis. Destroys the data the cost skill reads. |
| `POST` `/api/settings/purge-usage-history` | Purges stored usage-history records. **Dashboard-only.** | Same — and note the stricter auth tier ([R9](#r9--two-purge-endpoints-and-two-auth-tiers)). |
| `GET`/`PUT` `/api/settings/quota-store` | The quota store **driver** (Redis URL masked) | Infrastructure plumbing — where quota state lives, not what the limits are ([R11](#r11--quota-store-driver-vs-quota-limits)). |

**Decision rules:**

- **Purge is irreversible and it blinds the cost skill.** `omni-budget-controls` Mode 1 baselines spend from `/api/usage/history`; purging removes that baseline. Export first (`omni-budget-controls` Mode 3, or `omniroute logs --export`/`audit export` from `omni-cli` Mode 12) and snapshot the settings (`settings-snapshot.sh`) before purging.
- **Two purges, two targets, two auth tiers** — pick deliberately, see [R9](#r9--two-purge-endpoints-and-two-auth-tiers).
- **Quota store driver vs quota limits:** changing the driver moves where limits are enforced and can lose in-flight counters; changing limits does not. ([R11](#r11--quota-store-driver-vs-quota-limits))

### Mode 6 — Webhooks
*Credited to: `omni-webhooks` — **a stub: zero mapped endpoints.** The whole mode is decision logic against an unmapped surface.*

The member's description promises register, list, test, and remove endpoints; event subscriptions for `request.completed`, `provider.error`, `budget.exceeded`, and others; and delivery-retry management. Its body maps no routes, and **no other skill in the corpus mentions webhooks at all** (verified by search across the merged siblings). So:

**Decision rules (all low-to-medium confidence, see Confidence):**

1. **Do not invent webhook paths.** Nothing in the corpus documents `/api/webhooks` or any equivalent. Before writing a registration call, discover the real route from `GET /api/openapi/spec` or `docs/openapi.yaml`.
2. **The event vocabulary is plausible but unverified.** Three names are asserted (`request.completed`, `provider.error`, `budget.exceeded`). Of the three, only `budget.exceeded` has any corroboration elsewhere: `omni-budget-controls` documents the `429 budget_exceeded` error and the `X-Budget-Warning` header from the budget guard — so a matching event is a reasonable inference, not a documented fact. Treat all three as candidates to confirm against the spec.
3. **Webhooks are the push counterpart of the pull logs.** For "what happened", pull via `omni-cli` Mode 12 (`omniroute logs`, `audit tail/search/export`) or read `/api/usage/*` via `omni-budget-controls`. Reach for webhooks when you need *notification*, not inquiry — and prefer them over polling for `budget.exceeded` and `provider.error`, where latency matters.
4. **A webhook endpoint is a new secret-bearing target.** It receives request data and, for cost events, spending data. Register it over HTTPS, scope what you subscribe to, and remove stale endpoints — an abandoned webhook silently leaks traffic to a dead URL and, if that URL is attacker-controlled, to an attacker.
5. **Retries are the reliability question, not the registration question.** The member promises retry management without documenting it. Ask what the retry policy is (attempts, backoff, dead-letter) before depending on a webhook for anything operational; until you know, treat delivery as best-effort and keep the pull surface as the system of record.

---

## Conflict resolutions

Each resolution is a decision rule. Apply it when the sources disagree.

### R1 — `omni-usage-logs` is double-assigned
**Sources:** `/tmp/skills_families.json` lists `omni-usage-logs` in **both** the `omni-admin` family (6 members) and the `omni-budget-controls` family (2 members: `omni-budget`, `omni-usage-logs`).

*H1 (document it twice, fully):* rejected — the moment either file changes, the two drift, and a contradiction with a sibling is exactly the failure this consolidation exists to prevent.
*H2 (drop it from this family):* rejected — it *is* an assigned member, and dropping it silently loses the retention/purge logic that genuinely belongs to admin.
*H3 (keep the member, delegate the surface):* **adopted.**

**Rule (confidence: high — a scope decision):** `omni-budget-controls` owns the entire `/api/usage/*` read surface, the budget/quota *values*, and the cost decision logic, because it consumed them first and its whole framing is cost. `omni-admin` keeps only the admin slice that is not about reading spend: the two `/api/settings/purge-*` routes and the `/api/settings/quota-store` driver. **Use omni-budget-controls when** the question is "how much did we spend / cap this / why did cost jump". **Use omni-admin when** the question is "clean up old request data / move where quota state is stored".

### R2 — `https://` vs `http://` on localhost:20128
**Sources:** every curl example in all six members uses `https://localhost:20128`; `omni-cli` documents the default as plain `http`, TLS only via `omniroute serve --tls-cert/--tls-key` (`cli-serve`, curated); `omni-access-keys` and `omni-budget-controls` resolved the identical conflict the same way.

*H1 (TLS on by default):* refuted — no member documents a default TLS configuration and the curated `cli-serve` states the plain-HTTP default explicitly.
*H2 (the generator hardcodes `https`):* supported — all six members are the same generator pass; the scheme is a template artifact, not a fact about the server.

**Rule (confidence: medium-high):** use **`http://`** against a default local instance. The members' `https://localhost:20128` examples fail with a connection/TLS error against a default install; substitute `http://`. Use `https://` only when you know the server was started with the TLS flags. Adopting the members' scheme here would contradict all three checked siblings.

### R3 — three environment-variable conventions for the same two values
**Sources:** all six members (`$OMNIROUTE_TOKEN`) vs `omni-cli` (`OMNIROUTE_BASE_URL` + `OMNIROUTE_API_KEY`, read by every CLI command) vs older curated blocks (`$OMNIROUTE_URL` + `$OMNIROUTE_KEY`).

**Rule (confidence: medium):** the canonical pair is **`OMNIROUTE_BASE_URL` + `OMNIROUTE_API_KEY`** — the CLI itself reads them, so one shell works for both REST and CLI. Export `OMNIROUTE_TOKEN` as an alias (`export OMNIROUTE_TOKEN="$OMNIROUTE_API_KEY"`) when copy-pasting an example from these members.

### R4 — Host process vs embedded services: two "restart" buttons
**Sources:** `omni-version-manager` (`POST /api/services/{name}/restart`, for `9router`/`cliproxy`/`mux`/`bifrost`) vs `omni-cli` Mode 01 (`omniroute restart`, for the OmniRoute host process).

*H1 (same thing, two surfaces):* rejected — the targets differ (a child process under `DATA_DIR/services/` vs the router application itself), the auth model differs (the REST routes are `LOCAL_ONLY`, the CLI is not), and `omni-cli`'s `update`/`autostart` flags have no counterpart here.
*H2 (they conflict, one is wrong):* rejected — both are real and both are needed; an embedded `9router` can be restarted without restarting the supervisor.

**Rule (confidence: high):** **use `omni-cli` Mode 01** (`omniroute serve`/`stop`/`restart`/`doctor`) for the **OmniRoute host process** — its health, its port, its diagnostics. **Use Mode 2 here** (`/api/services/{name}/…`) for the **embedded child services**. When the symptom is "the router is down", that is Mode 01 and `doctor`; when it is "9router's key changed and it did not pick it up", that is Mode 2. Never substitute one for the other: restarting the host does not run a child's `rotate-key`, and restarting a child does not apply host-level settings.

### R5 — Two rotation workflows
**Sources:** `omni-version-manager` (`POST /api/services/9router/rotate-key` — rotates the embedded service's own key, encrypts it at rest, restarts the service, never returns the plaintext) vs `omni-access-keys` Mode 04 (rotate an OmniRoute **client** API key without a lockout: create replacement → repoint every client → verify → retire the old one).

*H1 (redundant duplicates):* rejected — different credentials. One is the router's own upstream/injected service key; the other is a key *issued to a client of the router*.
*H2 (they compose into a single procedure):* **adopted.**

**Rule (confidence: medium-high):** use `/api/services/9router/rotate-key` for the **service credential**, and treat it as atomic — it rotates *and* restarts, and the old key stops working at that instant. Use `omni-access-keys` Mode 04 for **client keys**, where the order matters and lockout is the failure mode. **When you rotate the service key, every client that authenticated to that service must be repointed** — hand that half of the job to `omni-access-keys` Mode 04 rather than improvising it. Note the plaintext is never returned by the service route, so you cannot "read it back"; clients must be given the new key out-of-band or re-provisioned.

### R6 — Three compression configuration surfaces
**Sources:** `omni-settings` (`GET`/`PUT` `/api/settings/compression` and `…/mcp-accessibility` — global *stored* defaults) vs `omni-context-compression` (`/api/cache*`, `/api/compression/*`, `/api/context/rtk/*` — the *operational* engine/cache/preview surface) vs `omni-cli` R4 (`compression configure`/`compression set`/`context-eng` — the CLI tuning and preview surface).

**Rule (confidence: medium — a three-way scope split, consistent with `omni-cli` R4 and with `omni-context-compression`'s own stated ownership):**

- **Use `/api/settings/compression*` (here) when** you are setting the **server-wide stored defaults** — the config record, including the MCP tool-output trimming floors. This is the persistence layer.
- **Use `omni-context-compression` when** you are choosing or tuning an *engine*, previewing savings on a real payload, importing RTK filters, or reading/clearing cache stats — the behaviour layer.
- **Use `omni-cli` Mode 13 when** you want a CLI for either, or a dry-run preview.

Two consequences specific to the settings route: the `mcp-accessibility` update is a **partial merge** whose numeric floors are folded back to safe defaults server-side, so **trust the response, not the request** — re-`GET` after every `PUT` to see what actually took effect. And a global compression default can silently shrink what a coding agent sees upstream; pair a change here with a preview (`omni-context-compression`) before you rely on it.

### R7 — Tunnels: the stub vs `omni-cli` Mode 15
**Sources:** `omni-tunnels` (zero endpoints; description promises ngrok, Cloudflare Tunnel, **custom**) vs `omni-cli` Mode 15 (`omniroute tunnel create cloudflare|tailscale|ngrok` plus `list/status/info/logs/rotate/stop`).

*H1 (the REST surface exists and the stub just missed it):* unsupported — the stub is generator output that maps *no* routes at all, so there is no evidence of a REST tunnel surface; inventing one would be a fabrication.
*H2 (the feature is CLI-only):* **adopted as the working hypothesis**, with the caveat that absence of evidence is not proof.

**Rule (confidence: medium):** to create or manage a tunnel, **use `omni-cli` Mode 15**. This skill owns only the *admin decision* to open one — the pre-exposure gate (Mode 4, rule 2) — and the observation that the `LOCAL_ONLY` service routes in Mode 2 are the thing most likely to motivate a tunnel in the first place. **The `custom` tunnel provider is unverified**; only `cloudflare`, `tailscale`, and `ngrok` are documented with commands.

### R8 — Webhooks: no endpoint surface exists in the corpus
**Sources:** `omni-webhooks` (zero endpoints; description promises register/list/test/remove, events `request.completed`/`provider.error`/`budget.exceeded`, delivery retries) vs a corpus-wide search that returns **zero** webhook mentions in any merged sibling.

**Rule (confidence: high that the surface is undocumented; low that any specific path or event name is real):** keep the webhook *decision logic* (Mode 6) because it is genuinely admin-shaped and it is the only place the push-vs-pull distinction gets made. **Do not state a webhook route, a payload, or an event name as fact.** Discover the real surface from `GET /api/openapi/spec` or `docs/openapi.yaml` before registering anything. Of the three asserted event names, only `budget.exceeded` is corroborated at all — indirectly, by `omni-budget-controls`' `429 budget_exceeded` / `X-Budget-Warning`.

### R9 — Two purge endpoints, and two auth tiers
**Sources:** `omni-settings` documents `POST /api/settings/purge-request-history` ("Deletes `call_logs`, legacy `request_detail_logs`, and local request artifact files under `DATA_DIR/call_logs`") and `POST /api/settings/purge-usage-history` ("Dashboard-only. Purges stored usage-history records."), while separately noting that the payload-rules and require-login routes "require a dashboard management session cookie when management auth is enabled."

*H1 (they are aliases):* rejected — the descriptions name different targets and different privileges ("dashboard-only" on one, not the other).
*H2 (they are separate routes with a privilege split):* **adopted.**

**Rule (confidence: medium):** they are **different deletions** — request history covers the call-log tables *and* on-disk artifacts; usage history covers the stored usage-history records used by `/api/usage/history`. Pick by what you are clearing, and note the split: **purge-usage-history is dashboard-only**, so with management auth on it needs a session cookie (`POST /api/auth/login`, `omni-access-keys` Mode 02), not just a Bearer key. The broader pattern: **destructive and management-sensitive routes take the session cookie tier; ordinary settings take a Bearer key.** When a purge returns `401`/`403` and your Bearer key works elsewhere, this is why.

### R10 — Thinking budget vs usage budget: two different budgets
**Sources:** `omni-settings` `GET`/`PUT` `/api/settings/thinking-budget` ("thinking/reasoning budget settings for AI models") vs `omni-budget-controls`' usage budgets, quota limits, and session spend guards.

**Rule (confidence: high — the two are named similarly and conflating them is a live hazard):** `thinking-budget` is a **quality knob** — how many reasoning tokens a model may consume per call. A usage budget / quota / spend guard is a **money knob** — how much spend is allowed, and what happens when it is hit (`omni-budget-controls`). Setting `thinking-budget` to "cut cost" does not cap cost; it degrades answers. **Use omni-admin for the reasoning budget, omni-budget-controls for the money.**

### R11 — Quota store driver vs quota limits
**Sources:** `omni-settings` `GET`/`PUT` `/api/settings/quota-store` ("current quota store driver settings"; "Redis URL is masked in the response") vs `omni-budget-controls`' quota/limit surfaces (`/api/rate-limit`, `/api/usage/budget`, `/api/budget/guard`).

**Rule (confidence: medium):** `/api/settings/quota-store` owns **where quota state is stored** (the driver and its connection details) — infrastructure, admin. `omni-budget-controls` owns **what the limits are and how they enforce** — policy, cost. Changing the driver can drop in-flight counters and change where limits are evaluated, so snapshot first and expect a restart-adjacent blip. The Redis URL is masked on read (scheme+host only) — you cannot recover it from the API, so source it from your own secrets store, and note that `omni-access-keys` owns credential handling, not this route.

---

## Step-by-step procedure

A single procedure covers all six modes, because the failure modes are the same: a change that did not take effect, or one that took effect and locked something out.

**0. Establish the credential tier you need.** For reads and ordinary settings, a Bearer key is enough. For payload-rules, require-login, and any purge with management auth on, get a **dashboard session cookie** via `POST /api/auth/login` (`omni-access-keys` Mode 02). Decide now rather than mid-procedure.

**1. Snapshot the current state (read-only, always).** Run `scripts/settings-snapshot.sh` (or `curl` the `GET` routes in Modes 1–2 by hand). Save it. This is your rollback reference and your "did it take effect?" oracle, and it is the only way to notice a partial-merge update folding your values back to defaults (R6).

**2. Confirm the decision is yours to make.** If the change is security-posture (`require-login`, `ip-filter`, a tunnel, a key rotation), the *whether* belongs to `omni-access-keys` Mode 06 / Mode 04; this skill is the *how*. If it is about money, it belongs to `omni-budget-controls`. Say so out loud before proceeding — most admin regrets are scope mistakes, not syntax mistakes.

**3. Dry-run or read-only-verify wherever possible.** Proxy: `POST /api/settings/proxy/test` before you apply. Qdrant: `POST /api/settings/qdrant/search` after a memory-settings change. Sync: prefer `omniroute sync diff`/`import --dry-run` (`omni-cli` Mode 14) over the REST `POST /api/sync/cloud`. Tunnels: the pre-exposure gate (Mode 4 rule 2) before `omniroute tunnel create`.

**4. Apply the smallest change.** Settings routes accept partial updates (`memory` explicitly; `compression/mcp-accessibility` as a partial merge). Send the one field you mean to change, not the whole object you just read — re-`PUT`ting a stale full object silently reverts anything changed since your snapshot.

**5. Re-read the effective state.** Because of server-side normalization (`payload-rules`' `default-raw` → `defaultRaw`; `mcp-accessibility` floors folded back) the response, not the request, is the truth. Diff against the step-1 snapshot and report exactly what differs.

**6. For services: status → change → status → logs.** Use `restart` (locked), not `stop`+`start`. After an `update` or a `rotate-key`, confirm the service is up via `GET status`, then tail the SSE ring buffer (`GET /{name}/logs`) until it serves, then verify a client request succeeds end-to-end.

**7. Repoint dependents before you retire anything.** After `rotate-key`, a tunnel rotation, or a `require-login` flip, every client holding the old credential or the old assumption breaks. Follow `omni-access-keys` Mode 04's order: create/apply the replacement → repoint every client → verify the new one works → only then withdraw the old.

**8. Record the change.** Note the route, the before/after, and the timestamp. `omni-cli` Mode 12's `audit export` is the system of record if audit is enabled; if you just purged request history (R9), your local note is all that remains.

### Failure ladder

| Symptom | Likely cause | Next step |
|---|---|---|
| `401` / `403` on a settings route while the same key works elsewhere | Management-auth tier: the route needs a **dashboard session cookie**, not a Bearer key (R9) | `POST /api/auth/login`, retry with the cookie (`omni-access-keys` Mode 02) |
| Connection / TLS error on every example | The `https://localhost:20128` template artifact — the server is plain `http` (R2) | Switch to `http://` |
| `404` on a service route from a remote host | Service routes are **`LOCAL_ONLY`** — loopback only | Run from the host, or open a tunnel (`omni-cli` Mode 15) after the pre-exposure gate |
| Setting "applied" but behaviour unchanged | Server-side normalization folded the value back (R6), or the change needs a service restart to take effect | Re-`GET` the route; if the stored value is right, `restart` the affected service (Mode 2) |
| Qdrant appears configured but semantic search fails | Config is stored but the backend is unreachable | `GET /api/settings/qdrant/health` for latency + the sanitized error; fix connectivity, then re-run the `search` probe |
| Every client broke at once after a key change | `rotate-key` is atomic and invalidates the old key immediately (R5) | Provision clients with the new key out-of-band; for *client* keys use the staged rotation in `omni-access-keys` Mode 04 instead |
| `404` on a webhook route | No webhook surface is documented anywhere (R8) | `GET /api/openapi/spec`; until then use the pull surface (`omni-cli` Mode 12) |
| Purge succeeded but disk is still full | `purge-request-history` also writes artifacts under `DATA_DIR/call_logs`; a stuck ring buffer or service log is a separate consumer | Check `DATA_DIR` usage and the 5 MB service ring buffers (Mode 2) |

### Destructive-operations hygiene

Six verbs in this skill delete data, take a service down, or invalidate a credential: `purge-request-history`, `purge-usage-history`, `qdrant/cleanup`, `stop`, `update`, `rotate-key` — plus `require-login` and any `PUT` that overwrites. For all of them: **snapshot first** (step 1), **export anything you might be asked about later** (`omni-budget-controls` Mode 3, `omni-cli` Mode 12) **before a purge**, and **never script a destructive verb** — the bundled scripts are read-only by design. Rotation and lockout mistakes are not recoverable from the API: the service `rotate-key` never returns the plaintext, and a `require-login` flip with no valid session locks you out of the very routes that would undo it.

---

## Output format

Report admin changes as a compact change record, not a narrative:

```
CHANGE: <one-line summary>
TARGET : <route or service>            SCOPE: <global | service:9router | …>
BEFORE : <value or state, from snapshot>
AFTER  : <effective value — from the response, not the request>
AUTH   : <bearer-key | dashboard-session>
VERIFY : <what confirmed it took effect>
NEXT   : <who/what must be repointed, or "none">
```

For a multi-part change (e.g. rotate a service key *and* repoint clients), emit one block per part. For a read-only assessment, emit the same shape with `BEFORE`/`AFTER` collapsed to `STATE` and `NEXT` holding the recommendation:

```
STATE  : require-login=off, ip-filter=blacklist(empty), proxy=unset
RISK   : instance is loopback-only, so posture is acceptable today
NEXT   : before any tunnel (omni-cli Mode 15), flip require-login ON and
         whitelist; the no-auth tradeoff decision is omni-access-keys Mode 06
```

Prefer `--output json` / `--json` and pipe through `jq` whenever output is consumed by another command (`omni-cli`, "Output formats"); tables are for humans.

---

## Bundled scripts

Both scripts are **read-only**. They never `PUT`, `POST` a setting, or stop a service — destructive verbs stay as deliberate, hand-checked `curl` calls.

| Script | Purpose |
|---|---|
| `scripts/settings-snapshot.sh` | Emit the full admin baseline (all `GET` settings routes + all four service statuses) as a diffable block. Run before *and* after any change; the diff is the "did it take effect?" answer. Tolerates a `404` on any route without aborting, because these endpoints are unverified. |
| `scripts/exposure-gate.sh` | Read-only pre-flight before opening a tunnel (Mode 4): reports `require-login`, `ip-filter`, proxy reachability, and key scoping, and prints the hardening checklist. Refuses to change anything — the decision is `omni-access-keys` Mode 06's. |

Both need `curl` and `jq`; export `OMNIROUTE_BASE_URL` and `OMNIROUTE_API_KEY` first (`http://`, per [R2](#r2--https-vs-http-on-localhost20128)). Field names carry fallbacks and report a missing field rather than silently zeroing it, because **no member documents a response schema** — after one successful run, replace them with the server's real names from `GET /api/openapi/spec`.

---

## Confidence and unverified claims

No live instance and no web access were available. Every endpoint below is a claim made by a generated member file, not something observed against a running server. **All request bodies are undocumented** — the members' `{}` placeholders are not schemas.

**High confidence** (structural facts about the files, or decisions this skill makes):

- The inventory of routes per member, and which members are empty stubs (`omni-tunnels`, `omni-webhooks`) — verifiable from the files themselves.
- `omni-usage-logs` being double-assigned across two families, and the R1 resolution — a scope decision, not a factual claim.
- R4 (host process vs embedded services), R6 (three compression surfaces), R10 (thinking vs money budget), R11 (driver vs limits) — these are scope splits, not claims about the world.
- That adopting the members' `https://` scheme would contradict three checked siblings — verifiable from those files.

**Medium confidence** (internally coherent, consistent with the checked siblings, not tested against a server):

- R2 (`http` by default) — supported by `omni-cli`'s curated `cli-serve` and by the absence of any documented default TLS configuration; contradicted by every example in all six of *these* members.
- R3 (the canonical env-var pair) — rests on `omni-cli`'s claim that the CLI reads `OMNIROUTE_BASE_URL` + `OMNIROUTE_API_KEY`, which it verified against the npm package.
- R5 (the two rotation workflows composing) — the routes and the procedure both exist in the corpus; whether the service key rotation actually invalidates clients at exactly the restart instant is inferred from "restarts the service to apply it", not observed.
- R9 (the two purges being separate, with a privilege split) — rests on the members' differing descriptions; "dashboard-only" is taken at face value.
- Route-level semantics recorded in Modes 1–3 — e.g. the Qdrant `apiKey` never being returned raw, `payload-rules` hot-reloading, `mcp-accessibility` floors folding back, `stop` being `SIGTERM` → 15 s → `SIGKILL`, the log ring buffer being 5 MB with a 15 s heartbeat, `auto-start` applying to the next boot. All are generator-rendered descriptions of server behaviour; treat each as "documented, unconfirmed" and verify against the spec or the running server before depending on it in production.
- The four service identities and packages (`9router`, `CLIProxyAPI`, `mux` as "coder/mux — local agent-orchestration daemon", `@maximhq/bifrost` downloading a Go binary on first run). Package names and one-line descriptions from generated docs; **current versions and current behaviour are not confirmed** — re-check `npm` before an `install`/`update`.

**Low confidence / unverified — do not state as fact:**

- **Any webhook route, payload, or event name.** Zero routes are mapped, and no other skill in the corpus mentions webhooks. `request.completed`, `provider.error`, and `budget.exceeded` are candidates, not facts; the last is only *plausibly* corroborated by `omni-budget-controls`' `429 budget_exceeded` / `X-Budget-Warning`. Discover the real surface from `GET /api/openapi/spec`.
- **Any REST tunnel surface, and the "custom" tunnel provider.** Only `cloudflare`, `tailscale`, and `ngrok` have commands (`omni-cli` Mode 15). Absence of a documented REST surface is not proof none exists.
- **Query/filter parameters for any `/api/usage/*` route** — the member's description promises filtering "by provider, model, time range, status, and cost" plus export, and shows no parameters. `omni-budget-controls` R6 flags the same gap. Do not write `?provider=…` by hand.
- **The exact response schemas of every route in this skill**, including the seven "plan 21" memory fields and the Qdrant embedding-model list. All are deferred to the OpenAPI spec.
- **Whether `POST /api/settings/require-login` takes its argument in the body, and what the empty `{}` in the members' examples actually means.** Before flipping it, confirm from the spec — a wrong guess on an auth toggle is how you lock yourself out.

---

## Dropped content, and why

| Dropped | Why |
|---|---|
| The ten `/api/usage/*` read routes and the usage-budget routes from `omni-usage-logs` | Already consumed by `omni-budget-controls`; re-documenting them would duplicate and eventually contradict (R1) |
| The per-route `curl` reproduction of all 30+ `omni-settings` routes | A grouped table is more useful than 30 near-identical blocks; the members' `{}` bodies carry no information |
| The tunnel provider reference (`ngrok` / Cloudflare / custom) as a route list | The member maps zero routes; the real commands are `omni-cli` Mode 15 (R7) |
| The webhook endpoint list | Nothing exists to list (R8) |
| The `Authentication` boilerplate repeated in all six members | Stated once, in [Prerequisites](#prerequisites-and-connection), including the session-cookie tier |
| The `See the full OpenAPI specification…` footer repeated in all six members | Promoted to a standing warning where it matters: in Prerequisites, in the script notes, and in Confidence |
