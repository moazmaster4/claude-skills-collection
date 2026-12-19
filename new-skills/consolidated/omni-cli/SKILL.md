---
name: omni-cli
description: Operate the `omniroute` CLI (npm package `omniroute`, default port 20128) and its REST API. Install and run the server, run `doctor`, manage providers, API keys, OAuth, server contexts and sessions, query the model catalog, build and switch routing combos and fallback chains, send chat completions / streams / REPL, submit batch inference jobs and files, create and run eval suites and scorecards, inspect cost / usage / budgets / pricing, reset circuit breakers, cooldowns and lockouts, read logs / audit / telemetry / policy, configure context engineering and prompt compression (RTK, Caveman, stacked), back up / restore / sync, open tunnels (ngrok, Cloudflare, Tailscale), manage the MCP server, and install skills and plugins into coding CLIs (Claude Code, Codex, Cursor, Cline, Windsurf, and others). Use whenever the user mentions omniroute, OmniRoute, a local model router/gateway on port 20128, provider API key rotation, routing combos or fallback strategies, eval scorecards, prompt compression, or configuring a coding CLI to use an OpenAI-compatible backend.
version: 1.0.0
metadata:
  merged_from_family: omni-cli
  domain: devtools / CLI infra
  members_read: 23
  members:
    - cli-a2a
    - cli-backup-sync
    - cli-batches
    - cli-chat
    - cli-compression
    - cli-contexts
    - cli-cost-usage
    - cli-eval
    - cli-health
    - cli-keys
    - cli-mcp
    - cli-models
    - cli-plugins-skills
    - cli-policy-audit
    - cli-providers
    - cli-resilience
    - cli-routing
    - cli-serve
    - cli-setup
    - cli-skill-collector
    - cli-tunnel
    - config-codex-cli
    - omni-cli-tools
  verified_against: "npm registry: omniroute@3.8.50, engines.node \">=22.22.2 <23 || >=24.0.0 <27\""
---

# omni-cli — the `omniroute` CLI and REST API, consolidated

Merged from 23 members. Four members (`cli-eval`, `cli-providers`, `cli-serve`, `cli-skill-collector`) carry human-curated workflow content; the rest are auto-generated command/flag references. Where the two disagree, the curated content wins and the disagreement is recorded explicitly in [Conflict resolutions](#conflict-resolutions).

---

## When to use

Use this skill when the user needs to do any of the following with OmniRoute (the `omniroute` npm package, a self-hosted LLM router/gateway):

- Install, start, stop, restart, diagnose, or update the server; run `doctor`.
- Wire up a provider (OpenAI-compatible, Anthropic, Gemini, OAuth-based, local, free) and manage its API keys, or rotate/revoke keys.
- List or search models, resolve model aliases, or build a routing combo (priority / weighted / round-robin / failover / cost-optimized).
- Send a one-shot chat completion, stream a response, or drive an interactive REPL.
- Submit batch inference jobs, upload input files, and retrieve batch results.
- Create an eval suite, run it against one or more models, and read a scorecard — including gating CI on a score threshold.
- Inspect spend, token usage, per-key utilization, quotas, or set a budget.
- Debug a failing provider: circuit breakers, cooldowns, lockouts, retry/backoff levels.
- Search logs, audit events, telemetry, or request history; manage access policies.
- Configure context engineering (token budgets, reserve %) or prompt compression (RTK / Caveman / stacked) and preview savings.
- Back up and restore data, sync bundles to another machine, or push to cloud storage.
- Expose the local instance over a public tunnel.
- Inspect, restart, or call tools on the built-in MCP server.
- Discover and install agent skills into coding CLIs, or point a coding CLI (Codex, Claude Code, Crush, CodeWhale, …) at OmniRoute as an OpenAI-compatible backend.
- Drive agent-to-agent (A2A / JSON-RPC 2.0) tasks.

**Do not use** for the REST API of unrelated products, or for a router that is not `omniroute` even if it happens to listen on port 20128 — confirm the binary first with `omniroute --version`.

---

## Prerequisites and connection

Verified against the npm registry (2026-09-19): the package is **`omniroute`**, current version **3.8.50**, and it declares

```
engines.node = ">=22.22.2 <23 || >=24.0.0 <27"
```

That is an exact match for the Node requirement documented in `cli-serve` ("Node.js ≥22.22.2 or ≥24"). **Confidence: high.**

### Install

```bash
npm install -g omniroute          # npm registry
# or use the binary bundled with the OmniRoute desktop app

omniroute --version               # prints installed version
omniroute --help                  # full command tree (250+ commands across 39 groups)
```

Requires Node.js `>=22.22.2 <23` or `>=24.0.0 <27`. (If npm warns `EBADENGINE` your Node is outside that range.)

### Connection — two values, read by every command

| Source   | Variable / Flag                |
|----------|--------------------------------|
| Base URL | `OMNIROUTE_BASE_URL` or `--base-url` |
| API key  | `OMNIROUTE_API_KEY` or `--api-key`   |

Default base URL: `http://localhost:20128` (plain HTTP — see conflict resolution [R2](#r2--http-vs-https-on-localhost20128)).

```bash
export OMNIROUTE_BASE_URL="http://localhost:20128"
export OMNIROUTE_API_KEY="sk-..."          # from Dashboard → API Manager
```

### Global flags

| Flag                | Description                                              |
| ------------------- | -------------------------------------------------------- |
| `--base-url <url>`  | Override server URL for this invocation                  |
| `--api-key <key>`   | Override API key for this invocation                     |
| `--output <format>` | Output format: `table` (default), `json`, `jsonl`, `csv` |
| `--json`            | Shorthand for `--output json`                            |
| `--non-interactive` | Disable prompts — for CI / shell scripts                 |
| `--no-open`         | Don't auto-open the browser on start                     |
| `--port <n>`        | Override default port 20128                              |
| `--help`, `-h`      | Show help for the current command                        |
| `--version`, `-v`   | Print the installed version                              |

### Output formats

```bash
omniroute combo list                      # human-readable table
omniroute combo list --output json        # JSON array
omniroute combo list --output jsonl       # one JSON object per line
omniroute combo list --output csv         # CSV with header row
```

Prefer `--json` / `--output json` whenever the output is piped into `jq` or another command — table output is for humans only.

---

## Modes / frameworks (by sub-domain)

Each mode is credited to its source member. Commands are the canonical form; where a member rendered an ambiguous command name, the group-prefixed path is used (see [R1](#r1--duplicate-command-names-with-different-flags)).

### Mode 01 — Server install, lifecycle, diagnostics
*Credited to: `cli-serve` (curated), `cli-setup`, `cli-health`.*

```bash
omniroute                              # Start server (default port 20128)
omniroute serve                        # Explicit alias
omniroute --port 3000                  # Override port
omniroute --no-open                    # Don't auto-open browser
omniroute --mcp                        # Start as MCP server (stdio transport)
omniroute stop                         # Stop the running server
omniroute restart                      # Restart the server
omniroute dashboard                    # Open dashboard in browser (`open` is an alias)
omniroute status                       # Runtime status (uptime, requests, providers)
```

`serve` flags: `--port`, `--no-open`, `--daemon`, `--log`, `--no-recovery`, `--max-restarts <n>`, `--tray`, `--no-tray`, `--tls-cert <path>`, `--tls-key <path>`.
`dashboard` flags: `--url`, `--port`, `--tui`.
`restart` flags: `--port`.

**Diagnostics** (`doctor` checks: Config, Database, Storage/encryption, Port, Node runtime, Native binary `better-sqlite3`, Memory, Server liveness):

```bash
omniroute doctor                       # Full health check; non-zero exit if any check fails
omniroute doctor --json                # Machine-readable
omniroute doctor --no-liveness         # Skip the HTTP probe
omniroute doctor --host 0.0.0.0        # Override liveness host
omniroute doctor --liveness-url <url>  # Full URL override

omniroute doctor --json | jq '.checks[] | select(.status=="fail")'   # CI filter
```

**Live health** (`cli-health`):

```bash
omniroute health                       # Circuit breakers, cache, memory
omniroute health --verbose --json
omniroute health --alerts-only         # Only problems
omniroute health components            # Per-component status
omniroute health watch --interval <s>  # Live dashboard
```

### Mode 02 — Setup, provisioning, config, autostart
*Credited to: `cli-setup`, `cli-serve` (curated).*

```bash
omniroute setup                        # Step-by-step interactive wizard
```

**Non-interactive (CI / Docker)** — two equivalent routes; see [R8](#r8--setup-flags-vs-environment-variables-for-secrets) for which to use:

```bash
omniroute setup --non-interactive \
  --password 'admin-password' \
  --add-provider \
  --provider openai \
  --api-key 'sk-...' \
  --test-provider
```

Environment variables for non-interactive setup (prefer these for secrets):

| Variable                      | Purpose                                      |
| ----------------------------- | -------------------------------------------- |
| `OMNIROUTE_SETUP_PASSWORD`    | Admin password (≥8 chars)                    |
| `OMNIROUTE_PROVIDER`          | Provider id (e.g. `openai`, `anthropic`)     |
| `OMNIROUTE_PROVIDER_NAME`     | Display name for the connection              |
| `OMNIROUTE_PROVIDER_BASE_URL` | Optional OpenAI-compatible base URL override |
| `OMNIROUTE_API_KEY`           | Provider API key                             |
| `OMNIROUTE_DEFAULT_MODEL`     | Optional default model                       |
| `DATA_DIR`                    | Override OmniRoute data directory            |

**CLI-tool configuration** (which coding CLIs are installed and how they are wired):

```bash
omniroute config list                 # All detected CLI tools + config status (--json)
omniroute config get <tool>           # Current config for one tool (--json)
omniroute config set <tool>           # Write config for a tool (--model, --non-interactive, --yes)
omniroute config validate <tool>      # Validate without writing (--model, --json)
omniroute config opencode             # Generate OpenCode config (--model, --non-interactive, --yes)
omniroute config lang get|set         # UI language (`config set <code>`, `config list`)
```

**Environment** (`env set` applies to the current session only, until restart):

```bash
omniroute env show [--json]           # All OmniRoute environment variables
omniroute env get <KEY>
omniroute env set <KEY> <value>
omniroute config show                 # Effective configuration
```

**Autostart** — Linux registers a **systemd user service** (`~/.config/systemd/user/omniroute.service`) and enables **linger** so the service survives reboot without a graphical login; desktop sessions also add an XDG autostart entry with `--tray`. macOS: LaunchAgent plist. Windows: registry startup entry.

```bash
omniroute autostart enable|disable|toggle|status
```

**Update** (`update` flags: `--check`, `--apply`, `--changelog`, `--dry-run`, `--no-backup`, `--yes`):

```bash
omniroute update --check              # Check for a newer version
omniroute update --apply              # Apply the update
```

**Recovery:**

```bash
omniroute reset-password                              # Interactive admin password reset
omniroute reset-encrypted-columns                     # Dry-run: show encrypted credential columns
omniroute reset-encrypted-columns --force             # Null out encrypted credentials in SQLite
```

Use `reset-encrypted-columns --force` **only** if `STORAGE_ENCRYPTION_KEY` was lost and you must re-enter all provider API keys.

### Mode 03 — Providers, connections, nodes
*Credited to: `cli-providers` (curated), plus generated `cli-providers`.*

```bash
omniroute providers available                    # Full provider catalog
omniroute providers available --search openai    # Filter by id, name, or alias
omniroute providers available --category api-key # Filter by category
omniroute providers available --json

omniroute providers list                         # Connections actually in your DB (--json)
omniroute providers test <id|name>               # Test one configured connection (--json)
omniroute providers test-all                     # Test every active connection (TUI; --json for machine output)
omniroute providers validate                     # Local-only structural validation, no upstream HTTP
omniroute providers status --provider <name>     # Per-provider status
omniroute providers rotate <id|name>             # Rotate a provider's key
```

Catalog categories: `api-key`, `oauth`, `free`, `local`, `combo`.

`providers rotate` flags: `--new-key <key>`, `--from-env <VAR>`, `--oauth`, `--yes`, `--skip-test`, `--dry-run`.

**Provider metrics:**

```bash
omniroute providers metrics --provider <id> --period <p> --watch
omniroute providers metrics --compare <list> --sort-by <field> --limit <n>
omniroute providers metric <connectionId> <metric> --period <p>
```

**Provider nodes** (multi-account routing — attach several keys/accounts to one logical provider for round-robin or failover):

```bash
omniroute nodes list <provider>
omniroute nodes add <provider> --api-key <key>
omniroute nodes remove <provider> <nodeId>
omniroute nodes test <provider> <nodeId>
```

**Connection test harness** (`test-provider test [provider] [model]`; flags `--all-providers`, `--json`, `--latency`, `--repeat <n>`, `--compare <models>`, `--save <path>`):

```bash
omniroute test-provider test --all-providers --latency --json
```

### Mode 04 — OmniRoute API keys, key policies, OAuth
*Credited to: `cli-keys`, `cli-providers` (curated).*

> **Scope note:** these manage the **OmniRoute API keys issued under API Manager** — not provider credentials. For provider credentials see Mode 03; for coding-CLI auth see Mode 18.

```bash
omniroute keys list                     # All OmniRoute API keys (--json)
omniroute keys add <provider> [apiKey]  # Add a key; use --stdin to avoid argv exposure
omniroute keys remove <provider>        # Remove (--yes)
omniroute keys regenerate <id>          # Regenerate (rotate) a key (--yes)
omniroute keys revoke <id>              # Revoke — disables it (--yes)
omniroute keys reveal <id>              # Show the FULL key value (sensitive)
omniroute keys usage <id>               # Usage stats for a key (--limit <n>)
omniroute keys show <id>                # Key details
omniroute keys expiration list          # Key expirations (--days <n> --json)
omniroute keys rotate <id>              # Rotate + revoke the old key atomically (--grace-period <ms>)
```

**Key policies:**

```bash
omniroute keys policy show <id>
omniroute keys policy set <id> --rate-limit 100 --max-cost <n> --allowed-models <list>
omniroute keys set <id> --rate-limit <n> --max-cost <n> --allowed-models <list>
```

**Provider OAuth** (Gemini, Windsurf, Antigravity, …). The `login` command opens the OmniRoute dashboard OAuth flow in a browser:

```bash
omniroute oauth providers                        # OAuth-capable providers
omniroute oauth list                             # OAuth-configured providers
omniroute oauth login <provider>                 # Browser-based OAuth flow (--no-browser, --timeout <ms>)
omniroute oauth status --provider <id>           # Token state + expiry
omniroute oauth refresh                          # Force token refresh
omniroute oauth revoke --connection-id <id>      # Revoke a token (--yes)
omniroute oauth start --import-from-system --social <s>
```

See [R6](#r6--two-oauth-command-sets) for the two OAuth command sets.

### Mode 05 — Model catalog and routing combos
*Credited to: `cli-models`, `cli-routing`, `cli-providers` (curated).*

```bash
omniroute models                                # All models, all providers
omniroute models openai                         # Filter by provider
omniroute models --search gpt                   # Search by name
omniroute models --json
```

**Combos** (routing groups with a strategy across one or more targets):

```bash
omniroute combo list                            # All combos (--json)
omniroute combo create <name> --strategy priority \
  --targets anthropic/claude-opus-4-7,openai/gpt-4o
omniroute combo switch <name>                   # Activate a combo as the default
omniroute combo delete <name>                   # Delete (--yes)
omniroute combo suggest --task "code review"    # Ask OmniRoute to recommend a combo
```

Valid `--strategy` values (as documented in `cli-providers`): `priority`, `weighted`, `round-robin`, `fill-first`, `least-used`, `cost-optimized`, `auto`, `random`, `strict-random`, `p2c`, `reset-aware`, `lkgp`, `context-optimized`, `context-relay`.

**Suggestion engine** (`suggest`; flags `--max-cost <usd>`, `--max-latency-ms <ms>`, `--weights <json>`, `--top <n>`, `--explain`, `--switch`):

```bash
omniroute suggest --max-cost 5 --max-latency-ms 2000 --top 5 --explain --switch
```

### Mode 06 — Chat, streaming, REPL
*Credited to: `cli-chat`.*

```bash
omniroute chat "Summarize this" --model claude-sonnet-4-6 --max-tokens 1024
omniroute chat --file ./input.md --system "Reply as a terse reviewer"
omniroute stream "Explain backpressure" --raw --debug --save ./out.txt
omniroute repl --model claude-sonnet-4-6        # Interactive; --resume <session>
```

`chat [prompt]` flags: `--file <path>`, `--stdin`, `-s|--system <prompt>`, `-m|--model <id>`, `--max-tokens <n>`, `--temperature <t>`, `--top-p <p>`, `--reasoning-effort <level>`, `--thinking-budget <tokens>`, `--combo <name>`, `--responses-api`, `--stream`, `--no-history`.

`repl` flags: `-m|--model`, `--combo <name>`, `-s|--system <prompt>`, `--resume <session>`.

`stream [prompt]` flags: `--file <path>`, `--stdin`, `-m|--model`, `-s|--system`, `--combo <name>`, `--max-tokens <n>`, `--responses-api`, `--raw`, `--debug`, `--save <path>`.

`--combo <name>` routes the request through a routing combo (Mode 05) instead of a single model.

### Mode 07 — Batch inference and files
*Credited to: `cli-batches`.*

```bash
omniroute files upload ./inputs.jsonl
omniroute batches create --endpoint <e> --completion-window <w> --metadata <kv>
omniroute batches submit --endpoint <e> --wait
omniroute batches list --status <s> --limit <n>
omniroute batches get <batchId>
omniroute batches wait <batchId> --timeout <ms>
omniroute batches output <batchId> --out ./results.jsonl
omniroute batches errors <batchId> --out ./errors.jsonl
omniroute batches cancel <batchId>       # --yes
```

File management: `files list --purpose <p> --limit <n>`, `files get <fileId>`, `files content <fileId> --out <path>`, `files delete <fileId> --yes`.

### Mode 08 — Evals and benchmarking
*Credited to: `cli-eval` (curated).*

Evals are automated test suites that score LLM outputs against expected answers or rubrics. Suites and run results are stored in OmniRoute's local database.

**Rubrics:** `exact-match`, `contains`, `llm-judge`, `regex`.

**Samples file** (JSONL, one object per line):

```jsonl
{"input": "What is 2+2?", "expected_output": "4"}
{"input": "Translate 'hello' to Spanish", "expected_output": "hola"}
```

```bash
omniroute eval suites list                                   # --json
omniroute eval suites get <suiteId>

omniroute eval suites create \
  --name "code-quality" \
  --rubric "exact-match" \
  --samples-file ./samples.jsonl
```

Runs are **asynchronous**. Use `--watch` for a live terminal dashboard, or capture the run id and poll:

```bash
RUN_ID=$(omniroute eval suites run <suiteId> --model claude-sonnet-4-6 --output json | jq -r '.id')
omniroute eval get $RUN_ID
```

```bash
omniroute eval list --suite <id> --status <s> --since <ts> --limit <n>
omniroute eval results <runId>            # per-sample results (--failed for failures only)
omniroute eval scorecard <runId>          # full pass/fail per sample
omniroute eval cancel <runId>             # --yes
```

**Scorecard fields per sample:**

```json
{
  "id": "sample-1",
  "score": 0.95,
  "passed": true,
  "input": "What is 2+2?",
  "output": "4",
  "expected": "4"
}
```

**Comparing models** — see the reusable script `scripts/model-compare.sh`:

```bash
for MODEL in claude-sonnet-4-6 gpt-4o gemini-2.0-flash; do
  omniroute eval suites run $SUITE_ID --model $MODEL --output json | jq '{model: .model, score: .score}'
done
```

**CI gating** — see `scripts/eval-ci-gate.sh`. `simulate [prompt]` (`--file`, `-m|--model`, `--combo`, `--reasoning-effort`, `--thinking-budget`, `--explain`) is the lighter-weight single-prompt probe.

`eval run <suiteId>` also accepts `--concurrency <n>` and `--tag <tag>`.

### Mode 09 — Agent-to-agent (A2A)
*Credited to: `cli-a2a`.*

JSON-RPC 2.0 agent-to-agent server.

```bash
omniroute a2a                                    # Start / show the A2A server
omniroute a2a status                             # --json
omniroute a2a card                               # Print the Agent Card JSON
omniroute a2a skills                             # Skills exposed over A2A
omniroute a2a invoke <skill> --input <json>      # or --input-file <path>, --wait, --timeout <ms>
omniroute a2a tasks
omniroute a2a list --status <s> --skill <s> --limit <n> --since <ts>
omniroute a2a get <id>
omniroute a2a cancel <id>                        # --yes
omniroute a2a watch <id>                         # live progress
omniroute a2a stream <id>                        # streamed output
omniroute a2a logs <id>
```

### Mode 10 — Cost, usage, budgets, pricing
*Credited to: `cli-cost-usage`, with the quota surface from `cli-resilience`.*

```bash
omniroute cost --period <range> --group-by <field> --limit <n>     # cost breakdown
omniroute cost --since <date> --until <date>
omniroute usage                                   # request + token usage summary
omniroute usage analytics --period <range> --provider <id>
omniroute usage budget                             # current budget
omniroute usage set <amount> --scope <s> --period <p>
omniroute usage get [scope] | usage reset [scope]
omniroute usage quota --provider <id> --check      # provider quota + reset times
omniroute usage logs --limit <n> --search <q> --since <ts> --follow
omniroute usage utilization --api-key <k>          # per-connection spend
omniroute usage history --limit <n>
omniroute usage proxy-logs --limit <n>
omniroute quota --provider <id> --json             # quota usage + reset times
```

**Pricing management** (local pricing table overrides):

```bash
omniroute pricing                                # pricing overview
omniroute pricing sync --provider <p> --force     # pull latest prices
omniroute pricing list --provider <p> --model <m> --limit <n>
omniroute pricing get <model>
omniroute pricing defaults
omniroute pricing show
omniroute pricing set --input <p> --output <p> --cache-read <p> --cache-write <p>
omniroute pricing diff --model <m>                # local vs synced
```

### Mode 11 — Resilience: breakers, cooldowns, lockouts
*Credited to: `cli-resilience`.*

```bash
omniroute resilience status --provider <p>
omniroute resilience breakers --provider <p>      # circuit-breaker states
omniroute resilience cooldowns --provider <p> --connection-id <id>
omniroute resilience lockouts --provider <p> --model <m>
omniroute resilience reset --connection-id <id> --model <m> --all-cooldowns --yes
omniroute resilience profile
omniroute resilience set --threshold <n> --reset-timeout <ms> --base-cooldown <ms>
```

**Use `resilience reset` when a provider is stuck open** (half-open breaker that never recovers, or a cooldown that never expires). `--all-cooldowns` clears every connection at once — confirm with `--yes`.

### Mode 12 — Logs, audit, policy, telemetry
*Credited to: `cli-policy-audit`, with the `logs` surface also documented in `cli-serve` (curated) and referenced by `cli-eval`.*

```bash
omniroute logs                          # stream live request logs
omniroute logs --json --follow --search <term>
omniroute logs --filter <level> --lines <n> --timeout <ms>
omniroute logs --request-id <id> --status <code> --duration-min <ms> --duration-max <ms>
omniroute logs --combo <name> --export <path>
omniroute logs --base-url <url> --api-key <key>
```

**Audit** (compliance workflows):

```bash
omniroute audit tail --source <s> --follow --limit <n>
omniroute audit search <query> --source <s> --since <ts> --until <ts> --actor <id> --action <a> --limit <n>
omniroute audit export <file> --source <s> --format <f> --since <ts> --until <ts>
omniroute audit stats --source <s> --period <p>
omniroute audit get <id> --source <s>
```

**Access policies:**

```bash
omniroute policy list --kind <k> --scope <s>
omniroute policy get <id>
omniroute policy create
omniroute policy update <id>
omniroute policy delete <id>            # --yes
omniroute policy evaluate --resource <r> --context <json>
omniroute policy export <file> | policy import <file> --overwrite
```

**Telemetry:**

```bash
omniroute telemetry summary --period <p> --compare-to <p>
omniroute telemetry export --out <path> --period <p>
```

### Mode 13 — Context engineering and prompt compression
*Credited to: `cli-contexts` (the `context-eng` group), `cli-compression`. See [R4](#r4--two-compression-configuration-surfaces) for the split between them.*

**Context engineering** — token budgets and reserve for the context pipeline:

```bash
omniroute context-eng config
omniroute context-eng show
omniroute context-eng set --token-budget <n> --reserve-pct <n>
omniroute context-eng analytics --period <p>
omniroute context-eng caveman                      # Caveman-mode configuration
```

**RTK filter sets** (relevance-token-killing filters applied to the context):

```bash
omniroute context-eng rtk
omniroute context-eng filters
omniroute context-eng list
omniroute context-eng add --priority <n> --action <a>
omniroute context-eng remove <id>                  # --yes
omniroute context-eng test
omniroute context-eng raw-output <id>
```

**Compression** — engine selection and savings preview. Prefer the curated `--mode` form (see [R4](#r4--two-compression-configuration-surfaces)):

```bash
omniroute compression status                       # current mode + savings stats
omniroute compression set --mode rtk               # enable RTK compression
omniroute compression set --mode stacked           # RTK + Caveman
omniroute compression set --mode off               # disable
omniroute compression preview --mode rtk --text "..."
omniroute compression stats --period <p>
omniroute compression language-packs
```

Engine-level tuning (`compression configure --engine <e> --caveman-aggressiveness <n> --rtk-budget <n> --language-pack <p>`), plus rule management (`compression rules list`, `compression add --replacement <r>`, `compression remove <id>`), combos (`compression combos`, `compression list`, `compression get`).

**"Context" means three different things** — see [R7](#r7--three-meanings-of-context).

### Mode 14 — Backup, restore, sync, cloud agents
*Credited to: `cli-backup-sync`, plus `backup`/`restore` from `cli-serve` (curated).*

```bash
omniroute backup                       # snapshot config + SQLite DB to ~/.omniroute/backups/
omniroute backup create --name <name> --cloud --encrypt --key-file <path> \
  --exclude <pattern> --retention <n>
omniroute backup enable --cron <expr> --cloud --encrypt --retention <n>
omniroute backup disable
omniroute backup status
omniroute backup auto
omniroute restore                     # restore from a previous snapshot (interactive picker)
omniroute backup restore [backupId] --list --yes
```

**Sync** (move configuration between machines):

```bash
omniroute sync bundle <outPath> --include <list>      # export a bundle
omniroute sync import <bundlePath> --dry-run          # import a bundle
omniroute sync push --target <t> --bundle <list> --dry-run
omniroute sync pull --source <s> --merge|--replace --dry-run
omniroute sync diff --source <s> --target <t>
omniroute sync initialize --from-cloud
omniroute sync status | sync resolve
omniroute sync tokens                               # sync tokens
omniroute sync create --name <n> --scope <s> --ttl <duration>
omniroute sync revoke <id>                          # --yes
omniroute sync list
```

**Cloud agents** (Codex / Devin / Jules-style remote runs):

```bash
omniroute cloud auth --no-browser --timeout <ms>
omniroute cloud create --title <t> --prompt <p>|--prompt-file <path> --repo <url> --branch <b> --metadata <json>
omniroute cloud list --status <s> --limit <n>
omniroute cloud get <taskId> | cloud status <taskId>
omniroute cloud cancel <taskId> --yes
omniroute cloud approve <taskId>
omniroute cloud message <taskId> <message>
omniroute cloud sources <taskId>
omniroute cloud agents
```

### Mode 15 — Tunnels
*Credited to: `cli-tunnel`, plus `cli-serve` (curated).*

Expose a local OmniRoute instance over a public URL, then use that URL as `OMNIROUTE_BASE_URL` from remote machines.

```bash
omniroute tunnel list --json
omniroute tunnel create cloudflare     # free; requires `cloudflared`
omniroute tunnel create tailscale      # Tailscale funnel
omniroute tunnel create ngrok
omniroute tunnel status <type> --json
omniroute tunnel info <type> --json
omniroute tunnel logs <type> --tail <n>
omniroute tunnel rotate <type>         # --yes; get a fresh URL
omniroute tunnel stop <type>           # --yes
```

### Mode 16 — MCP server
*Credited to: `cli-mcp`. To *run* OmniRoute as an MCP server (stdio transport) use `omniroute --mcp` (Mode 01).*

```bash
omniroute mcp status --json
omniroute mcp restart
omniroute mcp tools
omniroute mcp list --scope <s>
omniroute mcp info <name>
omniroute mcp schema <name> --io <kind>
omniroute mcp scopes --tool <name>
omniroute mcp call <tool> [argsJson] --args <json> --args-file <path> --stream --scope <s>
omniroute mcp audit
omniroute mcp tail --follow --limit <n>
omniroute mcp stats --period <p>
```

### Mode 17 — Skills, plugins, memory
*Credited to: `cli-plugins-skills`. For installing skills from GitHub repos, use Mode 18 instead — the two are complementary, see [R5](#r5--two-skill-installation-mechanisms).*

**OmniRoute skill registry / marketplace:**

```bash
omniroute skills search [query] --category <c> --tag <t> --limit <n> --sort <s>
omniroute skills info <packageId>
omniroute skills install <packageId> --version <v> --enable --yes
omniroute skills install --from-file <path> | --from-url <url> --type <type> --enable
omniroute skills categories
omniroute skills featured
omniroute skills list --type <type> --enabled|--disabled
omniroute skills get <id>
omniroute skills enable <id> | skills disable <id> --yes
omniroute skills delete <id> --yes
omniroute skills execute <id> --input <json> --input-file <path> --timeout <ms>
omniroute skills executions --skill <id> --limit <n> --status <s>
omniroute marketplace
```

**Plugins:**

```bash
omniroute plugin list
omniroute plugin search [query]
omniroute plugin install <name> -y
omniroute plugin remove <name> -y
omniroute plugin info <name>
omniroute plugin update [name]
omniroute plugin scaffold <name>
```

**Persistent memory:**

```bash
omniroute memory search <query> --type <type> --limit <n> --token-budget <n>
omniroute memory add --content <text> | --file <path> --type <type> --metadata <json>
omniroute memory list --type <type> --limit <n>
omniroute memory get <id>
omniroute memory delete <id> --yes
omniroute memory clear --type <type> --older-than <duration> --yes
omniroute memory health
```

All `memory` subcommands accept `--api-key <key>`.

### Mode 18 — Discovering and installing skills from GitHub
*Credited to: `cli-skill-collector` (curated). This is an HTTP API workflow, not a CLI subcommand.*

OmniRoute must be running locally on port 20128. The `/api/skills/collect/*` and `/api/github-skills` endpoints require **management-scoped auth**: a dashboard session, the loopback CLI token, or an API key with the `manage` scope. Auth is only bypassed when the server has no login/API-key requirement configured at all.

**Step 1 — detect installed coding tools:**

```bash
curl -H "Authorization: Bearer $OMNIROUTE_API_KEY" http://localhost:20128/api/skills/collect/detect
```

Returns every CLI tool in OmniRoute's catalog (`claude`, `codex`, `cursor`, `copilot`, `opencode`, `cline`, `kilocode`, `hermes`, `hermes-agent`, `openclaw`, `droid`, `continue`, `qwen`, `windsurf`, `devin`, `antigravity`, …), whether each is installed and runnable, plus GitHub skills matched to the installed tools.

**Step 2 — triage by score:**

| Score   | Recommendation                                  |
| ------- | ----------------------------------------------- |
| 0.80+   | Excellent — well-maintained, high stars, active |
| 0.60+   | Good — relevant with decent quality             |
| 0.40+   | Fair — may need review                          |
| < 0.40  | Low quality — skip                              |

Browse manually:

```bash
curl -H "Authorization: Bearer $OMNIROUTE_API_KEY" \
  "http://localhost:20128/api/github-skills?minStars=3&maxResults=50"
```

**Step 3 — install.** The endpoint **plans** the installation path per target tool; the actual file sync (cloning from GitHub and copying `SKILL.md`) is done by you with `curl` + `cp`.

```bash
curl -X POST http://localhost:20128/api/skills/collect/install \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "repoName": "user/skill-codex-xxx",
    "targets": ["codex", "claude"],
    "description": "Agent skill for coding workflows"
  }'
```

Planned install paths: **claude** → `~/.claude/skills/{category}/`, **codex** → `~/.codex/skills/{category}/`, **opencode** → `~/.opencode/skills/{category}/`, **gemini** → `~/.gemini/skills/{category}/`, **hermes** (Windows) → `~/AppData/Local/hermes/skills/{category}/`.

**Step 4 — verify:**

```bash
ls -la ~/.claude/skills/imported-github/*/SKILL.md
ls -la ~/.codex/skills/imported-github/*/SKILL.md
```

The full detect→install loop is scripted in `scripts/skill-collector-quickstart.sh`.

### Mode 19 — REST API: per-tool settings and runtime
*Credited to: `omni-cli-tools`. Uses `curl` against `http://localhost:20128`, not a CLI subcommand.*

All requests require a valid Bearer token or session cookie. Obtain a token via `POST /api/auth/login`, or set `REQUIRE_API_KEY=false` for local development.

**Generic surfaces:**

```bash
GET  /api/cli-tools/backups                  # list CLI tool backups
POST /api/cli-tools/backups                  # create a CLI tool backup
GET  /api/cli-tools/runtime/{toolId}         # runtime status for a tool
GET  /api/cli-tools/guide-settings/{toolId}  # guide settings for a tool
```

**Per-CLI settings** — a uniform `GET` / `POST` (apply) / `DELETE` (reset) triple, with the body documented in the OpenAPI spec at `GET /api/openapi/spec` or `docs/openapi.yaml`:

| Tool       | Endpoint prefix                          | Notes                                             |
| ---------- | ---------------------------------------- | ------------------------------------------------- |
| Claude     | `/api/cli-tools/claude-settings`         |                                                   |
| Cline      | `/api/cli-tools/cline-settings`          |                                                   |
| Codex      | `/api/cli-tools/codex-settings`          | profiles: `/api/cli-tools/codex-profiles` (GET/POST/PUT/DELETE) |
| Droid      | `/api/cli-tools/droid-settings`          |                                                   |
| Kilo       | `/api/cli-tools/kilo-settings`           |                                                   |
| OpenClaw   | `/api/cli-tools/openclaw-settings`       |                                                   |
| Crush      | `/api/cli-tools/crush-settings`          | local-only; registers OmniRoute as an `openai-compat` provider |
| CodeWhale  | `/api/cli-tools/codewhale-settings`      | local-only; reads `~/.codewhale/config.toml` with `~/.deepseek/config.toml` legacy fallback |

**Antigravity MITM proxy** (local-only; `GET` / `POST` update / `DELETE` reset at `/api/cli-tools/antigravity-mitm`, plus alias configuration at `/api/cli-tools/antigravity-mitm/alias` via `GET` / `PUT`).

### Mode 20 — Pointing a coding CLI at OmniRoute
*Credited to: `config-codex-cli`, `cli-setup`, `omni-cli-tools`. See [R9](#r9---config-codex-cli-is-a-stub) — the member's own workflow body is missing.*

Three layers, in order of preference:

1. **Declarative config via the CLI** — `omniroute config set <tool> --model <model> --non-interactive --yes` (`config opencode` generates an OpenCode config; `config validate <tool>` checks the format without writing).
2. **REST API** — Mode 19 triples, e.g. `POST /api/cli-tools/crush-settings` registers OmniRoute as an `openai-compat` provider in Crush's config.
3. **Manual** — write the tool's own config file pointing its OpenAI-compatible base URL at `http://localhost:20128` and set the API key.

For OpenAI Codex CLI specifically this means writing `config.toml` plus named profiles and exporting the model/provider environment variables, then verifying with a minimal request. The member `config-codex-cli` advertises this as a 7-profile workflow but **does not enumerate the profiles or the steps** — treat that as unimplemented until you confirm the profile names from `GET /api/cli-tools/codex-profiles`.

---

## Conflict resolutions

Each resolution is a decision rule. Apply it when the two sources disagree.

### R1 — Duplicate command names with different flags
**Sources:** every generated member. `keys list`, `compression list`, `eval list`, `context-eng config|show|set`, `resilience show|set`, `sync list|create`, `skills list|install` each appear **twice** with different flag sets.

- **H1 (they are aliases):** the CLI accepts the union of flags on one command. *Rejected* — a command cannot simultaneously require `--token-budget` and `--aggressiveness` as `context-eng set` does.
- **H2 (version drift):** one set is from an older CLI release. *Rejected* — both forms are emitted by the same generator pass in the same file.
- **H3 (group-flattening artifact):** each block belongs to a nested group and the generator printed only the leaf name. *Supported* by the curated content: `cli-providers` writes `omniroute keys expiration list`, `keys policy show`, `keys policy set` — all group-prefixed.
- **H4 (two genuinely different commands sharing a name):** e.g. `skills install <packageId>` (registry) vs `skills install --from-file` (local file). *Partially supported.*

**Rule (confidence: medium):** the canonical form is the **group-prefixed path**. When a command name appears twice with different flags, the longer path owns the extra flags (`keys expiration list --days`, `compression rules list`, `eval suites list` vs `eval list`). When the two forms are genuinely different verbs on the same noun (registry vs local-file install), keep both. **When any flag is rejected at runtime, resolve it with `omniroute <group> --help`** — that is the only universally safe fallback, since this consolidation cannot test every flag against version 3.8.50.

### R2 — http vs https on localhost:20128
**Sources:** `omni-cli-tools` (all examples use `https://localhost:20128`) vs `cli-serve` (default `http://localhost:20128`, TLS only via `--tls-cert`/`--tls-key`) and `cli-skill-collector` (`http://localhost:20128`).

**Rule (confidence: medium-high):** use **`http://`** against a default local instance — the server listens in plain HTTP unless it was started with the TLS flags. Use `https://` only when you know TLS was enabled. The `https://localhost:20128` examples in `omni-cli-tools` will fail against a default install; substitute `http://`.

### R3 — `--json` vs `--output json`
**Sources:** generated members use `--json`; `cli-eval` (curated) and `cli-serve`'s global flag table use `--output json`.

**Rule (confidence: high):** both work — `--json` is the documented shorthand for `--output json`. Use `--json` for brevity; use `--output jsonl|csv` when you need line-delimited or tabular machine output (only `--output` supports those).

### R4 — Two compression configuration surfaces
**Sources:** `cli-compression` generated (`compression configure --engine … --caveman-aggressiveness … --rtk-budget … --language-pack …`, `compression set <name>`) vs `cli-providers` curated (`compression set --mode rtk|stacked|off`, `compression preview --mode … --text …`). `cli-contexts` adds a third, pipeline-level surface (`context-eng set --token-budget … --reserve-pct …` plus `--aggressiveness --max-shrink-pct --preserve-tags`).

**Rule (confidence: medium):** prefer the **curated `--mode` form** for mode switching and previews (it is human-authored and mode-specific), and treat `compression configure` as engine-level tuning. Split the two surfaces by layer:
- **Use `compression …` when** you are choosing or previewing a compression engine and its savings.
- **Use `context-eng …` when** you are setting the context pipeline's token budget / reserve / shrink limits and RTK filter set.
The bare `compression set <name>` positional form is treated as a generator rendering of `set --mode <name>`.

### R5 — Two skill installation mechanisms
**Sources:** `cli-plugins-skills` (`omniroute skills install <packageId>` / `--from-file` / `--from-url`, plus `plugin install`) vs `cli-skill-collector` (`POST /api/skills/collect/install` with `repoName` + `targets`, which only **plans** the path — you do the `git clone` + `cp` yourself).

**Rule (confidence: high — the two are complementary, not contradictory):** choose by source of the skill.
- **Use `omniroute skills install` when** the skill comes from OmniRoute's registry/marketplace or a local file/URL — the CLI performs the install.
- **Use the collector API when** the skill is an arbitrary GitHub repo and/or must land in specific coding CLIs (`codex`, `claude`, `hermes`, …) at known paths — the API plans, you sync the files.
- **Use `config set <tool>` / Mode 19 when** the CLI is already installed and you only need to point it at OmniRoute.

### R6 — Two OAuth command sets
**Sources:** `cli-keys` generated (`oauth providers`, `oauth start`, `oauth status --provider`, `oauth revoke --connection-id`) vs `cli-providers` curated (`oauth list`, `oauth login <provider>`, `oauth logout <provider>`, `oauth status <provider>`, `oauth refresh <provider>`). `cli-backup-sync` adds a third, unrelated `cloud auth`.

**Rule (confidence: low):** treat them as three distinct surfaces, not competing implementations: **provider OAuth** (log a provider like Gemini or Windsurf in — prefer the curated `oauth login <provider>` form), **OmniRoute-account OAuth** (`oauth start`, social/`--import-from-system`), and **cloud-agent auth** (`cloud auth --no-browser`). Because neither set could be verified against the binary, prefer `oauth login <provider>` for provider OAuth and fall back to `omniroute oauth --help`.

### R7 — Three meanings of "context"
**Sources:** `cli-contexts` contains three unrelated groups: `context-eng` (context engineering / RTK filters), `contexts` (named server+auth+scope profiles), `sessions` (conversation sessions).

**Rule (confidence: high):** never use the bare word. "Server contexts" = `omniroute contexts add|use|current|show|remove|rename|export|import` (`--api-key`/`--access-token`, `--api-key-stdin`/`--access-token-stdin` for non-argv secrets, `--scope`, `--description`, `--no-secrets` on export, `--merge` on import). "Context engineering" = Mode 13. "Sessions" = `sessions list --user --kind --active --limit`, `sessions show`, `sessions expire <id>`, `sessions expire-all`, `sessions current`.

### R8 — Setup flags vs environment variables for secrets
**Sources:** `cli-setup` (all provisioning via `setup --password … --api-key …`) vs `cli-serve` curated (the same flags **plus** the `OMNIROUTE_SETUP_PASSWORD` / `OMNIROUTE_PROVIDER` / `OMNIROUTE_API_KEY` / … env var set).

**Rule (confidence: high):** the two are equivalent in function. **Use environment variables in CI, Docker, and any shared or logged environment** — secrets passed as argv appear in the process table and in shell history. Use the flag form only for throwaway interactive runs. This also applies to `keys add <provider> [apiKey]` (prefer `--stdin`) and to `keys reveal <id>`, whose output is itself sensitive and should not be pasted into logs.

### R9 — `config-codex-cli` is a stub
**Sources:** `config-codex-cli` (frontmatter and Overview promise "detects OS and shell, writes config.toml and 7 named profiles, sets environment variables, and verifies the setup" but the body is `_No CLI subcommands mapped for this family yet._`).

**Rule (confidence: high — this is a gap, not a conflict):** the promised workflow is **not present**. Do not invent the seven profile names. Cover the intent with Mode 20 (layers 1–3) and, for Codex specifically, derive real profile names from `GET /api/cli-tools/codex-profiles`. The claim "7 named profiles" is marked unverified below.

### R10 — `backup` with and without flags
**Sources:** `cli-serve` curated (bare `omniroute backup` → snapshot to `~/.omniroute/backups/`; bare `omniroute restore` → interactive picker) vs `cli-backup-sync` (`backup create --name --cloud --encrypt --key-file --exclude --retention`; `backup status` documented with the same flag list).

**Rule (confidence: medium):** not a conflict. Bare `backup` is the one-shot default-path snapshot; `create` is the parameterised form. `backup status` accepting the same flags as `create` means they act as **filters** (scope the status query to a name/retention window), not as mutators — it does not write.

---

## Step-by-step procedure

A generic runbook that works for any task in this family.

1. **Confirm the tool exists and is the right version.** `omniroute --version`. If missing, `npm install -g omniroute` (Node `>=22.22.2 <23` or `>=24.0.0 <27`).
2. **Confirm the server is up and healthy.** `omniroute status` then `omniroute doctor --json`. If `Connection refused`, run `omniroute` or `omniroute serve`. Filter failures with `omniroute doctor --json | jq '.checks[] | select(.status=="fail")'`.
3. **Confirm connectivity and auth.** `export OMNIROUTE_BASE_URL` / `OMNIROUTE_API_KEY` (or pass `--base-url` / `--api-key`). `401 Unauthorized` means a wrong or missing key.
4. **Establish state before changing anything.** Run the relevant read command with `--json` first: `providers list --json`, `combo list --json`, `keys list --json`, `health --json`, `resilience status --json`. Pipe to `jq` — table output is for humans.
5. **Dry-run or preview where the command supports it.** `providers rotate --dry-run`, `sync push --dry-run`, `sync import --dry-run`, `update --dry-run`, `compression preview --mode … --text …`, `config validate <tool>`, `reset-encrypted-columns` (dry-run by default).
6. **Apply the change**, scoped as narrowly as possible (`--provider`, `--connection-id`, `--model`, `--id`), and use `--non-interactive` / `--yes` only in scripts.
7. **Verify.** Re-run the step-4 read command and diff. For provider changes, `providers test <id|name>`; for a batch, `batches wait <batchId>`; for an eval, poll `eval get <runId>` until `status` is `completed` before reading the scorecard.
8. **Escalate through the failure ladder** (below) before reaching for a restart.

### Failure ladder

| Symptom | First action | Then |
|---|---|---|
| `Connection refused` | `omniroute` / `omniroute serve` | check `--port` and that the port is free |
| `401 Unauthorized` | verify `OMNIROUTE_API_KEY` / `--api-key` | `keys list` to confirm the key is active and not expired |
| `command not found: omniroute` | check `npm root -g`; reinstall | confirm Node is in the supported range |
| `providers test <id>` → 401 | the stored provider key is wrong | `keys remove <provider>` then `keys add <provider> --stdin` |
| `doctor` → `STORAGE_ENCRYPTION_KEY missing` | set the key in `.env` | `reset-encrypted-columns --force` only if the key is truly lost |
| `doctor` → native binary fail | `npm rebuild better-sqlite3` in the app directory | — |
| `doctor` → SQLite incompatible | `npm rebuild better-sqlite3` | — |
| Provider stuck failing / never recovers | `resilience breakers`, `resilience cooldowns`, `resilience lockouts` | `resilience reset --connection-id <id> --yes` (or `--all-cooldowns`) |
| `suites create` → `invalid rubric` | use `exact-match`, `contains`, `llm-judge`, or `regex` | — |
| `suites run` → `model not found` | `omniroute models --search <name>` to get the exact id | — |
| `scorecard` returns empty | the run is still `running` | poll `eval get <runId>` until `completed` |
| `combo create` → `strategy unknown` | use a strategy from the list in Mode 05 | — |
| `tunnel create cloudflare` hangs | install `cloudflared` (e.g. `brew install cloudflare/cloudflare/cloudflared`) | try `tailscale` or `ngrok` |
| `oauth login` opens but never completes | the OAuth token endpoint may be firewalled | fall back to API-key auth |
| Any flag rejected at runtime | `omniroute <group> --help` | apply rule R1 |

### Secrets hygiene

- Prefer `--stdin` / env vars over argv for any key (`keys add --stdin`, `contexts add --api-key-stdin`, `OMNIROUTE_SETUP_PASSWORD`).
- `keys reveal <id>` prints full key values — redirect to a file or `jq` field, never to a shared log.
- `contexts export --no-secrets` when shipping a config bundle.
- Prefer `providers rotate --dry-run` and `sync import --dry-run` before anything destructive.

---

## Output format

When this skill drives a task, report results in this shape:

```text
STATUS: ok | degraded | failed
CHECKS: <what was verified, each with its evidence>
CHANGED: <idempotent list of what was modified>
NEXT:    <one recommended action, or "none">
```

For machine-readable handoff, request `--output json` and surface the fields that matter, e.g.:

```bash
omniroute providers test-all --json | jq '.[] | {id, ok, latencyMs, error}'
omniroute eval scorecard <runId> --output json | jq '{score, passed: [.results[] | select(.passed==true)] | length}'
```

Scorecard records have this shape (Mode 08): `{id, score, passed, input, output, expected}`.

---

## Bundled scripts

Copied into this skill so it is self-contained. All three are plain POSIX-ish shell and need `jq`.

| Script | Purpose | Source |
|---|---|---|
| `scripts/eval-ci-gate.sh` | Run an eval suite and fail CI if the score drops below a threshold. | `cli-eval` (curated, CI integration) |
| `scripts/model-compare.sh` | Run one suite across several models and print a model→score table. | `cli-eval` (curated, comparing models) |
| `scripts/skill-collector-quickstart.sh` | Detect installed coding CLIs and install the top-scored matched GitHub skill. | `cli-skill-collector` (curated, quick start) |

Run them with `OMNIROUTE_BASE_URL` and `OMNIROUTE_API_KEY` already exported.

---

## Confidence and unverified claims

**High confidence** (verified against the npm registry, or internally consistent across multiple independent members):

- The `omniroute` npm package exists; version 3.8.50; `engines.node = ">=22.22.2 <23 || >=24.0.0 <27"`. Verified directly from the registry.
- Default base URL and port, global flags, and `--output` formats (documented twice, consistently, in `cli-serve` and used by `cli-eval`).
- The three-way split of "context" (R7) — the three groups are clearly distinct commands with distinct flags.
- R5 (two skill-install mechanisms are complementary), R8 (env vars vs flags for secrets), R9 (`config-codex-cli` is a stub) — these are structural facts about the files, not claims about the world.

**Medium confidence** (internally coherent and consistent with the curated members, but not tested against the binary):

- R1's group-prefix rule — strongly supported by the curated `cli-providers` examples, but the generator's flattening means some command paths are inferred rather than observed.
- R2 (http by default) — supported by `cli-serve`'s explicit default and the absence of any default TLS configuration; contradicted by every example in `omni-cli-tools`.
- R4 (which compression surface owns which flags).
- R10 (`backup status` flags are filters).
- Provider catalog categories, the 14 routing strategies, the 4 eval rubrics, the collector score thresholds, the install paths per tool, the `doctor` check list, and the autostart behaviour per OS — all as documented by the project's own curated docs, not independently confirmed.

**Low confidence / unverified**:

- **The "7 named Codex profiles"** promised by `config-codex-cli`. The member's description asserts them but its body is empty; nothing else in the family enumerates them. Do not state them as fact.
- **The two OAuth command sets (R6).** Neither could be verified; prefer `oauth login <provider>` from the curated member and confirm with `--help`.
- **The `better-sqlite3` and `STORAGE_ENCRYPTION_KEY` recovery paths** are documented in `cli-serve` only, and depend on details of your install (app directory, `.env` location) that this family does not pin down.
- **Current versions of providers, models, and prices.** This is a command reference, not a catalog snapshot. Always re-query (`providers available`, `models --search`, `pricing sync`) rather than trusting any model id or price written here.
- **`omniroute`'s license, pricing, and hosted offering.** Not documented by any member; this skill covers only the self-hosted CLI.

---

## Dropped content, and why

These were removed as noise rather than merged:

- **Generator placeholder commands:** `PLUGIN_NAME`, `plugin plugin`, `combo combo`, `cloud cloud`, `skills skills`, `skills skillssh`, `provider-cmd provider [subcommand]`, `test-provider test` (as a group header), and the `task` group header in `cli-backup-sync`. These are template artifacts from `src/lib/agentSkills/generator.ts`, not working commands.
- **The duplicated install block** ("Quick install" / `npm install -g omniroute`) repeated in all 23 members — consolidated once into Prerequisites.
- **Verbatim duplicate flag tables** (`backup create` and `backup status` share an identical flag list; `context-eng config|show|set`, `resilience show|set`, `keys list`, `compression list`, `eval list`, `skills list|install` each appear twice). Consolidated to the canonical group-prefixed form per R1.
- **`config-codex-cli`'s empty subcommand section** (`_No CLI subcommands mapped for this family yet._`) — replaced by Mode 20 and the unverified-claims note R9.
- **External skill cross-links** (`https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/skills/omniroute-cli*/SKILL.md`) — the merged skill is self-contained by requirement; those URLs are also the same files this consolidation replaces.
- **The OpenAPI schema bodies** referenced by `omni-cli-tools` — the member itself defers to `GET /api/openapi/spec` / `docs/openapi.yaml`; duplicating them here would go stale.
