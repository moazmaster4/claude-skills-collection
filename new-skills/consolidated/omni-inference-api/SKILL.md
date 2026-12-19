---
name: omni-inference-api
description: Integrate with OmniRoute as an inference backend — the model catalog and alias resolution, OpenAI/Anthropic/Ollama-compatible chat and multimodal endpoints (images, TTS, STT, OCR, embeddings, rerank, web search/fetch), the WebSocket realtime channel, the MCP tool server for coding agents, and the JSON-RPC 2.0 agent-to-agent (A2A) protocol. Use whenever the user must pick a model or routing combo, send a completion through a local OpenAI-compatible gateway on port 20128, wire Claude Desktop / Cursor / VS Code up to that gateway via MCP, call an A2A skill like smart-routing or quota-management, or decide between the REST / MCP / A2A / WebSocket surfaces for the same job.
version: 1.0.0
metadata:
  merged_from_family: omni-inference-api
  domain: devtools / LLM gateway integration
  members_read: 4
  members:
    - omni-agents-a2a
    - omni-inference
    - omni-mcp
    - omni-models
  sibling_skill: omni-cli
  boundary: "This skill owns model/inference/A2A/MCP CONCEPTS and decision logic. The omni-cli sibling owns the `omniroute` CLI command surface. No contradictions between the two."
---

# omni-inference-api — OmniRoute's model, inference, A2A and MCP surfaces, consolidated

Merged from 4 members. Two of them (`omni-inference`'s curated section, `omni-mcp`) carry human-authored workflow content; the rest are auto-generated endpoint/reference stubs. Where generated stubs and curated content disagree, **the curated content wins** and the disagreement is recorded in [Conflict resolutions](#conflict-resolutions).

This skill is the *concept and decision layer*. For the `omniroute` CLI command reference (flags, subcommands, `doctor`, backups, tunnels, evals, compression config) use the sibling skill **`omni-cli`** instead — that skill is authoritative there and this one deliberately does not duplicate it.

---

## When to use

Use this skill when the user needs to:

- **Discover models**: list what is callable across configured providers, per provider, per capability kind (image / tts / stt / embedding / web), or browse the full catalog and resolve model aliases.
- **Choose a model or routing combo**: given a task shape, get a recommendation with reasoning, or estimate cost before committing.
- **Send inference** through OmniRoute as an OpenAI-compatible / Anthropic-compatible / Ollama-compatible backend — chat completions, the Anthropic Messages API, or the OpenAI Responses API.
- **Go multimodal**: generate or edit images, text-to-speech, transcribe or translate audio, run document OCR, create embeddings, rerank documents, moderate content.
- **Call web tools** through the same gateway: unified web search and web fetch.
- **Use realtime transport**: chat over a WebSocket, or subscribe to the live event channel for dashboard events.
- **Wire a coding agent to the gateway over MCP**: Claude Desktop, Cursor, VS Code, or any MCP client.
- **Talk agent-to-agent**: JSON-RPC 2.0 calls to OmniRoute's built-in A2A skills (`smart-routing`, `quota-management`, `provider-discovery`, `cost-analysis`, `health-report`, `list-capabilities`).
- **Decide *which* surface to use** for a given job — REST vs MCP vs A2A vs WebSocket. That decision is the core value here and is answered in [Mode 10 — Choosing the surface](#mode-10--choosing-the-surface-a-decision-table).

**Do not use** for: installing or operating the server (`omni-cli` Mode 01–02), managing provider API keys or OAuth (`omni-cli` Mode 03–04), building combos via CLI (`omni-cli` Mode 05), batch jobs (`omni-cli` Mode 07), evals (`omni-cli` Mode 08), cost/budget/pricing (`omni-cli` Mode 10), or compression configuration (`omni-cli` Mode 13). Those live in the sibling.

---

## Prerequisites and connection

Two values drive every surface in this family.

| Value     | For HTTP / MCP / A2A                       | For the `omniroute` CLI (sibling skill)      |
| --------- | ------------------------------------------ | -------------------------------------------- |
| Base URL  | `OMNIROUTE_URL` (e.g. `http://localhost:20128`) | `OMNIROUTE_BASE_URL` or `--base-url`         |
| API key   | `OMNIROUTE_KEY` (sent as `Authorization: Bearer …`) | `OMNIROUTE_API_KEY` or `--api-key`           |

```bash
export OMNIROUTE_URL="http://localhost:20128"
export OMNIROUTE_KEY="sk-..."
```

The two pairs are the same two values under different names — export both if you mix direct HTTP with CLI work. See [R2](#r2--three-names-for-the-same-two-values) for the third name, `OMNIROUTE_TOKEN`, and [R3](#r3---http-vs-https-on-localhost20128) for why the base URL is `http://` not `https://`.

**Auth alternatives** (all four members): a Bearer token, a dashboard session cookie obtained via `POST /api/auth/login`, or `REQUIRE_API_KEY=false` for local development. MCP scopes are passed with the `--scope` CLI arg or the `X-Omniroute-Scope` request header.

**Schemas:** request/response bodies for every endpoint below are defined in the OpenAPI spec at `GET /api/openapi/spec` (or `docs/openapi.yaml`). This skill shows the working payloads the members actually documented; anything it does not show, look up there rather than guessing.

---

## Modes / frameworks

Each mode is credited to its source member. Endpoints are shown in the canonical form decided by [R1](#r1--rest-path-prefix-apiv1-vs-v1).

### Mode 01 — Model discovery and the catalog
*Credited to: `omni-models`, plus the per-kind listing in `omni-inference` (curated).*

Four listings, four different jobs — see [R9](#r9---three-model-listings-for-three-jobs).

```bash
# What can I actually call right now?
curl $OMNIROUTE_URL/api/v1/models -H "Authorization: Bearer $OMNIROUTE_KEY" | jq '.data[].id'

# One provider only (prefix stripped from each model id)
curl $OMNIROUTE_URL/api/v1/providers/openai/models -H "Authorization: Bearer $OMNIROUTE_KEY"

# Full browsable catalog, aliases included
curl $OMNIROUTE_URL/api/models/catalog -H "Authorization: Bearer $OMNIROUTE_KEY"

# Management plane — create or update a model alias
curl -X POST $OMNIROUTE_URL/api/models/alias \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{}'     # payload: see GET /api/openapi/spec
```

**Per-kind listing** (from `omni-inference` curated; note these use the `/v1` prefix — [R1](#r1--rest-path-prefix-apiv1-vs-v1)):

```bash
curl $OMNIROUTE_URL/v1/models/image     | jq '.data[]'          # { id, owned_by, sizes, capabilities }
curl $OMNIROUTE_URL/v1/models/tts       | jq '.data[].voices'   # voice names vary by provider
curl $OMNIROUTE_URL/v1/models/stt       | jq '.data[]'
curl $OMNIROUTE_URL/v1/models/embedding | jq '.data[]'          # { id, owned_by, dimensions, max_input_tokens }
curl $OMNIROUTE_URL/v1/models/web | jq '.data[] | select(.kind == "webSearch")'
curl $OMNIROUTE_URL/v1/models/web | jq '.data[] | select(.kind == "webFetch")'
```

**Model suggestion** — a read-only server-side proxy to the public HuggingFace Hub search, used by the dashboard so no HF token is exposed client-side. It **never accepts or returns credentials** (`GET /api/v1/providers/suggested-models`).

### Mode 02 — Chat, messages, responses: three wire formats
*Credited to: `omni-inference` (curated + generated).*

Three request formats hit the same routing engine. Pick by what your client library already speaks.

| Format                          | Endpoint                                   | Use when                                            |
| ------------------------------- | ------------------------------------------ | --------------------------------------------------- |
| OpenAI chat completions         | `POST /api/v1/chat/completions`            | The default; widest SDK support                     |
| Anthropic Messages              | `POST /api/v1/messages`                    | Client is Anthropic-native; needs `anthropic-version: 2023-06-01` |
| OpenAI Responses API            | `POST /api/v1/responses`                   | You want reasoning items / built-in tool loop        |
| Ollama-compatible               | `POST /api/v1/api/chat`                    | Client speaks Ollama's `/api/chat`                  |
| Provider-pinned                 | `POST /api/v1/providers/{provider}/chat/completions` | You must bypass routing and hit one provider |

**OpenAI format:**

```bash
curl -X POST $OMNIROUTE_URL/api/v1/chat/completions \
  -H "Authorization: Bearer $OMNIROUTE_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "claude-opus-4-7",
    "messages": [{"role": "user", "content": "Refactor this function"}],
    "stream": true
  }'
```

**Anthropic format** — note the extra `anthropic-version` header and required `max_tokens`:

```bash
curl -X POST $OMNIROUTE_URL/api/v1/messages \
  -H "Authorization: Bearer $OMNIROUTE_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "claude-opus-4-7",
    "max_tokens": 4096,
    "messages": [{"role": "user", "content": "Hi"}]
  }'
```

**Token counting without a completion:** `POST /api/v1/messages/count_tokens` (Anthropic-compatible).

**Tool use and reasoning** (from `omni-inference` curated):

- OpenAI `tools` array and the Anthropic `tools` block are both supported.
- **Tool results are auto-compressed via RTK** (relevance-token-killing filters) — claimed 20–40% token savings. Disable it for a single request with the header `X-Omniroute-Rtk: off`. To change the *server default* instead, use the CLI's compression surface (`omni-cli` Mode 13). See [R7](#r7---rtk-compression-per-request-header-vs-server-wide-config).
- Anthropic extended thinking and OpenAI Responses reasoning blocks are forwarded verbatim and cached automatically via the reasoning cache.

**Combos:** models like `auto`, `cost-optimized`, `subscription` are routing combos that auto-fallback through multiple providers. Build and switch them with `omni-cli` Mode 05, or ask the engine to recommend one — [Mode 09](#mode-09---routing-decisions-three-surfaces-one-job).

**Chat errors:**

| Code                    | Meaning                                              | Action                                        |
| ----------------------- | ---------------------------------------------------- | --------------------------------------------- |
| `401`                   | invalid API key                                       | check `OMNIROUTE_KEY`                         |
| `400 invalid_model`     | model not in the registry                             | `GET /api/v1/models` to get the exact id      |
| `503 circuit_open`      | provider circuit breaker tripped                      | retry later, or route via a combo for fallback |
| `429 rate_limited`      | provider rate limit                                   | honour `Retry-After`; switch to a combo       |

### Mode 03 — Multimodal inference
*Credited to: `omni-inference` (curated + generated).*

Every capability has the same three-part shape: **discover → call → handle the capability-specific error**.

**Images**

```bash
curl -X POST $OMNIROUTE_URL/api/v1/images/generations \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{
    "model": "dall-e-3",
    "prompt": "a red bicycle on a wet street, photoreal",
    "n": 1,
    "size": "1024x1024",
    "response_format": "b64_json"
  }'
# -> { created, data: [{ url? | b64_json, revised_prompt }] }
```

Also documented (curated, `/v1` prefix): `POST /v1/images/edits` (mask-based edit) and `POST /v1/images/variations`.
Errors: `400 invalid_size` (check `/v1/models/image`), `400 content_policy_violation` (provider safety block), `503` (try another image model).

**Text-to-speech** — returns binary audio; note `--output`.

```bash
curl -X POST $OMNIROUTE_URL/api/v1/audio/speech \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{ "model": "tts-1", "input": "Hello from OmniRoute.", "voice": "alloy", "response_format": "mp3" }' \
  --output speech.mp3
```

Formats: `mp3`, `opus`, `wav`, `flac`. Common OpenAI voices: `alloy`, `echo`, `fable`, `onyx`, `nova`, `shimmer` — but **voice names vary by provider**, so read `/v1/models/tts` (each entry carries `voices:[...]`).
Errors: `400 invalid_voice`, `400 input_too_long`, `503`.

**Speech-to-text** — multipart upload.

```bash
curl -X POST $OMNIROUTE_URL/api/v1/audio/transcriptions \
  -H "Authorization: Bearer $OMNIROUTE_KEY" \
  -F "file=@audio.mp3" -F "model=whisper-1" -F "response_format=verbose_json"
# -> { text, language, duration, segments?:[{ start, end, text }] }
```

Audio formats: `mp3`, `mp4`, `mpeg`, `mpga`, `m4a`, `wav`, `webm`. Response formats: `json`, `text`, `srt`, `verbose_json`, `vtt`.
`POST /api/v1/audio/translations` transcribes **and translates to English** regardless of source language (Whisper-compatible, multipart).
Errors: `400 invalid_file_format`, `400 file_too_large` (provider limit, usually 25 MB), `503`.

**Document OCR** — Mistral OCR-compatible (`POST /api/v1/ocr`). Accepts a JSON body referencing a document or image and returns extracted text. Success responses carry `X-OmniRoute-*` cost-telemetry headers — read them if you are tracking spend.

**Moderations and rerank**

```bash
POST /api/v1/moderations     # content moderation
POST /api/v1/rerank          # document reranking
```

### Mode 04 — Embeddings
*Credited to: `omni-inference` (curated + generated).*

```bash
curl -X POST $OMNIROUTE_URL/api/v1/embeddings \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{ "model": "text-embedding-3-large", "input": ["first text", "second text"], "encoding_format": "float" }'
# -> { data:[{ embedding:[...], index }], usage:{ prompt_tokens, total_tokens } }
```

`input` accepts a string or an array of strings, up to the provider batch limit (typically 2048 items).
Errors: `400 input_too_long` (check `max_input_tokens` for the model), `400 invalid_encoding_format` (use `float` or `base64`), `503`.
Provider-pinned variant: `POST /api/v1/providers/{provider}/embeddings`.

### Mode 05 — Web search and web fetch (tool surface)
*Credited to: `omni-inference` (curated).*

These turn the gateway into a tool backend for agents, so an agent's search and fetch go through the same routing, quotas and audit trail as its completions.

```bash
curl -X POST $OMNIROUTE_URL/api/v1/web/search \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{ "model": "tavily/search", "query": "OmniRoute github latest release", "max_results": 5, "include_answer": true }'
# -> { answer?, results:[{ url, title, content, score }] }
```

| Field            | Type    | Description                          |
| ---------------- | ------- | ------------------------------------ |
| `model`          | string  | Provider model from `/v1/models/web` |
| `query`          | string  | Search query                         |
| `max_results`    | number  | Max results (default 5)              |
| `include_answer` | boolean | Include an AI-synthesized answer     |
| `search_depth`   | string  | `basic` or `advanced` (Tavily)       |

```bash
curl -X POST $OMNIROUTE_URL/api/v1/web/fetch \
  -H "Authorization: Bearer $OMNIROUTE_KEY" -H "Content-Type: application/json" \
  -d '{ "model": "jina/reader", "url": "https://anthropic.com", "format": "markdown" }'
# -> { url, title, markdown, links?:[...], images?:[...] }
```

`format` is `markdown` (default), `html`, or `text`. Other fetch models include `firecrawl/scrape`.
Errors: `400 query_too_long`, `400 invalid_url` (must be http/https), `403 blocked` (target site blocked the provider — switch models), `503`.

### Mode 06 — Realtime: WebSocket chat and the live channel
*Credited to: `omni-inference` (generated; the only member that documents this).*

**Chat over WebSocket** — `GET /api/v1/ws`:

- Call it **with** `?handshake=1` first. That returns a JSON connection descriptor describing the auth path, the message protocol and the live-event channels.
- A plain `GET` **without** an Upgrade returns `426 Upgrade Required` — that is normal, not an error; add `?handshake=1`.
- After upgrading, send `{type:"request", id, payload:{model, messages}}` to start a completion and `{type:"cancel", id}` to abort it.
- Requires an API key.

**Live event channel** — separate from chat: default port `LIVE_WS_PORT=20129`, path `/live`. Streams dashboard events on the `requests`, `combo` and `credentials` topics, with a 15 s heartbeat. Use this to observe routing decisions and credential state in real time.

### Mode 07 — MCP server: the tool surface for coding agents
*Credited to: `omni-mcp` (curated).*

37 tools across 16 permission scopes (frontmatter) — but see [R4](#r4---mcp-tool-and-scope-counts-3716-vs-13-vs-26): those counts are internally contradictory. **Do not rely on the numbers**; get ground truth from `GET $OMNIROUTE_URL/api/mcp/tools` or `omniroute mcp tools` (`omni-cli` Mode 16).

**Three transports:**

| Transport        | Address                                    | Use when                                         |
| ---------------- | ------------------------------------------ | ------------------------------------------------ |
| stdio            | local IPC                                  | Claude Desktop, VS Code extensions — no open port |
| SSE              | `GET $OMNIROUTE_URL/api/mcp/sse`           | Remote client, streaming                         |
| Streamable HTTP  | `POST $OMNIROUTE_URL/api/mcp/stream`       | Remote client, request/response                  |

**Claude Desktop** — `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "omniroute": {
      "command": "npx",
      "args": ["-y", "omniroute", "--mcp"],
      "env": { "OMNIROUTE_KEY": "sk-..." }
    }
  }
}
```

**Cursor / VS Code**:

```json
{
  "mcp": {
    "servers": {
      "omniroute": {
        "url": "http://localhost:20128/api/mcp/sse",
        "headers": { "Authorization": "Bearer sk-..." }
      }
    }
  }
}
```

Both templates are also in `templates/mcp-client-configs.json`.

**Tool groups** (as tabulated by `omni-mcp`):

| Scope     | Tools                                                                                              |
| --------- | -------------------------------------------------------------------------------------------------- |
| health    | `omniroute_get_health`                                                                             |
| combos    | `omniroute_list_combos`, `omniroute_get_combo_metrics`, `omniroute_switch_combo`                   |
| routing   | `omniroute_simulate_route`, `omniroute_best_combo_for_task`, `omniroute_explain_route`             |
| providers | `omniroute_get_provider_metrics`, `omniroute_check_quota`, `omniroute_route_request`               |
| budget    | `omniroute_set_budget_guard`, `omniroute_set_routing_strategy`, `omniroute_set_resilience_profile` |
| testing   | `omniroute_test_combo`                                                                             |
| memory    | `memory_add`, `memory_search`, `memory_delete`                                                     |
| skills    | `skill_invoke`, `skill_list`, `skill_describe`, `skill_register`                                   |
| cache     | `omniroute_cache_stats`, `omniroute_cache_flush`                                                   |
| admin     | `omniroute_db_health_check`, `omniroute_sync_pricing`, `omniroute_get_session_snapshot`            |

Note that `memory` and `skill` tools are **unprefixed** while the rest carry the `omniroute_` prefix — easy to get wrong when calling by name.

**Scopes** are the permission boundary (chat-only, memory-readonly, full-admin, …). Pass the scope name as the `--scope` arg or the `X-Omniroute-Scope` header. Prefer the narrowest scope that can do the job — the same rule as `omni-cli`'s step 6.

### Mode 08 — A2A: agent-to-agent over JSON-RPC 2.0
*Credited to: `omni-agents-a2a` (curated).*

OmniRoute publishes an **Agent Card** at `/.well-known/agent.json` and accepts JSON-RPC 2.0 calls at `/a2a`. **Read the card first** — it is the authoritative list of exposed skills, endpoints and the auth scheme, and it is what resolves the skill-count ambiguity in [R5](#r5---a2a-skill-count-6-vs-5).

```bash
curl $OMNIROUTE_URL/.well-known/agent.json
```

**Built-in skills:**

| Skill                | Purpose                                                                             |
| -------------------- | ----------------------------------------------------------------------------------- |
| `smart-routing`      | Given a prompt, recommends the best provider/model combo                            |
| `quota-management`   | Reports quota balance for a given provider/account                                  |
| `provider-discovery` | Lists providers matching capability filters (vision, JSON mode, tools, max-context) |
| `cost-analysis`      | Estimates cost for a given request shape                                            |
| `health-report`      | Returns system health (circuit states, latencies, errors)                           |
| `list-capabilities`  | Introspection — see [R5](#r5---a2a-skill-count-6-vs-5)                              |

**Call:**

```bash
curl -X POST $OMNIROUTE_URL/a2a \
  -H "Authorization: Bearer $OMNIROUTE_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "tasks/send",
    "params": {
      "skillId": "smart-routing",
      "input": { "prompt_length": 4000, "tools": true, "vision": false }
    },
    "id": 1
  }'
```

**Response shape:**

```json
{
  "jsonrpc": "2.0",
  "result": {
    "taskId": "...",
    "status": "completed",
    "output": { "recommended_combo": "...", "reasoning": "..." }
  },
  "id": 1
}
```

**JSON-RPC error codes** — these are the ones that actually tell you what you got wrong:

| Code     | Meaning                              | Fix                                        |
| -------- | ------------------------------------ | ------------------------------------------ |
| `-32600` | invalid request — bad envelope       | check `jsonrpc: "2.0"` and `id` are present |
| `-32601` | method not found                     | check the `method` field (`tasks/send`)    |
| `-32602` | invalid params                       | check `skillId` **against the Agent Card**  |
| `401`    | missing or invalid key               | check `OMNIROUTE_KEY`                       |

`-32602` is the common one: it means the `skillId` is not in the Agent Card. Re-fetch the card rather than guessing skill names.

The packaged helper `scripts/a2a-call.sh` wraps this envelope, generates the `id`, and decodes the error code.

### Mode 09 — Routing decisions: three surfaces, one job
*Credited to: `omni-agents-a2a`, `omni-mcp`; the third surface is the sibling `omni-cli` Mode 05.*

Three invocation styles for the same recommendation engine. **Complementary, not competing** ([R6](#r6---three-surfaces-for-the-same-routing-question)):

| Surface                                 | How you call it                                              | Use when                                              |
| --------------------------------------- | ------------------------------------------------------------ | ----------------------------------------------------- |
| A2A skill `smart-routing`               | `POST /a2a` JSON-RPC, `skillId: "smart-routing"`             | A remote agent or non-MCP program asks programmatically |
| MCP tools                               | `omniroute_best_combo_for_task`, `omniroute_simulate_route`, `omniroute_explain_route` | Your coding agent is already connected over MCP        |
| CLI                                     | `omniroute combo suggest --task "…" --explain --switch`      | You are at a terminal and want to apply the answer     |

The A2A `cost-analysis` and `quota-management` skills, and the MCP `omniroute_check_quota` / `omniroute_get_provider_metrics` tools, cover the *cost* half of the same decision. `provider-discovery` (A2A) answers capability filtering: vision, JSON mode, tools, max-context.

### Mode 10 — Choosing the surface: a decision table
*Credited to: all four members — this is the synthesis step.*

| If you want to…                                          | Use                                             |
| -------------------------------------------------------- | ----------------------------------------------- |
| Send one completion / embedding / image / audio request   | **REST** (Modes 02–05)                           |
| Give a coding agent durable tools (routing, memory, cache)| **MCP** (Mode 07)                                |
| Be called by another agent, or call another agent         | **A2A** (Mode 08)                                |
| Stream a long completion interactively                     | **WebSocket** `?handshake=1` (Mode 06)           |
| Watch routing/credential events as they happen             | **Live channel** `:20129/live` (Mode 06)         |
| Ask "which model should I use?"                           | Any of the three in Mode 09 — pick by caller     |
| Ask "what models exist?"                                  | **REST** `/api/v1/models` (Mode 01)              |

The one-sentence rule: **REST for data, MCP for tools, A2A for agents, WebSocket for live streams.**

---

## Conflict resolutions

Each resolution is a decision rule. Apply it when the two sources disagree.

### R1 — REST path prefix: `/api/v1` vs `/v1`
**Sources:** `omni-inference` generated section (every endpoint under `/api/v1/…`) vs its own curated section (every endpoint under `/v1/…`). These are the same capability areas in one file with two prefixes.

- **H1 (`/api/v1` is the real mount; curated `/v1` is shorthand):** *Supported.* `omni-models` documents only `/api/v1/models` and `/api/models/*`. The OpenAPI spec itself is at `/api/openapi/spec`. Every non-inference surface in the whole family lives under `/api`: `/api/mcp/sse`, `/api/mcp/stream`, `/api/auth/login`, and (per the `omni-cli` sibling) `/api/skills/collect/*`, `/api/cli-tools/*`. The generated list is derived from the route registry, so it reflects registered paths.
- **H2 (`/v1` is real and the generator prepends `/api`):** *Supported by* the fact that the curated content is human-authored and explicitly preserved ("preserved curated content"), and it is the only side carrying real payloads, response shapes and error codes. *Refuted by* the absence of any other non-`/api` path anywhere in the family.
- **H3 (both work — full aliasing):** *Weakened.* If the two prefixes were aliases of the same mount, the endpoint *sets* would match. They do not: the curated side alone documents `/v1/images/edits`, `/v1/images/variations`, `/v1/web/search`, `/v1/web/fetch` and the kind-filtered `/v1/models/<kind>` paths; the generated side alone documents `/api/v1/ws`, `/api/v1/messages/count_tokens`, `/api/v1/ocr`, `/api/v1/audio/translations`, `/api/v1/providers/suggested-models`, `/api/v1/provider-plugin-manifest`, `/api/v1/providers/{provider}/models`.
- **H4 (management-plane registry vs client-facing gateway surface):** *Plausible but untestable* — and it does not change the operational rule, since probing settles it.

**Rule (confidence: medium):** use **`/api/v1`** as the canonical prefix — it is the OpenAPI-registered form and it is consistent with `omni-models` and with every other `/api` surface in the family and in the sibling skill. Keep the `/v1` forms as documented alternates, and **always probe before relying on a path** — `scripts/probe-base-path.sh` resolves it in a handful of requests by walking from `/api/v1/models` to `/v1/models` and reporting which answered `200`. Treat the curated-only paths (`/v1/images/edits`, `/v1/images/variations`, `/v1/web/search`, `/v1/web/fetch`, `/v1/models/<kind>`) as unverified against the route registry until the probe confirms them.

### R2 — Three names for the same two values
**Sources:** `omni-inference` generated stubs use `$OMNIROUTE_TOKEN`; `omni-inference` curated, `omni-agents-a2a` and `omni-mcp` all use `$OMNIROUTE_URL` + `$OMNIROUTE_KEY`; the `omni-cli` sibling (verified against the npm registry) uses `OMNIROUTE_BASE_URL` + `OMNIROUTE_API_KEY`.

**Rule (confidence: medium-high):** for direct HTTP, MCP and A2A, use **`OMNIROUTE_URL` + `OMNIROUTE_KEY`** — that is the pair all three curated members in this family agree on. For `omniroute` CLI commands use `OMNIROUTE_BASE_URL` + `OMNIROUTE_API_KEY` per the sibling. Treat `OMNIROUTE_TOKEN` as a generator placeholder for `OMNIROUTE_KEY`, not a third variable. If you mix surfaces, export all three names pointing at the same two values.

### R3 — `http` vs `https` on `localhost:20128`
**Sources:** `omni-inference`'s generated stubs hardcode `https://localhost:20128` in all ~25 examples; its own curated section uses the unbound `$OMNIROUTE_URL`; `omni-mcp`'s Cursor example uses `http://localhost:20128`.

**Rule (confidence: medium-high — inherited from the sibling's R2, do not contradict it):** use **`http://`** against a default local instance. The server listens in plain HTTP unless it was started with TLS flags (`omni-cli` Mode 01 `--tls-cert` / `--tls-key`). The `https://localhost:20128` stubs will fail against a default install; substitute `http://`.

### R4 — MCP tool and scope counts: 37/16 vs 13 vs 26
**Sources:** `omni-mcp` frontmatter and Overview claim "37 tools, … 16 permission scopes"; its body says "Tools are grouped into 13 scopes"; its own table lists 26 tools across 10 scope rows.

- **H1 (frontmatter right, table truncated):** plausible — generators often emit partial tables.
- **H2 (body right, frontmatter stale):** equally plausible — frontmatter descriptions lag the code.
- **H3 (both aspirational):** the third number (26) does not match either of the other two, which is what you see when a description was written against a different release than the table.

**Rule (confidence: high that they conflict, low on the true numbers):** **do not state any of the counts as fact.** Get ground truth at runtime from `GET $OMNIROUTE_URL/api/mcp/tools`, from `omniroute mcp tools` (`omni-cli` Mode 16), or from the Agent Card. When a tool name is rejected, re-list rather than guessing — and remember the unprefixed `memory_*` / `skill_*` names.

### R5 — A2A skill count: 6 vs 5
**Sources:** `omni-agents-a2a` frontmatter and Overview say "6 built-in A2A skills" and name `list-capabilities` in the prose; its skills table lists only 5 rows, omitting `list-capabilities`.

**Rule (confidence: low-medium):** treat `list-capabilities` as the real sixth skill — it is named in the member's own prose and it is the natural introspection analogue of the MCP `skill_list` / `skill_describe` tools — but **the Agent Card is the authoritative list.** Fetch `$OMNIROUTE_URL/.well-known/agent.json` before calling any skill by name; a `-32602 invalid params` means the `skillId` is not on the card.

### R6 — Three surfaces for the same routing question
**Sources:** A2A `smart-routing` (`omni-agents-a2a`) vs MCP `omniroute_best_combo_for_task` / `simulate_route` / `explain_route` (`omni-mcp`) vs `omniroute combo suggest` / `suggest --explain` (`omni-cli` Mode 05).

**Rule (confidence: high — these are complementary, not contradictory):** choose by caller, not by quality. Programmatic/inter-agent → A2A skill. Already-MCP-connected coding agent → MCP tools. Terminal, and you want to apply the answer → CLI `suggest --switch`. All three answer the same question; none is more correct than another.

### R7 — RTK compression: per-request header vs server-wide config
**Sources:** `omni-inference` curated — "Tool results auto-compressed via RTK (47 filters …) — 20-40% token savings. Disable per-request with `X-Omniroute-Rtk: off`." vs `omni-cli` Mode 13 — `compression set --mode rtk|stacked|off`, `compression preview`, and `context-eng` RTK filter management.

**Rule (confidence: high — different layers, keep both):**
- **Use the `X-Omniroute-Rtk: off` header when** you want to bypass compression for a *single* request (debugging a truncated tool result, or proving what the model sees uncompressed).
- **Use the CLI compression surface when** you want to change the *server default*, preview savings on sample text, or edit the filter set.
The "47 filters" and "20–40% savings" figures are vendor claims, not measurements you have reproduced — verify with `compression preview` / `compression stats` before quoting them to anyone.

### R8 — Header prefix casing: `X-Omniroute-` vs `X-OmniRoute-`
**Sources:** `omni-inference` curated writes `X-Omniroute-Rtk`; its generated section writes `X-OmniRoute-*` cost-telemetry headers; `omni-mcp` writes `X-Omniroute-Scope`.

**Rule (confidence: high — this is a non-issue):** HTTP field names are case-insensitive (RFC 9110 §5.3). Standardize on `X-Omniroute-` in anything you write, and do not treat the mixed casing in the members as a real disagreement.

### R9 — Three model listings for three jobs
**Sources:** `omni-models` documents `GET /api/v1/models`, `GET /api/models`, `POST /api/models/alias`, `GET /api/models/catalog`; `omni-inference` generated adds `GET /api/v1/providers/{provider}/models`; its curated side adds the kind-filtered `/v1/models/<kind>` paths.

**Rule (confidence: high — complementary, not conflicting):** `/api/v1/models` = what is callable now; `/api/models/catalog` = the full browsable catalog including aliases; `/api/v1/providers/{provider}/models` = one provider, prefix stripped; `/v1/models/<kind>` = filter by capability (image / tts / stt / embedding / web) when you are about to call a non-chat endpoint; `POST /api/models/alias` = write an alias. Never ask "how do I list models" without specifying which of these five you mean.

---

## Step-by-step procedure

A runbook that works for any task in this family.

1. **Confirm the gateway is the right one and is up.** `curl -s -o /dev/null -w '%{http_code}' $OMNIROUTE_URL/api/v1` — expect `200`. If you get `000` (connection failed), start the server or fix `OMNIROUTE_URL` (`omni-cli` Modes 01–02). Confirm it is actually OmniRoute, not some other service squatting on 20128.
2. **Resolve the path prefix before writing any call.** Run `scripts/probe-base-path.sh`. It exports `OMNIROUTE_PREFIX` (`/api/v1` or `/v1`) for the rest of the session so every later command is prefix-agnostic. See [R1](#r1--rest-path-prefix-apiv1-vs-v1).
3. **Authenticate.** `curl -H "Authorization: Bearer $OMNIROUTE_KEY"`. `401` means a wrong or missing key; `REQUIRE_API_KEY=false` is the local-dev bypass.
4. **Discover before you call.** List models for the capability kind you need (Mode 01) — do not guess a model id. A `400 invalid_model` later almost always means you skipped this step.
5. **Decide the surface** using the Mode 10 table: REST for data, MCP for tools, A2A for agents, WebSocket for live.
6. **Estimate before you spend.** For anything non-trivial, ask `smart-routing` / `cost-analysis` (A2A) or `omniroute_best_combo_for_task` (MCP) for the recommended combo and the cost of the request shape. This is the step the members most consistently recommend and the one most often skipped.
7. **Call, scoped narrowly.** Pin a provider only when you mean to bypass routing; otherwise let a combo auto-fallback. Prefer a combo (`auto`, `cost-optimized`, `subscription`) over a single model when resilience matters.
8. **Verify from the response, not the HTTP code alone.** Check `status`/`usage` fields in the body; for OCR, TTS and translations read the `X-OmniRoute-*` cost-telemetry headers.
9. **Escalate through the failure ladder** before changing any server config.

### Failure ladder

| Symptom                                  | First action                                     | Then                                              |
| ---------------------------------------- | ------------------------------------------------ | ------------------------------------------------- |
| `000` / connection refused                | start the server (`omni-cli` Mode 01)            | check the port is free and `OMNIROUTE_URL` is right |
| `401 Unauthorized`                        | verify `OMNIROUTE_KEY`                           | a dashboard login, or `REQUIRE_API_KEY=false` locally |
| `426 Upgrade Required` on `/api/v1/ws`    | this is expected — add `?handshake=1`            | read the returned connection descriptor            |
| `400 invalid_model`                       | `GET /api/v1/models`, use the exact id            | check the kind-filtered listing for non-chat calls |
| `400 invalid_size` / `invalid_voice`      | `/v1/models/image` / `/v1/models/tts`            | sizes and voices are per-model, not global          |
| `400 file_too_large` (STT)                | split or re-encode the audio                     | provider limit is usually 25 MB                    |
| `403 blocked` (web fetch)                 | switch fetch model (`jina/reader` → `firecrawl/scrape`) | the target site blocked the provider              |
| `429 rate_limited`                        | honour `Retry-After`                             | switch to a combo for auto-fallback                |
| `503 circuit_open` / provider unavailable  | retry later, or use a combo                      | `omni-cli` Mode 11 to inspect/reset the breaker    |
| JSON-RPC `-32600`                         | check the envelope has `jsonrpc`, `method`, `id` | —                                                   |
| JSON-RPC `-32601`                         | check `method` (`tasks/send`)                    | —                                                   |
| JSON-RPC `-32602`                         | `skillId` not on the Agent Card                  | `curl $OMNIROUTE_URL/.well-known/agent.json`, retry |
| MCP tool name rejected                    | re-list tools; note unprefixed `memory_*`/`skill_*` | check the scope is wide enough (`X-Omniroute-Scope`) |
| `?handshake=1` works but the WS never connects | `LIVE_WS_PORT` (default 20129) is separate from 20128 | confirm the key is set — both channels require one |

### Secrets hygiene

- `OMNIROUTE_KEY` grants real spend. Export it in a profile or a CI secret, never on the command line where it lands in the process table and shell history (the sibling's R8 rule, applied here).
- Ship MCP client configs **without** the key, then inject it — the bundled `templates/mcp-client-configs.json` has the key field marked for that.
- `/api/v1/providers/suggested-models` is deliberately a read-only HF proxy that **never accepts or returns credentials** — do not route tokens through it.
- The `/live` channel streams `credentials` events; scope who can reach port 20129 accordingly.

---

## Output format

When this skill drives a task, report results in this shape (matching the sibling so reports compose):

```text
STATUS: ok | degraded | failed
SURFACE: rest | mcp | a2a | ws
CHECKS: <what was verified, each with its evidence>
CHANGED: <idempotent list of what was modified>
NEXT:    <one recommended action, or "none">
```

For a model-choice task, the useful machine-readable handoff is the recommendation, not the raw listing:

```bash
# Route the question once, take the answer everywhere
curl -s -X POST $OMNIROUTE_URL/a2a -H "Authorization: Bearer $OMNIROUTE_KEY" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tasks/send",
       "params":{"skillId":"smart-routing","input":{"prompt_length":4000,"tools":true}},
       "id":1}' \
  | jq '{combo: .result.output.recommended_combo, why: .result.output.reasoning}'

curl -s $OMNIROUTE_URL/api/v1/models -H "Authorization: Bearer $OMNIROUTE_KEY" \
  | jq '.data[].id' | head
```

---

## Bundled scripts and templates

Copied into this skill so it is self-contained. All are plain POSIX-ish shell and need `jq`.

| File | Purpose | Source |
|---|---|---|
| `scripts/probe-base-path.sh` | Resolve the `/api/v1` vs `/v1` prefix (R1) and export `OMNIROUTE_PREFIX`; also checks the OpenAPI spec, Agent Card and MCP endpoints. | New — operationalizes R1 |
| `scripts/a2a-call.sh` | JSON-RPC 2.0 helper for the A2A endpoint: builds the envelope, generates `id`, decodes error codes. | `omni-agents-a2a` (curated) |
| `scripts/inference-smoke-test.sh` | One request per capability (models, chat, embeddings, TTS, image, web search) — skip any whose env var or model is unset. | `omni-inference` (curated) |
| `templates/mcp-client-configs.json` | Claude Desktop (stdio) and Cursor / VS Code (SSE) client configs, key fields marked for injection. | `omni-mcp` (curated) |

Run them with `OMNIROUTE_URL` and `OMNIROUTE_KEY` already exported.

---

## Confidence and unverified claims

**High confidence** (internally consistent, or agreed by multiple independent members):

- The endpoint inventory itself — both the generated OpenAPI-derived list and the curated usage list are self-consistent within their own prefix.
- R6 (three routing surfaces are complementary), R7 (per-request header vs server-wide config are different layers), R8 (header casing is a non-issue), R9 (five distinct model listings). These are structural facts about the files.
- The JSON-RPC error-code table and the `?handshake=1` / `426` behaviour — internally consistent and the standard behaviour of those protocols.
- The auth model (Bearer token, session cookie, or `REQUIRE_API_KEY=false`) — stated identically by all four members.

**Medium confidence** (coherent and consistent with the curated members, but not tested against a running server):

- **R1** (`/api/v1` as canonical). Strongly supported by the weight of `/api` paths across the family and by `omni-models`, and weakened only by the fact that the curated, human-authored content uses `/v1`. This is why the rule is *probe, don't assume*. No web source could corroborate either prefix — the search returned nothing.
- **R2** (env-var reconciliation) — the three curated members agree on `OMNIROUTE_URL`+`OMNIROUTE_KEY`, but `OMNIROUTE_TOKEN` was never confirmed as an alias.
- **R3** (`http` by default) — inherited from the `omni-cli` sibling's R2, which was reasoned the same way rather than observed.
- The per-capability error inventories and limits (25 MB audio, 2048-item embedding batches, the supported audio and response formats) — as documented by the project's own curated content, not independently confirmed.
- `LIVE_WS_PORT=20129`, the `/live` path, the `requests`/`combo`/`credentials` topics and the 15 s heartbeat — from one generated section only.

**Low confidence / unverified**:

- **The MCP tool and scope counts (R4):** 37, 16, 13 and 26 all appear and none is confirmed. Never quote them.
- **The A2A skill count (R5):** 6 vs 5. `list-capabilities` is inferred from prose.
- **The `POST /api/models/alias` payload** — the member shows `-d '{}'` and defers to the OpenAPI spec. Look it up before calling.
- **The RTK claims: "47 filters" and "20–40% token savings."** Vendor figures. Measure with the CLI's `compression preview` / `compression stats` before repeating them.
- **Curated-only REST paths:** `/v1/images/edits`, `/v1/images/variations`, `/v1/web/search`, `/v1/web/fetch`, and the kind-filtered `/v1/models/<kind>` listings. They appear only in the curated section and not in the OpenAPI-derived route list — confirm with `scripts/probe-base-path.sh`.
- **`POST /api/v1/ocr` and `/api/v1/audio/translations` request bodies** — documented as Mistral- and Whisper-compatible respectively, with telemetry headers, but no payload is given.
- **Current models, voices, sizes, dimensions and prices.** This is a capability map, not a catalog snapshot. Always re-query (`/api/v1/models`, `/v1/models/<kind>`) rather than trusting any model id written here — `dall-e-3`, `tts-1`, `whisper-1`, `text-embedding-3-large`, `tavily/search`, `jina/reader` are examples of shape, not recommendations.
- **Whether OmniRoute is the product on your port 20128 at all.** Confirm before trusting any of this.

---

## Dropped content, and why

Removed as noise rather than merged:

- **The identical auth boilerplate** repeated verbatim in all four members ("All requests require a valid Bearer token or session cookie. Obtain a token via `POST /api/auth/login` or configure `REQUIRE_API_KEY=false`…"). Consolidated once into Prerequisites.
- **The identical "See the full OpenAPI specification" paragraph** in all four members. Consolidated into one reference.
- **The `<!-- generated by src/lib/agentSkills/generator.ts … -->` banners and `<!-- skill:custom-start -->` markers** — build artifacts with no operational value.
- **Placeholder curl bodies** (`-d '{}'`) — replaced with real payloads where the curated content supplied one; where it did not (`/api/models/alias`), the endpoint is kept and the payload is explicitly marked as *see OpenAPI* rather than being invented.
- **`omni-inference`'s duplicate `/api/v1/providers/{provider}/…` variants** for chat, embeddings and images — collapsed into one "provider-pinned" row in Mode 02 plus a note, since the three are the same idea applied to three endpoints.
- **External skill cross-links** (`https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/skills/omniroute/SKILL.md` and the two `docs/frameworks/*.md` links) — the merged skill is self-contained by requirement, and the `SKILL.md` link points at the files this consolidation replaces. The two framework-doc links (A2A-SERVER.md, MCP-SERVER.md) are the one thing worth remembering exist; they are not repeated as load-bearing references.
- **The contradictory MCP/A2A counts** (R4, R5) — kept as an explicit *warning not to quote them*, not as content.
