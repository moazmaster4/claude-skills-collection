---
name: cli-reference-guide
description: >-
  Guide, quick reference, and sitemap for Google Antigravity (AGY): the AGY CLI
  (agy), the Antigravity 2.0 desktop app, the Antigravity IDE extensions, and the
  Antigravity Python SDK. Use when: the user asks how to use, configure, install,
  or customize Antigravity, AGY, the agy CLI, Antigravity 2.0, the IDE extensions,
  the Python SDK, slash commands, keybindings, skills, rules, MCP, sidecars, or
  hooks. Provides offline subdocs plus a hybrid-retrieval rule for fetching live
  docs.
version: 1.1.0
metadata:
  source: antigravity_guide
  domain: devtools
  updated: 2026-09-17
---

# Google Antigravity (AGY) Guide & Sitemap

Google Antigravity is an AI-first development platform with four documented
surfaces. Depending on which surface the user asks about, read the matching
offline subdoc, and fetch live docs when the question needs the newest
information.

## When to Use

- The user asks about **any** Antigravity surface: the `agy` CLI, the Antigravity
  2.0 desktop app, the IDE extensions, or the Python SDK.
- The user asks how to **install, configure, or customize** Antigravity (skills,
  rules, plugins, hooks, MCP, sidecars).
- The user asks about **slash commands, keybindings, settings, or permissions**.
- The user wants the authoritative/latest answer rather than the cached offline
  summary.

## The Four Surfaces

| Surface | What it is | Offline subdoc |
|---------|-----------|----------------|
| **Antigravity CLI (`agy`)** | Terminal-based interface for fast agent interaction | [references/cli.md](references/cli.md) |
| **Antigravity 2.0** | Desktop application that launches and monitors agents | [references/app.md](references/app.md) |
| **Antigravity for IDEs** | Extensions for VS Code, Visual Studio, JetBrains, Zed, and Xcode | [references/ide.md](references/ide.md) |
| **Antigravity SDK** | Public Python SDK for programmatic agent orchestration | [references/sdk.md](references/sdk.md) |

> **Correction from the source skill:** the IDE surface is a set of **IDE
> extensions** for several editors (VS Code, Visual Studio, JetBrains, Zed, Xcode),
> not a single standalone "Antigravity IDE" product. The offline subdoc's
> description as a standalone VS Code-based IDE is inaccurate; treat the extension
> list as authoritative. See "Confidence & unverified claims" below.

## Modes / Frameworks — Hybrid Retrieval

This skill deliberately keeps two retrieval modes and the choice is load-bearing.

### Mode A: Offline subdocs (fast, cached)

Read the relevant file under `references/`. Use when the user needs a quick
orientation, a conceptual overview, or a stable fact (surface capabilities,
settings categories, SDK quickstart shape).

**Mode A is right when:** the answer is structural and slow-moving — "what does the
settings sidebar contain", "how do I stream tokens in the SDK", "how do I exit the
CLI".

### Mode B: Live docs (authoritative, current)

Fetch the official page. Use when the user asks for the **latest updates**, exact
slash-command lists, advanced Vertex AI integrations, version numbers, or complex
setups the offline subdocs do not cover.

**Mode B is right when:** the user says "latest", "current", "what's new"; the
question is about a specific command/flag; or the offline doc says "fetch the live
page" for the detail.

### Sitemap (live docs)

- **Main documentation home:** `https://antigravity.google/docs`
- **Skills:** `https://antigravity.google/docs/skills`
- **Rules:** `https://antigravity.google/docs/rules-workflows`
- **Hooks:** `https://antigravity.google/docs/hooks`
- **Plugins:** `https://antigravity.google/docs/plugins`
- **Sidecars:** `https://antigravity.google/docs/sidecars`
- **MCP:** `https://antigravity.google/docs/mcp`
- **Browser automation & testing:** `https://antigravity.google/docs/ide/browser`
- **Agent permissions & security:** `https://antigravity.google/docs/permissions`
- **Changelog & release notes:** `https://antigravity.google/changelog`
- **Troubleshooting & support:** `https://antigravity.google/support`

CLI-specific pages referenced by the offline subdoc:

- Features & subagents: `https://antigravity.google/docs/cli/features`
- Best practices: `https://antigravity.google/docs/cli/best-practices`
- CLI reference: `https://antigravity.google/docs/cli/reference`

## Procedure

1. **Identify the surface.** Map the question to CLI / 2.0 / IDE / SDK. If it is
   about a customization mechanism (skills, rules, hooks, plugins, MCP, sidecars),
   note that these are shared across surfaces and documented per-surface.
2. **Read the offline subdoc** for that surface in `references/`.
3. **Decide recency need.** If the user wants the latest or exact command/setting
   detail, fetch the corresponding live page above.
4. **Answer, and cite which mode you used.** If you answered from the offline
   subdoc, say so; if from live docs, link the page.

## Surface Quick Reference

### AGY CLI

- **Launch:** run `agy`. **Exit:** `Ctrl+D Ctrl+D` (or `/exit` or `/quit`).
- **Flags & subcommands:** `agy --help`.
- **Slash commands (inside the TUI):** launch `agy` and run `/help`.
- **Config file:** `~/.gemini/antigravity-cli/settings.json`.
- For the full settings list and slash-command reference, fetch
  `https://antigravity.google/docs/cli/reference`.

### Antigravity 2.0 (desktop)

Left-hand sidebar provides: New Conversation, Projects, Scheduled Tasks (cron and
one-time timers), Skills & Customizations, Settings. The chat canvas supports
slash commands, `@` mentions (files, folders, previous conversations, terminal
sessions, rules, MCP servers/tools), and media uploads.

Global settings cover model selection, tool execution policy
(`always-proceed` / `request-review` / `strict` / `proceed-in-sandbox`), terminal
sandbox, non-workspace file access (`allow`/`ask`/`deny`), internet access policy,
permission grants, command allow/deny lists, browser allowlist, artifact review
mode, notifications, and appearance. Project-level settings may override a subset
(file access, internet access, sandbox, auto-execution, artifact review,
permission grants).

### Antigravity for IDEs

Three interaction modalities: **autocomplete** (tab to accept, `esc` to cancel,
word-by-word with `⌘`/`Ctrl`+`→`), **inline command** (`⌘`/`Ctrl`+`I` on a
selection for targeted edits, or at the cursor for net-new code), and **sidebar
chat / agent mode** (multi-step, with planning mode). Editor integrations include
inline code lenses, visual diff overlays, and diagnostic auto-fix from the Problems
pane. The extensions discover project customizations in `<project-root>/.agents/`.

### Antigravity Python SDK

```sh
pip install google-antigravity
```

Install via `pip` (not a manual copy) — the SDK relies on a compiled runtime binary
shipped in platform-specific wheels. The `Agent` class manages the lifecycle behind
an async context manager and defaults to **read-only**; pass
`capabilities=CapabilitiesConfig()` to enable write tools such as `run_command` and
`edit_file`. Responses stream tokens, `response.thoughts` streams reasoning deltas,
and `response.tool_calls` yields typed tool-call events. An interactive loop is
available via `google.antigravity.utils.interactive.run_interactive_loop`.

## Output Format

Answer directly, then state the provenance of the answer:

```text
<answer>

Source: offline subdoc references/<file>.md (cached; verified as of skill build)
   — or —
Source: https://antigravity.google/docs/<page> (live, fetched)
```

## Conflict Resolutions & Decision Rules

| Question | Decision rule |
|----------|---------------|
| Offline subdoc vs live docs disagree? | **Live docs win.** The offline subdocs are a cache; the sitemap is the source of truth. Report the discrepancy so the subdoc can be refreshed. |
| User wants exact command/flag list? | **Always fetch live** (`/docs/cli/reference`). Offline subdocs deliberately point to the live page instead of duplicating command lists, which drift between releases. |
| User asks about the "Antigravity IDE" as a product? | Clarify it is **IDE extensions** across VS Code, Visual Studio, JetBrains, Zed, and Xcode — not a single standalone IDE. |
| Question about customizations (skills/rules/hooks/MCP)? | These are shared, not surface-specific. Read `references/` for the surface, then the customization page on the live sitemap. |
| SDK install method? | **`pip install google-antigravity`** — the compiled runtime binary requires the platform wheel. |

## Confidence & Unverified Claims

- **Verified (high confidence):** all four surfaces exist in the official
  documentation. The docs site resolves and its navigation lists Antigravity 2.0,
  AGY CLI, Antigravity SDK, and "Antigravity for IDEs", each with its own page
  tree covering customizations (MCP, Skills, Rules, Plugins, Hooks, Sidecars).
- **Verified correction:** the IDE surface is **IDE extensions** for VS Code,
  Visual Studio, JetBrains, Zed, and Xcode. The offline `references/ide.md`
  describes "a standalone, AI-first IDE (built on VS Code)" — that description is
  not supported by the live docs and should not be repeated as fact.
- **Unverified — version numbers:** the offline subdocs imply specific versions;
  the live docs showed different version numbers for different surfaces, and these
  change per release. Never quote a version number without fetching the live page.
- **Unverified — CLI specifics:** the `Ctrl+D Ctrl+D` exit shortcut, the
  `~/.gemini/antigravity-cli/settings.json` config path, and the exact slash-command
  list come from the offline subdoc and were not confirmed against the live CLI
  reference. Fetch `https://antigravity.google/docs/cli/reference` before asserting
  them.
- **Unverified — SDK API surface:** the `Agent` / `LocalAgentConfig` /
  `CapabilitiesConfig` shape, `response.thoughts`, `response.tool_calls`, and
  `run_interactive_loop` are from the offline subdoc. The import path
  `google.antigravity` and the default read-only behaviour are plausible but should
  be confirmed against the SDK's own docs or the
  `google-antigravity/antigravity-sdk-python` repository.
- **Stale-risk:** this skill is a cache. Any answer about commands, settings, or
  versions should be re-fetched if it matters.
