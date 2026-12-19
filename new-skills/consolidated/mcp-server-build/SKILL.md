---
name: mcp-server-build
description: Build, scaffold, and validate production-grade MCP servers from OpenAPI contracts. Use when exposing a REST API to an LLM agent, generating a Python or TypeScript MCP server from an OpenAPI spec, validating MCP tool manifests for naming/schema/description quality, replacing brittle browser automation with typed tools, or auditing an existing MCP server's tool contracts before publishing.
version: 2.0.0
metadata:
  family: mcp-server-build
  domain: engineering
  source_members:
    - mcp-server-builder
  languages: [python, typescript]
  requires:
    python_scaffold: [fastmcp, httpx]
    typescript_scaffold: [fastmcp]
    optional: [pyyaml]
  inherited_from: mcp-server-builder (single-member family; consolidated and bug-fixed)
---

# MCP Server Build

Design and ship production-ready MCP servers from API contracts instead of hand-written
one-off tool wrappers. OpenAPI is the source of truth; the tool contract is the deliverable.

**Tier:** POWERFUL
**Category:** Engineering
**Domain:** AI / API Integration

## When to Use

- You need to expose an internal or external REST API to an LLM agent.
- You are replacing brittle browser automation with typed, callable tools.
- You want one MCP server shared across teams and assistants.
- You need repeatable quality checks before publishing MCP tools.
- You are bootstrapping an MCP server from an existing OpenAPI spec.
- You are auditing an already-deployed MCP server whose tool contracts were never reviewed.

## Core Capabilities

- Convert OpenAPI paths/operations into MCP tool definitions.
- Generate starter server scaffolds (Python or TypeScript) that already wire auth, timeouts,
  path-parameter interpolation, and the structured error contract.
- Enforce naming, descriptions, and schema consistency.
- Validate MCP tool manifests for common production failures.
- Apply versioning and backward-compatibility checks.
- Separate transport/runtime decisions from tool contract design.

## Modes

Three entry points share one toolset. Pick by what you already have.

### Mode A — OpenAPI-First Scaffold (greenfield, spec available)

*Source: mcp-server-builder "OpenAPI to MCP Scaffold" workflow.*

Generate the manifest plus a runnable contract stub from a spec, then fill in logic.

```bash
python3 scripts/openapi_to_mcp.py \
  --input openapi.json \
  --server-name billing-mcp \
  --language python \
  --output-dir ./out \
  --format text
```

Stdin works too (JSON always; YAML when PyYAML is installed):

```bash
cat openapi.yaml | python3 scripts/openapi_to_mcp.py --server-name billing-mcp --language typescript
```

Outputs: `tool_manifest.json`, `server.py` or `server.ts`, and a summary (JSON or text).

### Mode B — Contract-Only (no spec, or spec is wrong/untrusted)

Write `tool_manifest.json` by hand following the Extraction Rules below, then validate it and
scaffold from it. Use when the OpenAPI spec is missing, stale, or describes a private API surface
that should not be mirrored 1:1 into agent tools. The validator accepts any manifest, not just
generated ones.

### Mode C — Brownfield Audit (server already deployed)

Run the validator over the shipped manifest to find contract debt before it breaks clients:

```bash
python3 scripts/mcp_validator.py --input existing_manifest.json --strict --format text
```

Treat every finding as a changelog item, not necessarily a hotfix — see Versioning Strategy.

## Extraction Rules (contract quality starts here)

*Source: references/openapi-extraction-guide.md.*

1. Prefer `operationId` as the tool name; it is the only stable, spec-author-controlled identifier.
2. Without `operationId`, fall back to `<method>_<path>` sanitized to snake_case.
3. camelCase operationIds are converted to snake_case (`listCustomers` → `list_customers`) so
   generated names satisfy the skill's own naming guidance.
4. Pull `summary` for the tool description; fall back to `description`.
5. Merge path and query parameters into `inputSchema.properties`.
6. Merge `application/json` request-body object properties when available.
7. Preserve `required` from both parameters and request body.

Good names: `list_customers`, `create_invoice`, `archive_project`.
Avoid: `tool1`, `run`, `get__v1__customer___id`.

Schema invariants enforced by the validator:

- `inputSchema.type` must be `object`.
- Every `required` key must exist in `properties`.
- Include concise descriptions on high-risk fields (IDs, dates, money, destructive flags).

## Step-by-Step Procedure

1. **Obtain the contract.** Locate or author the OpenAPI spec. If none exists, switch to Mode B.
2. **Generate.** Run `openapi_to_mcp.py` (Mode A). Read the printed warnings — they flag real
   extraction hazards (see Known Limitations), not style.
3. **Fix naming.** Confirm verb-first snake_case names. Rename in the *spec*, not the manifest, so
   regeneration stays honest.
4. **Write real descriptions.** Every tool description must state intent and expected result in
   action-verb form. Path-stub descriptions ("GET /v1/customers") are blocked at validation.
5. **Add safety inputs.** Mark destructive tools and give them an explicit confirmation parameter
   (e.g. `confirm: true`). The generator cannot infer destructive intent — this is a manual step.
6. **Validate.** `mcp_validator.py --strict`. Structural errors must be zero before integration.
7. **Implement handlers.** Replace placeholder logic inside the generated stub; keep tool names and
   input schemas stable once published.
8. **Test.** Unit the OpenAPI→tool transformation; snapshot `tool_manifest.json` and review diffs in
   the PR; call handlers against staging; simulate 4xx/5xx and confirm structured error responses.
9. **Publish-gate.** Re-run with `--strict-warnings` at the release boundary only.
10. **Changelog.** Record new/changed/removed tool contracts per release.

## Conflict Resolutions (decision rules)

**R1 — Generator emits path-stub descriptions; validator rejects them.**
Not a contradiction — a deliberate two-stage design. *Use the stub during scaffolding* (fast
bootstrap), *never at publish* (an agent cannot select a tool from "GET /v1/widgets"). The
manifest carries `x-openapi.description_source` so you can tell emitted stubs from authored text.
Rule: stubs are allowed in `./out`, forbidden in anything that ships.

**R2 — `--strict` vs `--strict-warnings`.**
Use `--strict` in every CI run: it gates structural correctness only (duplicate names, bad schema
shape, required-key orphans) — zero false positives. Use `--strict-warnings` only at the publish
gate: the verb-first-name and description-length checks are heuristics and produce false positives
on noun-verbs (`email`, `filter`, `format`, `ok`). Enforcing them on every commit would train teams
to ignore the gate.

**R3 — Python vs TypeScript runtime.**
Complementary, not competing. Choose **Python** for fast iteration, data-heavy backends, and
backend-heavy teams. Choose **TypeScript** for unified JS stacks and tighter frontend/backend
contract reuse. Keep tool contracts identical across both — the manifest, not the scaffold, is the
contract.

**R4 — Single server vs split domain servers.**
Single MCP server: easiest operations, broader blast radius. Split per domain: cleaner ownership
and safer change boundaries. Rule: split when more than one team needs to ship tool changes on
independent schedules, or when one domain's auth surface should not be reachable from another's
tools.

**R5 — Flat parameter merge loses parameter location.**
Extraction Rules 5–6 merge query params and body properties into one flat `inputSchema`, because
an MCP tool takes exactly one input object. Consequence: a parameter that is a query param in the
spec is sent in the request body by the generated stub for non-GET methods. The generator warns
when a query parameter name collides with a body property (the dangerous case). Rule: treat
query/body placement as an explicit review step per tool after generation, and fix it in the spec
or the handler — never silently accept the flat merge for mixed query+body operations.

**R6 — Secrets placement.**
Always env, never in tool schemas. The generated stub reads `API_BASE` / `API_TOKEN` / `API_TIMEOUT`
from the environment and fails loudly with an actionable message when unset. No secret ever appears
in the manifest.

## Contract Quality Gates

Before publishing a manifest, every item must hold:

1. Every tool has a clear verb-first name.
2. Every tool description explains intent and expected result.
3. Every required field is explicitly typed.
4. Destructive actions include confirmation parameters.
5. Error payload format is consistent across all tools.
6. Validator returns zero errors in `--strict` mode.

The full reviewer checklist lives in `references/validation-checklist.md`.

## Output Format

**Generator (`--format text`):**
```
MCP scaffold generated
- server: billing-mcp
- language: python
- tools: 3
- manifest: /out/tool_manifest.json
- scaffold: /out/server.py
- warning: <extraction hazard, if any>
```
`--format json` emits the same fields as an object (with a `warnings` array) for CI consumption.

**Validator (`--format text`):** tool count, error count, warning count, then each finding
prefixed `- `. `--format json` emits `{errors, warnings, tool_count}`.

Exit codes (both scripts): `0` success, `1` validation failure under strict mode, `2` CLI/input
failure (missing file, bad JSON, empty stdin). Wire CI to treat `2` as a pipeline error, not a
contract failure.

## Script Interfaces

- `python3 scripts/openapi_to_mcp.py --help`
  Reads OpenAPI from `--input` or stdin (JSON always; YAML with PyYAML).
  Produces manifest + server scaffold. Emits JSON summary or text report.
- `python3 scripts/mcp_validator.py --help`
  Validates a manifest from `--input` or stdin. `--strict` fails on errors;
  `--strict-warnings` additionally fails on warnings (publish gate).

## Known Limitations

- **Query/body placement** is flattened (see R5). Mixed query+body operations need manual review.
- **Destructive-tool confirmation parameters** are not auto-added; intent is not inferable from a
  spec. Add them by hand at step 5.
- **Auth is assumed Bearer header.** API-key, mTLS, or OAuth-flavored upstreams require editing the
  generated `_call` / `call` helper.
- **Response shaping is pass-through.** Large payloads are not paginated or truncated by the stub;
  the checklist requires you to handle that per tool.
- **`allOf`/`oneOf`/`$ref` request bodies are not resolved** — only flat `object` schemas are merged.
  Specs using composition need Mode B for those operations.

## Versioning Strategy

- Additive fields only for non-breaking updates.
- Never rename tool names in-place.
- Introduce new tool IDs for breaking behavior changes; keep the old tool with a sunset timeline in
  its description.
- Maintain a changelog of tool contracts per release.
- Keep backward compatibility for one release window minimum.

## Security Controls

- Keep outbound host allowlist explicit; do not proxy arbitrary URLs from user-provided input.
- Redact secrets and auth headers from logs.
- Rate-limit high-cost tools and add request timeouts (`API_TIMEOUT`, default 30s in the scaffold).
- Secrets in env, never in schemas (R6).

## Architecture Decisions

- Python runtime: faster iteration, data pipelines, backend-heavy teams.
- TypeScript runtime: shared types with JS stack, frontend-heavy teams.
- Single MCP server: easiest operations, broader blast radius.
- Split domain servers: cleaner ownership and safer change boundaries.

## Reference Material

- [references/openapi-extraction-guide.md](references/openapi-extraction-guide.md) — naming and schema rules.
- [references/python-server-template.md](references/python-server-template.md) — minimal hand-written Python server.
- [references/typescript-server-template.md](references/typescript-server-template.md) — minimal hand-written TypeScript server.
- [references/validation-checklist.md](references/validation-checklist.md) — full reviewer checklist.
- [scripts/openapi_to_mcp.py](scripts/openapi_to_mcp.py), [scripts/mcp_validator.py](scripts/mcp_validator.py) — the tooling itself.

## Confidence & Unverified Claims

- **High** — the generator and validator were executed end-to-end against a synthetic OpenAPI spec
  and a live mock upstream. Verified: JSON and YAML input, stdin input, both languages, path-parameter
  interpolation (`DELETE /v1/customers/{id}` → `/v1/customers/abc-123`), query vs body routing, the
  `{"error": {"code","message","details"}}` contract on 4xx, all validator error classes (duplicate
  names, non-object schema, orphaned required keys), path-stub description rejection, collision
  warnings, and clean exit codes 0/1/2. The generated TypeScript scaffold passes `tsc --noEmit`
  (only ambient `fastmcp`/`process` stubs were needed, since those are runtime dependencies).
- **Medium** — the FastMCP decorator/registration API in the scaffolds matches the
  `references/*-server-template.md` examples shipped with the source skill, but the exact FastMCP
  version in the user's environment was not pinned or run; treat the decorator shape as the
  documented interface and adjust to the installed version if it differs.
- **Low / unverified** — no claim is made about FastMCP's transport behaviour (stdio vs SSE/HTTP),
  discovery, or hosting story. The generated `.run()` call is the documented entry point only.
  Performance characteristics of generated servers under load were not measured.
- The `COMMON_VERBS` list in the validator is an advisory heuristic by design; false positives on
  noun-verbs are expected and documented in the warning text itself.
