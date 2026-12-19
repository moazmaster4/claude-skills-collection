---
name: omni-access-keys
description: Manage credentials, authentication, and API-key security for OmniRoute (the omniroute gateway on port 20128). Decide which credential kind to use (admin password, session token, API key, or no-auth mode), issue and scope API keys with spending limits and expiration, rotate and revoke keys without locking yourself out, inspect device fingerprints for compromise detection, and harden a local or tunnel-exposed instance. Use whenever the user mentions an OmniRoute API key, Bearer token, session cookie, /api/auth/login or /api/auth/logout, /api/keys, REQUIRE_API_KEY, key scopes or rate limits or cost caps, key rotation or revocation, a leaked or compromised OmniRoute key, or getting 401 Unauthorized from OmniRoute.
version: 1.0.0
metadata:
  merged_from_family: omni-access-keys
  domain: devtools / credential & access management
  members_read: 2
  members:
    - omni-api-keys
    - omni-auth
  verified_against: "member files only; no web access available in this environment"
  sibling_skill: /root/skills_merged/omni-cli/SKILL.md
---

# omni-access-keys — OmniRoute credentials, auth, and API-key security

Merged from 2 members. Neither member is curated in the credential-management body — both are auto-generated endpoint references (`src/lib/agentSkills/generator.ts`), and `omni-auth` additionally carries a human-curated general *OmniRoute overview* block migrated from `skills/omniroute/SKILL.md`. Only the auth-relevant slice of that curated block survives here; the rest is owned by the sibling skill.

**Scope bargain with the sibling.** `omni-cli` owns the `omniroute` CLI command surface. This skill owns the **credential and auth layer**: which credential kind to reach for, what each one unlocks, and the security decisions around issuing, scoping, rotating, revoking, and exposing them. Where a task is better served by a command, this skill says so and points at the `omni-cli` mode number rather than duplicating the flag reference. Nothing here contradicts `omni-cli`; where the two members of this family disagreed with `omni-cli`, `omni-cli` won (see [R2](#r2--http-vs-https-on-localhost20128)).

---

## When to use

Use this skill when the user needs to:

- Authenticate to OmniRoute for the first time, or explain why a request returns `401`.
- Decide *which* credential to use: admin password, session/login token, API key, or no-auth mode.
- Issue an OmniRoute API key for a person, a script, an agent, or another machine — and scope it (allowed models, rate limit, cost ceiling, expiration).
- Rotate or revoke a key, especially without locking out every client that depends on it.
- Respond to a suspected compromise: identify what a key was used for, and from where.
- Harden an instance: whether `REQUIRE_API_KEY=false` is acceptable, and what changes the moment a tunnel is opened.
- Reason about the difference between the `/v1/*` (proxy/inference) surface and the `/api/*` (management) surface, and why they take different credentials.

**Do not use** for: the `omniroute` CLI flag reference (`omni-cli`), provider credentials such as an OpenAI or Anthropic key (`omni-cli` Mode 03), OAuth flows for providers (`omni-cli` Mode 04), or tunnel setup (`omni-cli` Mode 15). Those are the sibling's. This skill *references* them when a security decision depends on them.

---

## The credential model

Everything else in this skill follows from this. **Confidence: medium** — it is an inference from how the two members and the sibling use names, not a verified statement from upstream docs (see [Confidence](#confidence-and-unverified-claims)).

OmniRoute has **four** ways a request can be authenticated, and conflating them is the single most common cause of `401`.

| # | Credential | How obtained | What it unlocks | Where it is sent |
|---|---|---|---|---|
| 1 | **Admin password** | Set during `omniroute setup` (`--password` or `OMNIROUTE_SETUP_PASSWORD`) | Provisions the instance; exchanged for a session token at login | `POST /api/auth/login` body |
| 2 | **Session token / cookie** | `POST /api/auth/login` | The **management** surface: `/api/keys`, dashboard operations | `Authorization: Bearer <token>` **or** `Cookie:` |
| 3 | **API key** (`sk-...`) | Dashboard → API Manager, or `POST /api/keys` | By scope: proxy/inference at `/v1/*`, management at `/api/*` if it carries the `manage` scope | `Authorization: Bearer <sk-...>` |
| 4 | **No auth** | `REQUIRE_API_KEY=false` | Everything, with no challenge | nothing |

Two consequences that drive most of the runbooks below:

- **A key that works for `/v1/chat/completions` may be refused by `/api/keys`.** The proxy surface and the management surface are gated separately. Management endpoints want a session token, or an API key whose scope includes `manage`.
- **`/api/auth/login` is how you *get* a token, not something that already needs one.** See [R4](#r4--the-circular-login-example).

### Environment variables — three names for two values

The members use three different variable names for the base URL and three for the credential. This is the family's loudest contradiction. Resolution: [R1](#r1--five-environment-variable-names).

| Variable | Holds | Read by | Source |
|---|---|---|---|
| `OMNIROUTE_URL` | base URL | curl / REST workflows | `omni-auth` (curated) |
| `OMNIROUTE_BASE_URL` | base URL | the `omniroute` CLI | `omni-cli` (verified against npm) |
| `OMNIROUTE_KEY` | API key (`sk-...`) | curl `/v1/*` proxy calls | `omni-auth` (curated) |
| `OMNIROUTE_API_KEY` | API key | the `omniroute` CLI | `omni-cli` (verified against npm) |
| `OMNIROUTE_TOKEN` | session/login Bearer token | curl `/api/*` management calls | both members (generated) |

**Working rule:** export *both* name-pairs from the same shell so curl workflows and CLI workflows both work, and reserve `OMNIROUTE_TOKEN` for the management surface only.

```bash
export OMNIROUTE_URL="http://localhost:20128"
export OMNIROUTE_BASE_URL="$OMNIROUTE_URL"     # same value, CLI spelling
export OMNIROUTE_KEY="sk-..."                  # inference key
export OMNIROUTE_API_KEY="$OMNIROUTE_KEY"       # same value, CLI spelling
export OMNIROUTE_TOKEN="<session-token>"        # management token — leave empty until you log in
```

Note this environment's own convention if you are operating here: `/root/.bashrc` and `/root/.claude/settings.json` name the base URL and key directly. Same two values, yet another spelling — the reason the alias-pair rule above exists.

---

## Modes / frameworks

Each mode is credited to its source member. REST forms are the canonical output of this family; the CLI equivalent is given once per mode and then delegated to `omni-cli`.

### Mode 01 — Reachability probe before touching credentials
*Credited to: `omni-auth` (curated).*

```bash
curl "$OMNIROUTE_URL/api/health"        # → {"ok":true}
```

Deliberately sent **without** any header. This is the cheapest possible separation of "is the server up?" from "is my credential valid?" — if `/api/health` answers and your authenticated call still 401s, the problem is the credential, not the network. Use it before any rotation or revocation: rotating a key on an instance you cannot reach is how you lose the last working credential.

### Mode 02 — Login and session lifecycle
*Credited to: `omni-auth` (all endpoints: `POST /api/auth/login`, `POST /api/auth/logout`).*

```bash
# Obtain a session token (credentials go in the body — see R4 about the header)
curl -X POST "$OMNIROUTE_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "'"$OMNIROUTE_SETUP_PASSWORD"'"}'

# End the session
curl -X POST "$OMNIROUTE_URL/api/auth/logout" \
  -H "Authorization: Bearer $OMNIROUTE_TOKEN"
```

Login yields a **session token** and/or a **session cookie**; both are acceptable for the management surface — the members state "a valid Bearer token or session cookie." Choose one deliberately:

- **Bearer token** when scripting — it travels in a header, survives a redirect, and can be exported as `OMNIROUTE_TOKEN`.
- **Session cookie** when driving the dashboard in a browser — the cookie jar is handled for you, and `logout` invalidates it server-side.

**Always log out.** A session token left in `OMNIROUTE_TOKEN` outlives the shell that created it in any environment that persists env files. `logout` is the revocation primitive for kind 2 in the table above; it is the management-surface analogue of `DELETE /api/keys/{id}`.

**Request and response bodies are not enumerated by either member** — every payload in the generated sections is the placeholder `{}`. Derive the real fields from `GET /api/openapi/spec` or `docs/openapi.yaml` before sending a live request. Do not trust field names inferred here.

### Mode 03 — Issuing and scoping an API key
*Credited to: `omni-api-keys` (all endpoints).*

```bash
# List
curl "$OMNIROUTE_URL/api/keys" -H "Authorization: Bearer $OMNIROUTE_TOKEN"

# Create
curl -X POST "$OMNIROUTE_URL/api/keys" \
  -H "Authorization: Bearer $OMNIROUTE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'

# Inspect one
curl "$OMNIROUTE_URL/api/keys/$KEY_ID" -H "Authorization: Bearer $OMNIROUTE_TOKEN"

# Amend one (scope, limits, expiration — field names from the OpenAPI spec)
curl -X PATCH "$OMNIROUTE_URL/api/keys/$KEY_ID" \
  -H "Authorization: Bearer $OMNIROUTE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'

# Revoke
curl -X DELETE "$OMNIROUTE_URL/api/keys/$KEY_ID" -H "Authorization: Bearer $OMNIROUTE_TOKEN"
```

CLI equivalent: `omniroute keys add|list|show|usage|policy set|expiration list|revoke` — see `omni-cli` Mode 04, which also documents the policy flags `--rate-limit`, `--max-cost`, `--allowed-models`.

The scope axes OmniRoute exposes (from the `omni-api-keys` description, corroborated independently by `omni-cli` Mode 04):

| Axis | Controls | Failure if you skip it |
|---|---|---|
| **Scope** | which surfaces the key reaches (`proxy` vs `manage`) | A key meant for a chat client can mint new keys |
| **Allowed models** | which model ids the key may call | A key for a cheap model funds a premium one |
| **Rate limit** | requests per window | One runaway agent starves every other client |
| **Cost ceiling** | spend cap per key | A loop burns the whole provider budget |
| **Expiration** | hard TTL | A key handed to a contractor works forever |

These five axes are the entire substance of the [security decision rules](#security-decision-rules) below. **Confidence: medium-high** that the axes exist — two independent sources assert them — **low** that the REST payload field names are anything like what you would guess; read the spec.

### Mode 04 — Rotation and revocation without a lockout
*Credited to: `omni-api-keys` (concepts) + `omni-auth` (curated error handling).*

`omni-api-keys` advertises rotation in its description but exposes **no rotate endpoint** — only create, patch, and delete. Rotation is therefore a *procedure*, not a call.

REST form (four steps, ordered so that a failure at any step leaves you with a working key):

```bash
# 1. Create the replacement
NEW_ID=$(curl -s -X POST "$OMNIROUTE_URL/api/keys" \
  -H "Authorization: Bearer $OMNIROUTE_TOKEN" \
  -H "Content-Type: application/json" -d '{}' \
  | jq -r '.id')

# 2. Repoint every client at the new key — deploy first, verify second

# 3. Verify the new key actually authenticates before withdrawing the old one
curl -s -o /dev/null -w '%{http_code}\n' "$OMNIROUTE_URL/v1/models" \
  -H "Authorization: Bearer $NEW_KEY_VALUE"

# 4. Only now retire the old one
curl -X DELETE "$OMNIROUTE_URL/api/keys/$OLD_ID" -H "Authorization: Bearer $OMNIROUTE_TOKEN"
```

CLI form, preferred when available because it collapses steps 1 and 4 into one atomic operation with a grace window:

```bash
omniroute keys rotate "$OLD_ID" --grace-period 60000   # rotate + revoke old, 60s overlap
omniroute keys regenerate "$ID"                        # mint a fresh value for the same id
```

See `omni-cli` Mode 04. **Confidence: medium** on the flag names — delegate to `omniroute keys --help`.

The failure mode this mode exists to prevent is real and documented in the sibling's own failure ladder: `401` → check `keys list` to see whether the key is still active. If you revoked the only key first, you no longer have a credential that can list them.

### Mode 05 — Device fingerprints as a compromise signal
*Credited to: `omni-api-keys` (unique to this member — no equivalent in `omni-auth` or, for this purpose, in the sibling).*

```bash
curl "$OMNIROUTE_URL/api/keys/$KEY_ID/devices" -H "Authorization: Bearer $OMNIROUTE_TOKEN"
```

Returns the distinct devices observed using a key, as **masked IP + User-Agent fingerprints**, tracked by an in-memory device tracker. Two properties stated by the member and worth preserving:

- **IPs are masked before storage; the route never sees the raw client IP.** This is a privacy-by-design claim, and it has an operational cost: you get enough to distinguish two devices, not enough to geolocate or block one. Do not promise yourself an IP allowlist — the data does not support it.
- **The tracker is in-memory.** Restart the server and the fingerprint history is gone. For anything resembling an audit trail you must snapshot it yourself — that is what `scripts/device-diff.sh` does.

Use it as a **detection** signal, not a prevention control: a fingerprint you do not recognise on a key is grounds for immediate rotation under Mode 04. The bundled script diffs successive snapshots so "new device" becomes a repeatable check rather than an eyeballed list.

### Mode 06 — Hardening and the no-auth tradeoff
*Credited to: both members (identical auth boilerplate: "obtain a token via `POST /api/auth/login` or configure `REQUIRE_API_KEY=false` for local development").*

`REQUIRE_API_KEY=false` is the fourth credential kind: it removes the challenge entirely. It is a legitimate development convenience and a catastrophic production misconfiguration, and the difference is entirely about **who can reach the port**.

- **Loopback only** (`http://localhost:20128`, nothing else bound, no tunnel): acceptable. The trust boundary is the machine itself.
- **Tunnel open** — `omniroute tunnel create cloudflare|tailscale|ngrok` (`omni-cli` Mode 15): **not acceptable.** No-auth plus a public URL is a free-inference endpoint at your cost, with access to the management surface including `POST /api/keys`. If you must expose the instance, require a key *first* and scope it narrowly; the tunnel command does not do this for you.
- **Shared machine / CI with logged output**: no-auth is worse than a key, because a broad key still rate-limits and caps spend, while no-auth caps nothing.

The ordering is the decision rule: **close the exposure before you relax the auth, never the reverse.**

---

## Conflict resolutions

Each resolution is a decision rule. Apply it when the sources disagree.

### R1 — Five environment variable names
**Sources:** `omni-api-keys` uses `OMNIROUTE_TOKEN` for its `/api/keys` examples; `omni-auth`'s generated section uses `OMNIROUTE_TOKEN` too, but its curated block uses `OMNIROUTE_URL` + `OMNIROUTE_KEY` for `/v1/*` calls; `omni-cli` uses `OMNIROUTE_BASE_URL` + `OMNIROUTE_API_KEY`.

**Hypotheses:**
- **H1 (they are aliases, any name works anywhere):** *rejected.* The `omniroute` CLI — verified against the npm registry in the sibling — reads only `OMNIROUTE_BASE_URL` / `OMNIROUTE_API_KEY`. A consumer reads the name it was written against.
- **H2 (two credential *kinds*, and therefore two names):** *supported.* `OMNIROUTE_TOKEN` appears exclusively on `/api/*` management calls; `OMNIROUTE_KEY` appears exclusively on `/v1/*` proxy calls. Different surface, different credential, different name — not a naming accident.
- **H3 (the URL/KEY pair is a docs-generation drift from the CLI pair):** *partially supported.* For the base URL this is likely just two spellings of one value. For the credential it is H2.

**Rule (confidence: medium):** treat the base-URL pair (`OMNIROUTE_URL` / `OMNIROUTE_BASE_URL`) as one value under two names, and the credential pair as **two different credentials**: `OMNIROUTE_KEY` = an API key for inference, `OMNIROUTE_TOKEN` = a session/management token. Export both spellings of the URL and key; never put a session token in `OMNIROUTE_KEY` or an inference-only key in `OMNIROUTE_TOKEN` — the latter produces a persistent, misleading `401` on `/api/keys` that looks like a broken server.

### R2 — http vs https on localhost:20128
**Sources:** every curl example in both members uses `https://localhost:20128`; the curated `omni-auth` block uses `$OMNIROUTE_URL` set to `http://localhost:20128`.

**Rule (confidence: medium-high):** use **`http://`** against a default local instance. The server listens in plain HTTP unless it was started with TLS (`omniroute serve --tls-cert/--tls-key`, `omni-cli` Mode 01); every `https://localhost:20128` example in these members fails against a default install. This is the same resolution as `omni-cli` R2, restated here because the members of *this* family are the ones carrying the wrong scheme — adopting it would contradict the sibling.

### R3 — Scope of the curated block in `omni-auth`
**Sources:** `omni-auth`'s migrated block is a general OmniRoute landing page — model discovery (`/v1/models/*`), capability and CLI skill link tables, combos, RTK compression, differentiators. All of it overlaps `omni-cli` Modes 05, 06, 13 and the sibling's skill tables.

**Rule (confidence: high — a scope decision, not a factual dispute):** keep only the auth-relevant slice: the env-var setup, the `/api/health` probe, and the `401` row of the error table. Delegate the rest to `omni-cli`. Reason: the assignment of this skill is credential *concepts* and security *logic*, and a merged file that also reproduces the model catalog would contradict the sibling the moment either changes.

### R4 — The circular login example
**Sources:** `omni-auth` shows `POST /api/auth/login` with an `Authorization: Bearer $OMNIROUTE_TOKEN` header — i.e. logging in requires already being logged in.

**Hypotheses:**
- **H1 (login genuinely requires a bootstrap token):** *refuted by the surrounding docs.* OmniRoute has an **admin password**, not a pre-existing token: `omniroute setup --password`, `OMNIROUTE_SETUP_PASSWORD`, and `omniroute reset-password` (all in `omni-cli` Mode 02). Login is where that password is exchanged.
- **H2 (the generator stamps an auth header on every endpoint uniformly):** *supported.* Both members carry the identical sentence "All requests require a valid Bearer token or session cookie", printed verbatim above every endpoint including login and logout — the signature of a template, not per-endpoint analysis.
- **H3 (login accepts either a password in the body or an existing token for re-auth):** *unverifiable, but harmless to plan for.*

**Rule (confidence: medium):** send credentials in the **body**, not the header, as shown in Mode 02. Treat the `Authorization` header on the login example as boilerplate, not a requirement. Before writing a login call for real, confirm the body field names (`username`/`password`? `email`?) from `GET /api/openapi/spec` — the members' `{}` placeholder gives you nothing, and the names in Mode 02 are illustrative.

### R5 — Description promises the body does not deliver
**Sources:** `omni-api-keys`'s description promises "Control per-key scopes, spending limits, and expiration" and "rotate", but every payload is `{}` and there is no rotate endpoint.

**Rule (confidence: high — a gap, not a lie):** the **concepts** are real — independently corroborated by `omni-cli` Mode 04 (`keys policy set --rate-limit --max-cost --allowed-models`, `keys expiration list`, `keys rotate`). The **REST payload shapes** are undocumented by this family. Keep the five scope axes as decision inputs; never assert a field name. Derive shapes from the OpenAPI spec, or use the CLI, which exposes them as flags.

### R6 — Two `401`s with two different fixes
**Sources:** `omni-auth` (curated) says `401 → set/refresh OMNIROUTE_KEY`, referring to `/v1/*` calls. `omni-api-keys` implies `401` on `/api/keys` means the management token is wrong.

**Rule (confidence: medium-high):** diagnose by surface, because the fix differs:

| Surface | Symptom | Fix |
|---|---|---|
| `/v1/*` (chat, models, embeddings) | `401` | inference key: `OMNIROUTE_KEY` wrong, expired, or revoked → re-issue from Dashboard → API Manager |
| `/api/*` (keys, auth, management) | `401` | management credential: session token expired or absent → re-login (`POST /api/auth/login`), or the key lacks the `manage` scope |
| both | `401` | the instance is not the one you think — re-check `OMNIROUTE_URL` |

Triage with the Mode 01 health probe first: if `/api/health` answers and both surfaces 401, it is a credential problem; if it does not answer, it is a server problem and no amount of key work will help.

---

## Step-by-step procedure

A generic runbook for any credential task in this family.

1. **Probe before you touch anything.** `curl "$OMNIROUTE_URL/api/health"` (Mode 01). No answer → server problem; stop and see `omni-cli` Mode 01 / its failure ladder.
2. **Identify the surface and the credential kind.** Is the call `/v1/*` (needs an API key) or `/api/*` (needs a session token or a `manage`-scoped key)? This single question resolves most `401`s — see R6.
3. **Establish state before changing anything.** `GET /api/keys` with `jq` — record which keys exist, their ids, scopes, and expirations. You need this to prove the change worked and to recover from a mistake.
4. **Check the exposure before you relax auth.** Is there a tunnel open (`omniroute tunnel list`, `omni-cli` Mode 15)? If yes, `REQUIRE_API_KEY=false` is not available to you no matter how local the instance feels. See Mode 06.
5. **Prefer the least-privileged credential that works.** Session token for a management session; a narrowly scoped key for a client; no-auth for nothing reachable beyond loopback.
6. **Make the change in the safe order.** For issuance: create → scope → verify → hand out. For rotation: create → redeploy clients → verify new → retire old (Mode 04). Never retire the only working credential before its replacement is proven.
7. **Verify by doing real work with the new credential**, not just by reading it back: an authenticated `GET /v1/models` for an inference key, an authenticated `GET /api/keys` for a management one. A key can exist and still be scoped too tightly to be useful.
8. **Log out or revoke what you no longer need.** `POST /api/auth/logout` for sessions, `DELETE /api/keys/{id}` for keys. Snapshots and env exports created during this runbook contain secrets — delete them or move them out of any shared path.

### Failure ladder

| Symptom | First action | Then |
|---|---|---|
| `/api/health` does not answer | server is down | `omniroute` / `omniroute serve` (`omni-cli` Mode 01) |
| `401` on `/v1/*` only | `OMNIROUTE_KEY` wrong/expired | re-issue from Dashboard → API Manager; check `keys expiration list` |
| `401` on `/api/*` only | session token expired or missing | `POST /api/auth/login`; or key lacks `manage` scope |
| `401` on both | wrong instance | confirm `OMNIROUTE_URL`; a tunnel URL is not `localhost:20128` |
| `401` immediately after rotation | old key revoked before clients were repointed | re-issue under Mode 04; you still have the management token, so you are not locked out |
| `403` where you expected `401` | credential is valid but lacks the scope | `PATCH /api/keys/{id}` to widen scope — deliberately, not by default |
| Login returns `400` | body field names differ from Mode 02's illustrative ones | read `GET /api/openapi/spec` for the real schema |
| Device list is empty after a restart | tracker is in-memory | expected (Mode 05); rebuild from your snapshot, and treat history as unrecoverable |
| New key authenticates but calls fail | allowed-models list excludes the model | narrow scope *to* the intended model, not back out to all |

---

## Security decision rules

These are the load-bearing judgements this skill exists to hold. Each is stated so it can be applied without re-deriving it.

1. **Least privilege is the default, not the opt-in.** Every key gets a scope, an allowed-models list, a rate limit, and a cost ceiling at creation time. A key issued without them is a key that can mint keys, call the most expensive model, and spend without bound. Widening later is a deliberate act with a reason attached.
2. **Every credential given to an automated actor expires.** Agents, scripts, CI runners, and other machines get a hard TTL. Humans can re-authenticate; a forgotten loop cannot. Check `keys expiration list` on a cadence rather than waiting for a failure.
3. **Expiration is a scheduled rotation, never a surprise outage.** Track TTLs and rotate under Mode 04 *before* they lapse; an expired key and a revoked key are indistinguishable to the client.
4. **Rotate on suspicion, revoke on confirmation.** An unrecognised device fingerprint (Mode 05) warrants rotation with a grace window. Confirmed exfiltration — the key value in a public place, a log, or a repo — warrants immediate `DELETE /api/keys/{id}`, accepting the client outage.
5. **Never revoke the only working credential.** Order is always create → redeploy → verify → retire. The cost of a brief overlap is a grace period; the cost of the reverse is a lockout.
6. **Secrets never travel as argv.** Keys and passwords on the command line land in the process table and shell history. Use environment variables, `--stdin`, or a file — the same rule as `omni-cli` R8, applied here because this is the skill where the secret is the object of the operation.
7. **Revealing a key is a write, not a read.** `omniroute keys reveal <id>` prints the full value; key listings and `GET /api/keys/{id}` responses are the same class of output. Redirect to a file or a `jq` field, never into a shared log, a terminal transcript, or a paste.
8. **No-auth is a function of network exposure.** `REQUIRE_API_KEY=false` is safe on loopback and unsafe the instant a tunnel exists. Close the exposure before you relax the auth (Mode 06).
9. **Encrypted-at-rest credentials need their own key management.** Provider keys live in SQLite in encrypted columns; losing `STORAGE_ENCRYPTION_KEY` means re-entering every one of them (`omniroute reset-encrypted-columns --force`, `omni-cli` Mode 02 — destructive, last resort). Back the key up before you need to.
10. **Exports must be stripped.** Shipping a config bundle? Use `contexts export --no-secrets` (`omni-cli` R7). A bundle that contains live keys is a leak you mailed to yourself.

---

## Output format

When this skill drives a task, report results in this shape:

```text
STATUS: ok | degraded | failed
CRED:   <which credential kind was involved, and which surface>
CHECKS: <what was verified, each with its evidence — probe result, HTTP code, key id>
CHANGED: <idempotent list of what was issued, scoped, rotated, or revoked, by id>
EXPOSURE: <loopback | tunnel | unknown> — required before judging any no-auth decision
NEXT:    <one recommended action, or "none">
```

For machine-readable handoff, ask for JSON and surface only the fields that matter:

```bash
# All keys, reduced to what a rotation decision needs
curl -s "$OMNIROUTE_URL/api/keys" -H "Authorization: Bearer $OMNIROUTE_TOKEN" \
  | jq '.[] | {id, scope, expiresAt, maxCost, active}'
```

Never let a full key value reach the output. If a downstream consumer needs the value, write it to a file with restrictive permissions and report the path, not the contents.

---

## Bundled scripts

Copied into this skill so it is self-contained. All are plain POSIX-ish shell and need `jq`; all read `$OMNIROUTE_URL` and `$OMNIROUTE_TOKEN`.

| Script | Purpose | Source |
|---|---|---|
| `scripts/key-audit.sh` | Inventory every key and flag the ones that are expired, near expiry, over their cost ceiling, or unscoped. | derived from `omni-api-keys` scope axes + `omni-auth` error handling |
| `scripts/rotate-with-grace.sh` | Create a replacement key, verify it authenticates, and only then revoke the old one. | derived from `omni-api-keys` create/delete + the lockout risk in `omni-auth`'s 401 handling |
| `scripts/device-diff.sh` | Snapshot a key's device fingerprints and diff against the previous snapshot to surface new ones. | derived from `omni-api-keys` `/api/keys/{id}/devices` |

The scripts defend the three failure modes this family cannot afford: an unscoped or expired key going unnoticed, a rotation that revokes first and verifies second, and an in-memory device history that silently vanishes on restart.

---

## Confidence and unverified claims

No web access was available for this merge; nothing here was checked against upstream OmniRoute documentation or a running instance. Everything is derived from the two member files plus the already-merged `omni-cli` sibling.

**High confidence** (stated by the members, or structural facts about the files):

- The endpoints exist as written: `/api/auth/login`, `/api/auth/logout`, `/api/keys`, `/api/keys/{id}`, `/api/keys/{id}/devices`. Both members list them explicitly.
- `http` is the default scheme (R2) — consistent with `omni-cli`'s verified default and contradicted only by these members' own generated examples.
- `omni-auth`'s curated block contains the `/api/health` probe and the `OMNIROUTE_URL`/`OMNIROUTE_KEY` pair exactly as reproduced.
- R5 and R3 are observations about the files, not claims about the world.

**Medium confidence** (internally coherent and corroborated by an independent source, but not tested):

- **The four-kind credential model.** Strongly implied by which variable names appear on which surface, and by the sibling's statement that management endpoints need "a dashboard session, the loopback CLI token, or an API key with the `manage` scope". Treat it as the best available model, and let an observed `403`/`401` pattern correct it.
- **R1's two-credential reading** of `OMNIROUTE_KEY` vs `OMNIROUTE_TOKEN`. The alternative — one credential, five names — cannot explain why the two names never appear on the same surface.
- **R4** (the login header is generator boilerplate). Supported by the verbatim repetition of the auth sentence above every endpoint and by the admin-password surface in `omni-cli` Mode 02, but not confirmed against the spec.
- **The five scope axes exist** (scope, allowed models, rate limit, cost ceiling, expiration) — two independent sources. Their **REST field names are unknown**.
- The CLI equivalents quoted in each mode (`keys rotate --grace-period`, `keys policy set --rate-limit --max-cost --allowed-models`, `keys expiration list`) come from `omni-cli`, which itself could not test them against the binary; confirm with `omniroute keys --help`.

**Low confidence / unverified — do not assert as fact:**

- **Any request or response body field name.** Both members ship the placeholder `{}` for every payload, including login. The `{"username": ..., "password": ...}` body in Mode 02 is illustrative. Always derive from `GET /api/openapi/spec` or `docs/openapi.yaml`.
- **The `manage` scope name.** It comes from `omni-cli` Mode 18's description of management auth, not from an enumerated scope list. The real scope identifiers may differ.
- **Device-fingerprint semantics.** "Masked IP + User-Agent" and "in-memory tracker" are stated by `omni-api-keys`, but the masking granularity, fingerprint stability across User-Agent version bumps, and whether devices survive a server restart under any configuration are unknown — assume the pessimistic reading the member implies (nothing survives).
- **The `/api/keys` response shape** — field names like `id`, `scope`, `expiresAt`, `maxCost`, `active` in the output-format example are placeholders for `jq` to target. Verify them before the script depends on them.
- **Any OmniRoute version.** This skill pins no version; `omni-cli` verified `3.8.50` against npm, and endpoints or scope names may have moved since.
- **Whether `POST /api/auth/login` also issues a cookie alongside the token.** The members say "Bearer token **or** session cookie", which reads as alternatives but may mean both are returned together. Do not assume either.

---

## Dropped content, and why

- **The capability-skill and CLI-skill link tables** from `omni-auth`'s curated block (12 + 5 GitHub raw URLs to `omniroute-chat`, `omniroute-image`, `omniroute-cli`, …). Owned by `omni-cli`; duplicating them here would drift the moment either file changes. See R3.
- **The `/v1/models`, `/v1/models/image`, `/v1/models/tts`, … discovery block.** Model catalog is `omni-cli` Mode 05.
- **The differentiators section** (auto-fallback, RTK, Caveman, MCP+A2A, memory, guardrails). Product marketing, not credentials, and covered by the sibling.
- **Three of the four error codes** in `omni-auth`'s table (`400 Invalid model format`, `503 Provider circuit open`, `429`). These are routing/resilience failures — `omni-cli` Modes 05 and 11 own them. Only `401` is a credential event, and it survives as R6.
- **The duplicated auth boilerplate** ("All requests require a valid Bearer token or session cookie…") printed identically in both members. Stated once, in the credential model.
- **The generator marker** `<!-- generated by src/lib/agentSkills/generator.ts; manual edits will be overwritten -->`. An artifact of the source pipeline, not guidance for the merged file.
- **The `https://localhost:20128` forms.** Wrong against a default install per R2; every example was rewritten to `$OMNIROUTE_URL` with `http://`.
