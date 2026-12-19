---
name: agent-cli-customization
description: >-
  Guide and reference for the Google Antigravity (AGY) customization system. Use
  when: creating or explaining Antigravity skills, rules, plugins, hooks, or MCP
  servers; questions about customization loading priority, discovery locations, or
  progressive disclosure; or packaging team customizations for version-controlled
  sharing. Covers .agents/ workspace discovery, ~/.gemini/config global config,
  skills.json / plugins.json registration, and hook event contracts.
version: 1.1.0
metadata:
  source: agy-customizations
  domain: devtools
  updated: 2026-09-17
---

# Antigravity (AGY) Customization System

Google Antigravity can be tailored with five first-class customization types. This
skill explains how to choose between them, where they are discovered, and how
precedence is resolved when several apply.

The customization surfaces this skill covers (skills, rules, plugins, hooks, MCP)
are confirmed to exist in the official Antigravity documentation. Note that
Antigravity also ships a **Sidecars** customization type, which the source material
did not cover — see the live docs at `https://antigravity.google/docs/sidecars`.

## When to Use

- The user wants to teach the agent a new multi-step procedure or workflow.
- The user wants to enforce a coding style, API restriction, or local guideline.
- The user wants to run a script at a specific agent lifecycle point (pre-tool,
  post-tool, before/after model invocation, on stop).
- The user wants to connect the agent to an external service or custom tool.
- The user wants to package and distribute a set of customizations to a team.
- The user asks how customizations are discovered, deduplicated, or ordered.

## Modes / Frameworks — Choosing a Customization Type

| Type | Config File/Folder | Scope | Best For | Detail |
|------|--------------------|-------|----------|--------|
| **Rules** | `GEMINI.md`, `AGENTS.md` | Contextual / hierarchical | Enforcing coding styles, API restrictions, local guidelines | [references/rules.md](references/rules.md) |
| **Skills** | `skills/<name>/SKILL.md` | On-demand (progressive disclosure) | Teaching multi-step procedures, runbooks, tool workflows | [references/skills.md](references/skills.md) |
| **Plugins** | `plugins/<name>/plugin.json` | Bundle | Packaging related skills, rules, hooks, and MCP configs into one unit | [references/plugins.md](references/plugins.md) |
| **Hooks** | `hooks.json` | Lifecycle event | Running scripts at specific agent lifecycle points (e.g. pre-tool execution) | [references/hooks.md](references/hooks.md) |
| **MCP Servers** | `mcp_config.json` | Tool integration | Connecting the agent to external services and custom tool providers | [references/mcp_servers.md](references/mcp_servers.md) |

### Decision rule

- Need the agent to **always** follow a constraint in some directory → **Rule**.
- Need a **repeatable procedure** the agent runs on demand → **Skill**.
- Need to **react to agent lifecycle events** (gate, audit, auto-fix) → **Hook**.
- Need to **expose external tools** to the agent → **MCP server**.
- Need to **ship several of the above together** → **Plugin**.

## Procedure

### 1. Pick the customization type

Apply the decision rule above. If more than one applies, build the primary one and
consider a plugin if you need to bundle them.

### 2. Place it in a discovery location

Antigravity discovers customizations by traversing specific directories:

1. **Workspace customizations** (project-specific) — `.agents/`
   (also `.agent/`, `_agents/`, `_agent/`) at the project root. Check these into
   version control to share with the team. The agent walks from the current working
   directory up to the repository root (the folder containing `.git`) to find them.
2. **Directory & project rules** (hierarchical) — `GEMINI.md`, `AGENTS.md`,
   `.agents/rules/*.md`. As files are opened or edited, the agent walks up from the
   file's directory to the repository root, loading every rule it finds.
3. **Global configuration** (machine-local) — `~/.gemini/config/`. Applies to every
   project and workspace on the machine.

### 3. Respect loading priority

Priority, highest to lowest:

1. **Workspace project** — hierarchical discovery walking up from CWD to the
   repository root.
2. **Declared configurations** — customizations explicitly listed in `skills.json`
   or `plugins.json` in the workspace.
3. **Global discovery** — `~/.gemini/config/`.
4. **Built-in customizations** — default skills bundled with the application.
5. **Global declared configurations** — explicitly listed in global JSON configs.

On a **naming conflict** (e.g. two skills with the same name), the higher-priority
customization overrides the lower-priority one.

### 4. Follow the format for that type

Each type has its own spec — see the reference files. The two things every type
shares:

- **Progressive disclosure** — skills are not loaded into context by default; only
  their `name` and `description` are injected. Full content loads only when the
  model or user activates it. Rules behave similarly: only `always_on` rules load
  unconditionally; `trigger: model_decision` rules load on demand. This protects
  the context window.
- **Deduplication** — all customizations (especially rules) are deduplicated by
  resolved file path. A rule file is never injected more than once in a single
  conversation turn, even if it matches several trigger conditions.

### 5. Verify

- For skills: confirm the `SKILL.md` frontmatter has `name` (lowercase, hyphenated)
  and `description`, and that the description states **what** the skill does and
  **when** to use it (third person).
- For hooks: confirm the hook reads its JSON payload from **stdin** and writes its
  JSON result to **stdout**, with all keys in **camelCase** (protojson encoding).
- For MCP: confirm the transport is either stdio (`command`/`args`/`env`) or SSE
  (`serverUrl`).
- For plugins: confirm a `plugin.json` marker file exists at the plugin root.

### 6. Share with a team (optional)

Commit customizations to a shared repository directory (e.g.
`tools/agents/skills/`) and commit a `skills.json` at the repository root pointing
to it with a workspace-relative path:

```json
{
  "entries": [
    { "path": "tools/agents/skills" }
  ]
}
```

When teammates clone the repo, the agent automatically discovers
`.agents/skills.json` and loads the shared skills. See
[references/json_configs.md](references/json_configs.md) for the full schema
(`entries`, `inherits`, `include_only`, `exclude` regex filters) and path
resolution rules (absolute, `~/` home-relative, workspace-relative).

## Hook Event Contract (quick reference)

Hooks receive a JSON object on stdin and must emit a JSON object on stdout.

| Event | Fires | Structure | Matcher? |
|-------|-------|-----------|----------|
| `PreToolUse` | Before a tool step executes | Grouped (`matcher` + `hooks`) | Yes — tool name regex |
| `PostToolUse` | After a tool step completes | Grouped (`matcher` + `hooks`) | Yes |
| `PreInvocation` | Before the model is called | Flat (list of handlers) | No |
| `PostInvocation` | After tool calls finish | Flat | No |
| `Stop` | When the execution loop terminates | Flat | No |

`PreToolUse` may return `decision: allow | deny | ask | force_ask`, an optional
`reason`, temporary `permissionOverrides`, and a shallow `overwrite` object merged
into the tool call's arguments. Only `type: "command"` hooks are supported, hooks
run synchronously and block the agent loop, and the default timeout is 30 seconds.

## Output Format

When helping build a customization, deliver the file(s) plus a one-line statement
of where each was placed and which discovery location picks it up, e.g.:

```text
Created .agents/skills/deploy-runbook/SKILL.md
Discovered by: workspace hierarchical discovery (walks CWD → repo root)
Priority: 1 (highest) — overrides any same-named global or built-in skill
```

## Conflict Resolutions & Decision Rules

| Question | Decision rule |
|----------|---------------|
| Rule vs skill for the same guidance? | **Use a rule** for constraints that must *always* hold in a directory scope; **use a skill** for procedures that should load only on demand. Rules are always-on; skills are progressive-disclosure. |
| Same skill defined in workspace and global? | **Workspace wins** — priority 1 beats global discovery (priority 3). |
| Customizations outside standard discovery locations? | **Register them explicitly** via `skills.json` / `plugins.json` rather than hoping for discovery. |
| Hook key naming? | **camelCase** (`conversationId`, `stepIdx`) — protojson encoding. snake_case keys will not be recognized. |
| Plugin vs loose customizations? | **Plugin** when distributing to others (namespacing prevents collisions); loose files are fine for a single workspace. |

## Confidence & Unverified Claims

- **Verified (high confidence):** Antigravity's documentation confirms the
  customization surfaces — Skills, Rules, Plugins, Hooks, MCP — plus Sidecars, all
  under `https://antigravity.google/docs/*`. The docs site exists and resolves
  (it redirects `/docs` → `/docs/getting-started`).
- **Medium confidence:** discovery paths (`.agents/`, `~/.gemini/config/`), the
  five-level priority order, progressive disclosure, deduplication, and the
  `skills.json`/`plugins.json` schema are reproduced from the source skill's
  internal docs. They are internally consistent but were not line-by-line
  confirmed against the live docs — re-check against
  `https://antigravity.google/docs/skills` and `.../docs/plugins` before relying on
  exact field names.
- **Unverified — hook event names and payloads:** the `PreToolUse` /
  `PostToolUse` / `PreInvocation` / `PostInvocation` / `Stop` contract, the
  `decision` enum, and the `overwrite` merge semantics come from the source docs
  and were not confirmed against live documentation. Treat as a plausible schema;
  validate with a real hook before production use.
- **Unverified — version pinning:** the source docs reference product-specific
  directories (`antigravity-cli/`, `antigravity/`, `antigravity-ide/`) in hook
  payloads; these track specific Antigravity versions and may change between
  releases.
- **Gap:** Sidecars are a documented customization type not covered here. If the
  user asks about sidecars, fetch `https://antigravity.google/docs/sidecars`.
