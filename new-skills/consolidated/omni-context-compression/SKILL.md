---
name: omni-context-compression
description: Cut OmniRoute token spend and context bloat by managing the LLM response cache and the compression pipeline (RTK for command output, Caveman for prose, stacked for both). Read cache statistics and clear them, choose and tune a compression engine, preview savings on a real payload before enabling, import and test RTK filter files, and recover redacted RTK raw output. Use when the user mentions cache hit rate or cache clearing, token budgets or context window exhaustion, prompt compression, RTK or relevance-token-killing, Caveman compression or caveman intensity, stacked compression, compressed tokens, savings_pct, context engineering, or wants to shrink what a coding agent sends upstream without changing the code.
version: 1.0.0
metadata:
  merged_from_family: omni-context-compression
  domain: devtools / context & token economics
  members_read: 3
  members:
    - omni-cache
    - omni-compression
    - omni-context-rtk
  complementary_to: omni-cli
  relationship: |
    Owns cache/compression/context CONCEPTS and decision logic plus the REST endpoints the
    CLI does not surface (/api/cache*, /api/compression/*, /api/context/rtk/*). The CLI flag
    reference lives in omni-cli Mode 13. No contradictions with omni-cli are permitted.
---

# omni-context-compression — cache, compression, and context economics

Merged from three members. Only one (`omni-compression`) carries human-curated content; the
other two are auto-generated REST endpoint lists. The curated content is the source of every
decision rule here, and where it disagrees with the generated blocks the curated content wins —
each disagreement is recorded in [Conflict resolutions](#conflict-resolutions).

---

## When to use

Use this skill when the user needs to do any of the following against a running OmniRoute server:

- See how much the response cache is saving, or clear cached entries / reset cache statistics.
- Reduce token consumption: pick a compression engine, or tune the one already running.
- Preview what compression will do to a *real* payload before committing to it.
- Recover context: something got compressed away and needs to be read back.
- Import, validate, or test an RTK filter file (TOML schema v1).
- Tune Caveman intensity, pick a language pack, or manage custom compression rules.
- Trim verbose browser / Playwright MCP accessibility-tree output.
- Reason about a token budget or a context window that keeps filling up.

**Do not use** for the CLI command surface — that is `omni-cli` Mode 13 (`omniroute compression …`,
`omniroute context-eng …`). This skill is the *why* and the REST layer; that one is the *how*.
See [Scope boundary with omni-cli](#scope-boundary-with-omni-cli).

**Do not use** for routing strategies named `context-relay` or `context-optimized` — those are
combo strategies in `omni-cli` Mode 05, not compression settings.

---

## Prerequisites

- A running OmniRoute server (default `http://localhost:20128`). Start and diagnose it with
  `omni-cli`: `omniroute status`, `omniroute doctor`.
- Auth: a Bearer token or session cookie, obtained via `POST /api/auth/login`. For purely local
  work, `REQUIRE_API_KEY=false` removes the requirement.

```bash
export OMNIROUTE_BASE_URL="http://localhost:20128"
export OMNIROUTE_API_KEY="sk-..."
```

`curl` examples below use `$OMNIROUTE_BASE_URL`. If your shell still exports the older
`$OMNIROUTE_URL` / `$OMNIROUTE_KEY` / `$OMNIROUTE_TOKEN` names used by the source members, source
`scripts/env-shim.sh` first — see [C2](#c2--three-different-env-var-names).

---

## The mental model: three levers, one trade-off

Everything in this family trades *fidelity* for *tokens*. Know which lever you are pulling.

| Lever | What it does | Reversible? | Fidelity risk |
|---|---|---|---|
| **Cache** (`omni-cache`) | Stores provider responses and replays them. Saves nothing on the first request; saves everything on the repeat. | Yes — `DELETE /api/cache` (see C5) | None. This is the only *lossless* lever. |
| **Compression** (`omni-compression`) | Rewrites the payload *before* it is forwarded. Saves tokens on every request, including the first. | Yes — `PUT /api/settings/compression {"enabled": false}` | Real. Aggressive modes can remove content the model needed. |
| **RTK raw-output retention** (`omni-context-rtk`) | Keeps the redacted original so you can audit what compression threw away. | n/a | Mitigation for the row above. |

**The single most important rule:** exhaust the cache before compression. If the same request
repeats, caching wins at zero fidelity cost. Turn to compression when payloads are *novel and
large* — terminal/build/test output, long chat history, MCP tool results — not when they merely
repeat. A wrong cache config burns money on identical requests; a wrong compression config
silently degrades output quality. The first is visible in stats, the second is not.

---

## Engines — what to choose and when

*Credited to: `omni-compression` (curated).*

OmniRoute compresses token payloads transparently before forwarding to providers. No code changes
are required — set it once and it applies to every request.

| Engine | Best for | Documented typical savings |
|---|---|---|
| **RTK** (relevance-token-killing) | Terminal / build / test / git output | 60–90% |
| **Caveman** | Human prose, chat history | 46% input |
| **Stacked** (`rtk → caveman`) | Mixed coding sessions | 78–95% |
| **MCP accessibility filter** | Browser / accessibility tool results | 60–80% |

**Savings figures are vendor-documented, not independently measured.** See
[Confidence and unverified claims](#confidence-and-unverified-claims). Always verify against your
own payload with a [preview](#mode-04--preview-before-you-commit) before believing any of them.

### Decision rules

- **Pure terminal / CI output?** RTK. It is built for the structure of tool output and it is the
  single biggest win on the most common agent payload.
- **Chat history, docs, natural language?** Caveman. Its language packs keep prose readable in
  pt-BR, es, de, fr, ja.
- **A coding agent that emits both?** Stacked, in that order — `["rtk", "caveman"]`. RTK first
  strips the structural noise, Caveman then works on what remains. Reversing the pipeline is not
  documented and is not supported by the error set; keep the documented order (C6).
- **Browser / Playwright MCP agent?** The accessibility filter, which is enabled by default. Most
  users should leave it on and tune thresholds rather than disable it.
- **Unsure?** Preview each engine on a real captured payload and compare `savings_pct` — see
  Mode 04 and `scripts/compression-preview.sh`.

---

## Modes / frameworks

### Mode 01 — Cache inspection and clearing

*Credited to: `omni-cache`. These REST endpoints are not surfaced by `omni-cli`.*

```bash
# Summary
curl "$OMNIROUTE_BASE_URL/api/cache" -H "Authorization: Bearer $OMNIROUTE_API_KEY"

# Detailed statistics for all cache layers
curl "$OMNIROUTE_BASE_URL/api/cache/stats" -H "Authorization: Bearer $OMNIROUTE_API_KEY"

# Clear all cached responses
curl -X DELETE "$OMNIROUTE_BASE_URL/api/cache" -H "Authorization: Bearer $OMNIROUTE_API_KEY"

# Clear cache statistics only (the counters, not the entries)
curl -X DELETE "$OMNIROUTE_BASE_URL/api/cache/stats" -H "Authorization: Bearer $OMNIROUTE_API_KEY"
```

**Read before you clear.** Both `DELETE` calls are irreversible and neither asks for confirmation.
Always capture `GET /api/cache/stats` first so the "before" numbers survive — see the bundled
`scripts/cache-report.sh`, which reads-then-clears in one invocation.

See [C5](#c5--clearing-the-cache-vs-clearing-the-statistics) for which delete to use.

### Mode 02 — Choose and apply a compression engine

*Credited to: `omni-compression` (curated).*

```bash
# Current settings
curl "$OMNIROUTE_BASE_URL/api/settings/compression" -H "Authorization: Bearer $OMNIROUTE_API_KEY"

# Enable RTK (best for coding agents)
curl -X PUT "$OMNIROUTE_BASE_URL/api/settings/compression" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{ "mode": "rtk", "enabled": true }'

# Enable stacked (maximum savings)
curl -X PUT "$OMNIROUTE_BASE_URL/api/settings/compression" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{ "mode": "stacked", "enabled": true, "stackedPipeline": ["rtk", "caveman"] }'

# Enable Caveman (prose / chat)
curl -X PUT "$OMNIROUTE_BASE_URL/api/settings/compression" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{ "mode": "standard", "enabled": true }'

# Disable
curl -X PUT "$OMNIROUTE_BASE_URL/api/settings/compression" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" \
  -d '{ "enabled": false }'
```

**Valid mode values** (from the documented `400 invalid mode` error): `off`, `lite`, `standard`,
`aggressive`, `ultra`, `rtk`, `stacked`. Note the enum is flat — Caveman *intensities* and engine
*selectors* share one namespace. See [C7](#c7--caveman-intensity-vs-compression-mode-a-shared-enum).

### Mode 03 — Tune Caveman

*Credited to: `omni-compression` (curated).*

Intensities, weakest to strongest:

| Intensity | When |
|---|---|
| `lite` | Safe — when you are not sure the model can absorb loss |
| `standard` | Balanced — default choice for prose |
| `aggressive` | Long sessions, context pressure |
| `ultra` | Context recovery — last resort before the request fails outright |

Language-aware rules (pt-BR, es, de, fr, ja):

```bash
curl -X PUT "$OMNIROUTE_BASE_URL/api/settings/compression" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{ "mode": "standard", "cavemanConfig": { "language": "pt-BR", "autoDetectLanguage": true } }'
```

Discover what is available:

```bash
curl "$OMNIROUTE_BASE_URL/api/compression/language-packs" -H "Authorization: Bearer $OMNIROUTE_API_KEY"
curl "$OMNIROUTE_BASE_URL/api/compression/rules"        -H "Authorization: Bearer $OMNIROUTE_API_KEY"
```

**Rule of thumb:** escalate intensity only when a symptom forces you — rising cost, or context
errors. Do not run `ultra` prophylactically; it is documented as a recovery mode, not a default.

### Mode 04 — Preview before you commit

*Credited to: `omni-compression` (curated). This is the highest-value habit in the whole family.*

```bash
curl -X POST "$OMNIROUTE_BASE_URL/api/compression/preview" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "rtk",
    "text": "$ npm test\n> jest\n\nPASS src/a.test.ts (2.1s)\nPASS src/b.test.ts (1.8s)\n..."
  }'
```

The response carries `compressed`, `original_length`, `compressed_length`, and `savings_pct`.
Read `compressed` — savings that destroys meaning is not savings. The bundled
`scripts/compression-preview.sh` runs every mode over a real file and tabulates the results.

The same preview exists inside the RTK surface as `POST /api/context/rtk/test`. The two are
related but not identical — see [C8](#c8--two-preview-endpoints).

### Mode 05 — MCP accessibility-tree filter

*Credited to: `omni-compression` (curated).*

When OmniRoute proxies browser/Playwright MCP tools, it compresses verbose accessibility-tree
results automatically. **Enabled by default.** Tune rather than disable:

```bash
curl -X PUT "$OMNIROUTE_BASE_URL/api/settings/compression" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "mcpAccessibility": {
      "enabled": true,
      "collapseThreshold": 30,
      "maxTextChars": 50000
    }
  }'
```

| Setting | Meaning | Default |
|---|---|---|
| `collapseThreshold` | Collapse sibling lines once a pattern repeats ≥ N times | 30 |
| `maxTextChars` | Hard truncate after N chars, with a navigation hint appended | 50000 |

**Raise `collapseThreshold`** if the model starts navigating to the wrong element (too much of the
tree was folded away). **Raise `maxTextChars`** if page targets go missing. Lower them if cost
spikes on pages you mostly ignore.

### Mode 06 — RTK filters and raw output

*Credited to: `omni-context-rtk`. These REST endpoints are not surfaced by `omni-cli`.*

```bash
# Current RTK configuration
curl "$OMNIROUTE_BASE_URL/api/context/rtk/config" -H "Authorization: Bearer $OMNIROUTE_API_KEY"

# Filters + load diagnostics
curl "$OMNIROUTE_BASE_URL/api/context/rtk/filters" -H "Authorization: Bearer $OMNIROUTE_API_KEY"

# Validate or install a TOML schema v1 filter file
curl -X POST "$OMNIROUTE_BASE_URL/api/context/rtk/import" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{}'

# Preview RTK compression on text
curl -X POST "$OMNIROUTE_BASE_URL/api/context/rtk/test" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{}'

# Read back retained, redacted raw output by id
curl "$OMNIROUTE_BASE_URL/api/context/rtk/raw-output/{id}" -H "Authorization: Bearer $OMNIROUTE_API_KEY"
```

The three request bodies are shown as `{}` in the source member — the member itself defers to the
OpenAPI spec at `GET /api/openapi/spec` or `docs/openapi.yaml` for their real shapes. **Do not
guess them.** Fetch the spec first, or use the CLI surface in `omni-cli` Mode 13
(`omniroute context-eng add`, `context-eng test`, `context-eng raw-output <id>`), which supplies
the flags.

The correct starting point for a new filter file is to **clone an existing one**: read
`GET /api/context/rtk/filters`, copy the shape of a filter already loaded, then validate via
`import`. Do not hand-write a TOML schema v1 file from `templates/rtk-filter.toml` and assume it
validates — that template is a scaffold whose field names are unverified.

`raw-output/{id}` returns **retained, redacted** output. Redaction is the point of the retention —
the stored copy is not a byte-identical original. Treat it as an audit trail for "what did RTK
throw away", not as a backup. Where the `{id}` comes from is not documented by the member; obtain
it from the test/import response or from request logs.

### Mode 07 — Via MCP

*Credited to: `omni-compression` (curated).*

```
omniroute_compression_status     → current settings + savings analytics
omniroute_compression_configure  → update mode/threshold/language
omniroute_set_compression_engine → switch engine at runtime
```

Prefer these over raw `curl` when driving another agent — they keep the call typed and avoid
hand-building JSON bodies.

---

## Conflict resolutions

Each resolution is a decision rule. Apply it when the sources disagree.

### C1 — `https://` vs `http://` on localhost:20128
**Sources:** all three members render every example as `https://localhost:20128`. `omni-cli` R2
resolves the same question the other way: the server defaults to plain HTTP and enables TLS only
via `--tls-cert` / `--tls-key`.

- **H1 (members target TLS installs):** *rejected* — the same files recommend `REQUIRE_API_KEY=false`
  for local development, which is a plain-HTTP setup.
- **H2 (generator template hardcodes `https://`):** *supported* — all three are emitted by the
  same generator and use the identical string verbatim, including in the unmodified header block.
- **H3 (server listens on both):** no member documents dual-stack, and nothing supports it.

**Rule (confidence: medium-high):** use **`http://`** against a default local instance, per
`omni-cli` R2. The `https://localhost:20128` examples in these members will fail against a default
install. Use `https://` only when TLS was explicitly enabled. This skill adopts `omni-cli`'s
resolution rather than contradicting it.

### C2 — Three different env var names
**Sources:** `omni-cache` and `omni-context-rtk` use `$OMNIROUTE_TOKEN`; the curated block in
`omni-compression` uses `$OMNIROUTE_URL` + `$OMNIROUTE_KEY`. `omni-cli` (verified against the npm
registry) uses `OMNIROUTE_BASE_URL` + `OMNIROUTE_API_KEY`.

- **H1 (older release's names):** *supported* — the curated block is explicitly
  "Migrated from skills/omniroute-compression" and links the upstream repo, so it predates the
  CLI generation pass.
- **H2 (separate REST-API vars vs CLI vars):** *rejected* — both hit the same server and the same
  routes; separate namespaces would serve no purpose.
- **H3 (all names are accepted aliases):** plausible but **unverified** by any member.

**Rule (confidence: medium):** the canonical pair is **`OMNIROUTE_BASE_URL`** and
**`OMNIROUTE_API_KEY`** — matching `omni-cli`, which is the verified surface. If only the legacy
names are exported in your shell, source `scripts/env-shim.sh` to map them; never hardcode a third
name into a new script.

### C3 — Three compression configuration surfaces
**Sources:** `omni-compression` curated writes `PUT /api/settings/compression {mode, enabled,
stackedPipeline, cavemanConfig, mcpAccessibility}`. `omni-context-rtk` writes
`PUT /api/context/rtk/config`. `omni-cli` R4 documents the CLI equivalents and splits them by
layer: `compression …` for engine choice, `context-eng …` for pipeline budget/reserve/shrink and
the RTK filter set.

- **H1 (they are aliases of one document):** *rejected* — the routes differ and the field sets
  differ; two PUT endpoints racing on one object would be a design defect.
- **H2 (they are layered):** *supported* — `/api/settings/compression` selects the *engine* and
  its global behaviour; `/api/context/rtk/*` configures the RTK engine's *internals* (filters,
  TOML import, raw-output retention). The naming alone separates "settings" from "context/rtk".
- **H3 (one is deprecated):** unsupported either way.

**Rule (confidence: medium):** split by layer, consistent with `omni-cli` R4.
- **Use `/api/settings/compression` (or `omniroute compression set --mode …`) when** choosing or
  previewing an engine, toggling compression, or setting Caveman intensity / language /
  accessibility thresholds.
- **Use `/api/context/rtk/*` (or `omniroute context-eng …`) when** tuning the RTK engine itself —
  filter sets, TOML import, per-filter load diagnostics, raw-output recovery.
They are complementary, not competing.

### C4 — `omni-cache`'s frontmatter promises more than it documents
**Sources:** `omni-cache`'s description says it manages "TTL policies" and
"semantic-similarity caching thresholds". Its body documents **four endpoints only** — read/clear
cache, read/clear statistics. No TTL or similarity endpoint appears. `omni-compression` and
`omni-context-rtk` likewise advertise "context relay settings" and "context transformation
pipelines" in their descriptions while documenting no such endpoint.

- **H1 (the endpoints exist but the generator omitted them):** possible — the generated body only
  covers routes mapped to that family, so unmapped routes would be invisible here.
- **H2 (the descriptions are aspirational marketing text):** *supported* — three members in a row
  describe capabilities their own bodies cannot exercise, which is a description-vs-body mismatch,
  not a documented feature.

**Rule (confidence: high that the documented surface lacks them; low that they do not exist):**
treat TTL and semantic-similarity configuration as **unverified**. Do not invent endpoints or
request bodies for them. If the task needs them, fetch `GET /api/openapi/spec` and search for
`cache` routes; if none exist, the feature is not reachable through this surface. This is the same
class of gap `omni-cli` R9 records for `config-codex-cli`'s missing seven profiles.

### C5 — Clearing the cache vs clearing the statistics
**Sources:** `omni-cache` documents both `DELETE /api/cache` ("Clear all caches") and
`DELETE /api/cache/stats` ("Clear cache statistics") with no guidance on when to use which.

**Rule (confidence: medium):** the two deletes have different blast radius and **must not be
confused**.
- **`DELETE /api/cache`** drops the cached *responses*. This is the destructive one: the next
  identical request re-hits the provider and re-spends tokens. Use it when entries are stale or
  contaminated — e.g. you changed a model, a system prompt, or a compression mode and the cached
  answers no longer correspond to what would now be produced.
- **`DELETE /api/cache/stats`** zeroes the *counters*. Use it to start a clean measurement window —
  for example, "how much does this change save over the next hour?" — without touching the entries.
- **Never run either before snapshotting `GET /api/cache/stats`.** The counters are the only record
  of what the cache was achieving, and both deletes discard information the other endpoint will not
  give back. `scripts/cache-report.sh` enforces read-then-clear.

**Interaction warning (low confidence, inferred):** changing the compression mode mid-session can
invalidate cache keys, because the request payload that gets hashed has changed. If you reconfigure
compression and the hit rate collapses, that is expected, not a bug — re-baseline with a fresh
stats window instead of concluding the cache is broken.

### C6 — Stacked pipeline order
**Sources:** `omni-compression` curated documents `stackedPipeline: ["rtk", "caveman"]` and the
`400 invalid stackedPipeline` error names `rtk` and `caveman` as the only valid members. Order is
never discussed.

**Rule (confidence: medium):** keep the documented order **`["rtk", "caveman"]`**. RTK targets the
regular structure of tool output and should run first on the raw payload; Caveman then compresses
prose. Running them reversed is untested, unsupported by any member, and would feed
Caveman-mangled text into RTK's structural filters. If the server rejects an order, fall back to
the documented one rather than permuting.

### C7 — Caveman intensity vs compression mode: a shared enum
**Sources:** the curated block says "Enable Caveman" with `{ "mode": "standard" }` and separately
lists Caveman intensities `lite / standard / aggressive / ultra`. The `400 invalid mode` error
lists `off, lite, standard, aggressive, ultra, rtk, stacked` — the intensities and the engine
names in one flat enum.

- **H1 (`mode` is a single flat namespace where the five prose values *are* Caveman intensities and
  `rtk`/`stacked` are engine selectors):** *strongly supported* — it explains both the "Enable
  Caveman" example (`mode: standard` == Caveman at balanced intensity) and the flat error enum.
- **H2 (a separate `intensity` field exists):** *rejected* — no member documents one, and the
  error enum leaves no room for it.
- **H3 (`standard` is ambiguous between a mode and an intensity):** *rejected* — under H1 they are
  the same thing, which is precisely why no separate field is needed.

**Rule (confidence: medium-high):** to set a Caveman intensity, set `mode` to that intensity
directly — `{ "mode": "aggressive", "enabled": true }`. There is no separate intensity knob. To
verify the current effective intensity, read `GET /api/settings/compression` and check both `mode`
and any `cavemanConfig` you previously wrote.

### C8 — Two preview endpoints
**Sources:** `omni-compression` documents `POST /api/compression/preview` with an explicit
`{mode, text}` body and a documented response (`compressed`, `original_length`,
`compressed_length`, `savings_pct`). `omni-context-rtk` documents `POST /api/context/rtk/test`
("Run RTK compression preview for text") with an unknown `{}` body.

- **H1 (aliases):** *rejected* — different routes under different families with different
  documented bodies.
- **H2 (different scope):** *supported* — `preview` evaluates *any* mode against arbitrary text and
  is for engine selection; `test` is scoped to the RTK family and sits beside `/filters` and
  `/import`, so it previews the *currently loaded RTK filter set* rather than a candidate mode.

**Rule (confidence: medium):**
- **Use `/api/compression/preview`** when comparing engines or choosing an intensity — it is the
  only one with a documented request body and a documented response shape.
- **Use `/api/context/rtk/test`** when you have changed the RTK filter set and want to see the
  effect of the filters actually installed. Because its body is undocumented, prefer the CLI
  equivalent `omniroute context-eng test` (`omni-cli` Mode 13) which supplies the flags.

---

## Scope boundary with omni-cli

This skill is deliberately complementary to `/root/skills_merged/omni-cli/SKILL.md`. The split:

| Belongs here | Belongs to `omni-cli` |
|---|---|
| Which engine to choose, and why (decision logic) | `omniroute compression status/set/preview/stats` flag reference |
| Cache read/clear via `/api/cache*` (not in the CLI family) | `omniroute context-eng config/show/set/analytics/caveman` |
| RTK filter REST surface `/api/context/rtk/*` | `omniroute context-eng rtk/filters/list/add/remove/test/raw-output` |
| The Caveman intensity model and escalation guidance | `omniroute compression configure --engine --caveman-aggressiveness --rtk-budget --language-pack` |
| The cache-vs-compression trade-off | `omniroute context-eng set --token-budget --reserve-pct` (pipeline budget) |
| Engine taxonomy and the savings table | The `omni-cli` R4 layering rule, which this skill adopts verbatim |

Three rules keep the boundary clean:

1. **`omni-cli` R2 owns the scheme.** This skill uses `http://` because `omni-cli` settled it; do
   not reintroduce `https://localhost:20128` from these members' examples.
2. **`omni-cli` R4 owns the layering.** Where `compression …` and `context-eng …` / `/api/context/rtk …`
   could both apply, this skill restates R4 rather than re-resolving it (see C3).
3. **`omni-cli` R7 owns the word "context".** "Context engineering" is this skill's domain;
   "server contexts" (`omniroute contexts …`) and "sessions" (`omniroute sessions …`) are `omni-cli`
   Mode 13 and are not compression-related. Never use the bare word "context" in output.

---

## Step-by-step procedure

A runbook for any task in this family.

1. **Establish the baseline.** Before changing anything, capture the current state:
   ```bash
   curl -s "$OMNIROUTE_BASE_URL/api/cache/stats" -H "Authorization: Bearer $OMNIROUTE_API_KEY" | jq .
   curl -s "$OMNIROUTE_BASE_URL/api/settings/compression" -H "Authorization: Bearer $OMNIROUTE_API_KEY" | jq .
   ```
   Without a baseline you cannot later prove the change helped. If `401`, the key is wrong or missing.

2. **Diagnose the actual symptom.** Pick the lever from the trade-off table:
   - cost up on *repeated* requests → cache (Mode 01)
   - cost up on *novel large* payloads, or context-window errors → compression (Modes 02–03)
   - verbose MCP/browser output → accessibility filter (Mode 05)
   - "the model stopped seeing something" → escalate intensity down, and check raw output (Mode 06)

3. **Capture a real payload.** Previewing on synthetic text proves nothing. Use actual output from
   the workload — `templates/preview-sample.txt` is a stand-in only when you have nothing real.

4. **Preview before you commit.** Run `scripts/compression-preview.sh <file>` (or
   `POST /api/compression/preview` per mode) and compare `savings_pct` **and** read `compressed`
   for each. Reject any mode whose output a human cannot follow.

5. **Apply the change**, scoped narrowly — one mode, one config block, not several at once:
   ```bash
   curl -X PUT "$OMNIROUTE_BASE_URL/api/settings/compression" \
     -H "Authorization: Bearer $OMNIROUTE_API_KEY" -H "Content-Type: application/json" \
     -d '{ "mode": "rtk", "enabled": true }'
   ```
   `400 invalid mode` → use a value from the enum in Mode 02. `400 invalid stackedPipeline` → only
   `rtk` and `caveman` are valid members, in that order (C6).

6. **Reset the measurement window.** If you want clean before/after numbers,
   `DELETE /api/cache/stats` zeroes the counters *without* dropping entries (C5).

7. **Verify with real traffic.** Re-read `/api/cache/stats` and `/api/settings/compression` after
   representative load, and diff against the step-1 snapshot. Confirm the model's outputs are still
   correct — compression failures are silent, and no statistic will surface them.

8. **Roll back if quality degraded.** `PUT /api/settings/compression {"enabled": false}` restores
   uncompressed payloads immediately. Lower the Caveman intensity one step rather than disabling
   outright if only prose is affected.

9. **Recover what was lost, if needed.** If you need to inspect what RTK removed,
   `GET /api/context/rtk/raw-output/{id}` returns the retained redacted original (Mode 06).

### Failure ladder

| Symptom | First action | Then |
|---|---|---|
| `401 Unauthorized` | verify `OMNIROUTE_API_KEY` | `POST /api/auth/login` for a fresh token; or set `REQUIRE_API_KEY=false` locally |
| `400 invalid mode` | use `off`, `lite`, `standard`, `aggressive`, `ultra`, `rtk`, or `stacked` | set Caveman intensity via `mode` directly (C7) — there is no separate field |
| `400 invalid stackedPipeline` | only `rtk` and `caveman` are valid members | keep the order `["rtk", "caveman"]` (C6) |
| Savings far below the documented range | the payload does not match the engine's target | preview other engines on the *real* payload; the table figures are not promises |
| Model output degrades after enabling compression | disable: `{"enabled": false}` | step the intensity down one level rather than staying off |
| Cache hit rate collapses after a config change | expected — the hashed payload changed (C5) | zero stats and re-baseline; do not chase a bug |
| Need a TTL or similarity-threshold setting | not on the documented surface (C4) | search `GET /api/openapi/spec` for cache routes before assuming |
| Unknown request body for an RTK endpoint | the member defers to the OpenAPI spec | prefer the CLI equivalents in `omni-cli` Mode 13, which supply the flags |
| Wrong language being applied | `autoDetectLanguage` overriding an explicit choice | set it to `false` alongside an explicit `language` |

### Secrets hygiene

- Export the key into the environment rather than passing it on the command line — argv appears in
  the process table and in shell history. Every example here reads `$OMNIROUTE_API_KEY`.
- `GET /api/cache/stats` and `/api/settings/compression` are read-only and safe to log; their
  responses describe configuration, not credentials.
- Never paste a raw `Authorization: Bearer …` header into shared output. `scripts/cache-report.sh`
  builds the header from the environment so the value never reaches the command line.

---

## Output format

When this skill drives a task, report results in this shape:

```text
STATUS: ok | degraded | failed
LEVER:  cache | compression | rtk-filters | mcp-accessibility
BEFORE: <baseline metric — e.g. savings_pct, cache hit rate, tokens/request>
AFTER:  <same metric, post-change>
CHANGED: <idempotent list of what was modified>
FIDELITY: <what was verified about output quality, not just token count>
NEXT:    <one recommended action, or "none">
```

The `FIDELITY` line is mandatory and is the field most likely to be skipped. Token savings without
it is an unverified claim, because no statistic in this family measures whether the model's answers
stayed correct.

For machine-readable handoff, request JSON and surface the fields that matter:

```bash
curl -s "$OMNIROUTE_BASE_URL/api/compression/preview" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" -H "Content-Type: application/json" \
  -d "$(jq -nc --arg t "$(cat sample.log)" '{mode:"rtk", text:$t}')" \
  | jq '{mode:"rtk", original:.original_length, compressed:.compressed_length, savings:.savings_pct}'
```

---

## Bundled scripts and templates

Copied into this skill so it is self-contained. All scripts are POSIX-ish shell and need `jq`.
Export `OMNIROUTE_BASE_URL` and `OMNIROUTE_API_KEY` first (or source `scripts/env-shim.sh`).

| File | Purpose | Source |
|---|---|---|
| `scripts/cache-report.sh` | Read cache stats, then optionally clear entries or reset the counters — enforces read-before-clear (C5). | `omni-cache` |
| `scripts/compression-preview.sh` | Run every compression mode over a real captured payload and tabulate `savings_pct` side by side (Mode 04). | `omni-compression` (curated, "Preview compression before enabling") |
| `scripts/rtk-filter-lifecycle.sh` | List RTK filters and config, validate/install a TOML schema v1 filter file, preview RTK on text, read retained raw output (Mode 06). | `omni-context-rtk` |
| `scripts/env-shim.sh` | Map the legacy `OMNIROUTE_URL` / `OMNIROUTE_KEY` / `OMNIROUTE_TOKEN` names onto the canonical pair (C2). | all three members |
| `templates/preview-sample.txt` | A realistic `npm test` payload for preview benchmarking when no real capture is available. | `omni-compression` (curated preview example) |
| `templates/rtk-filter.toml` | A TOML scaffold for an RTK filter. **Field names are unverified** — clone a filter from `GET /api/context/rtk/filters` and validate before installing. | `omni-context-rtk` |
| `templates/engine-selection.md` | A one-page worksheet for choosing an engine against a specific workload. | derived, this skill |

---

## Confidence and unverified claims

**High confidence** (internally consistent, or a structural fact about the files):

- The four cache endpoints and the `/api/settings/compression` route are documented verbatim, with
  working `curl` shapes, in the source members.
- **C4** — `omni-cache`'s TTL / semantic-similarity claims are not backed by any endpoint in its
  own body. This is verifiable by reading the file; it is a description-vs-body gap, not a claim
  about the server.
- **C7** — the flat-enum reading of `mode`, which reconciles the "Enable Caveman" example with the
  `400 invalid mode` list. Both artefacts come from the same curated block.
- The scope boundary with `omni-cli`, and the adoption of its R2 / R4 / R7 resolutions, are
  structural decisions about how the two skills divide the surface.

**Medium confidence** (internally coherent and supported by the curated member, but not exercised
against a live server):

- **C1** (`http` by default), **C2** (canonical env names), **C3** (three layered surfaces),
  **C5** (the two deletes differ in blast radius), **C6** (stacked order is load-bearing),
  **C8** (the two preview endpoints differ in scope). Each is the best-supported hypothesis among
  the ones considered, and none was confirmed against a running instance.
- The engine/savings table. It is the curated member's own table, preserved rather than reinvented,
  but the figures are vendor-documented and were not reproduced here.

**Low confidence / unverified**:

- **The savings percentages** — 60–90% RTK, 46% Caveman input, 78–95% stacked, 60–80% MCP
  accessibility. Marketing figures from the curated member, never independently measured, and
  necessarily payload-dependent. A web search for corroborating public documentation returned
  nothing. Always preview on your own payload.
- **The RTK request bodies** (`/api/context/rtk/config`, `/import`, `/test`) and therefore the
  request shapes in `scripts/rtk-filter-lifecycle.sh`. The source member shows `{}` and defers to
  `GET /api/openapi.spec`. Prefer the CLI equivalents in `omni-cli` Mode 13.
- **The TOML schema v1 field names** in `templates/rtk-filter.toml`. Scaffold only. The correct
  procedure is to clone a loaded filter's shape, not to trust the template.
- **The C5 interaction warning** (changing compression mode invalidates cache keys). No member
  documents it; it is an inference from how hashed cache keys must behave. Treat as a hypothesis to
  confirm on your own instance before acting on it.
- **`collapseThreshold` default 30 and `maxTextChars` default 50000** are as the curated member
  states them, and were not confirmed against a live config.
- **Where `{id}` for `/api/context/rtk/raw-output/{id}` comes from.** Not documented by any member.
- **Whether the cache is semantic-similarity-based at all.** `omni-cache`'s description says so, but
  its body shows only stats endpoints — so even the *nature* of the cache is unverified here.

---

## Dropped content, and why

Removed as noise rather than merged:

- **The generated "Authentication" boilerplate**, repeated verbatim in all three members. Kept
  once, in Prerequisites.
- **The generated "See the full OpenAPI specification" footer** repeated in each member. Kept once,
  and made load-bearing where the bodies really are unknown (Mode 06, C4).
- **The `https://localhost:20128` URLs** in all three members' examples. Wrong against a default
  install per `omni-cli` R2; replaced with `$OMNIROUTE_BASE_URL` over `http://` (C1).
- **The `$OMNIROUTE_TOKEN` / `$OMNIROUTE_URL` / `$OMNIROUTE_KEY` names** in examples — superseded by
  the canonical pair (C2). Retained only inside `scripts/env-shim.sh`, whose job is to translate them.
- **The external cross-link** to
  `https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/skills/omniroute/SKILL.md`. The
  merged skill is self-contained by requirement, and that URL is the upstream source these files
  were generated from.
- **The generator header comment** (`<!-- generated by src/lib/agentSkills/generator.ts … -->`) — an
  artefact of the tool that produced the members, with no operational value here.
- **The duplicated Overview paragraphs** restating each member's `description` — the frontmatter
  already carries them.
