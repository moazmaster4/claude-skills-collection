---
name: google-workspace-cli
description: >-
  Google Workspace administration and automation via the open-source gws CLI. Use
  when: setting up or troubleshooting the gws CLI, automating Gmail (send, search,
  label, filter), managing Drive files and sharing, reading or writing Sheets,
  scheduling Calendar events and finding meeting times, creating Docs, posting to
  Chat, managing Tasks, administering users and groups, running a Workspace security
  audit, or browsing the recipe catalog and persona bundles. Covers installation,
  OAuth and service-account auth, service commands, and five bundled Python helper
  tools.
version: 1.2.0
metadata:
  source: google-workspace-cli
  domain: devtools
  updated: 2026-09-17
---

# Google Workspace CLI (`gws`)

Expert guidance and automation for Google Workspace administration using the
open-source `gws` CLI — "One CLI for all of Google Workspace, built for humans and
AI agents."

> **Important provenance note.** The `gws` CLI is a real project
> (`github.com/googleworkspace/cli`), written in Rust, with commands generated
> dynamically at runtime from Google's Discovery Service. It lives under the
> `googleworkspace` GitHub org but carries the disclaimer **"This is not an
> officially supported Google product."** Two things follow, and both matter:
>
> 1. **The npm package name in the original skill was wrong.** It said
>    `npm install -g @anthropic/gws`. There is no `@anthropic/gws` package. The
>    correct npm package is **`@googleworkspace/cli`**. This skill and its
>    troubleshooting reference have been corrected; see "Corrections applied" below.
> 2. **Exact command syntax, recipe count, and persona count cannot be trusted as
>    written.** Because commands are generated dynamically from the Discovery
>    Service, the surface changes as Google's APIs change. Validate any command with
>    `gws schema <method>` or `--help` before running it.

## When to Use

- Installing, authenticating, or troubleshooting the `gws` CLI.
- Gmail automation: send, reply, forward, search, label, filter, bulk archive.
- Drive management: list, upload, export, share, find large files, empty trash.
- Sheets: create spreadsheets, read/write/append ranges.
- Calendar: create events, list events, find available times, quick natural-language
  events, meeting prep.
- Docs, Chat, and Tasks automation.
- Admin: list users and groups, audit logins.
- Running a Workspace security/configuration audit with remediation output.

## Installation

**npm (recommended):**

```bash
npm install -g @googleworkspace/cli
gws --version
```

**Pre-built binaries:** download from
[github.com/googleworkspace/cli/releases](https://github.com/googleworkspace/cli/releases)
for macOS, Linux, or Windows. Also distributed via Homebrew and Nix.

**From source (Rust):**

```bash
cargo install gws-cli
```

**Verify installation:**

```bash
python3 scripts/gws_doctor.py
# Checks: PATH, version, auth status, service connectivity
```

The doctor runs in demo mode with embedded sample data when `gws` is not
installed, so it is safe to run for a dry pre-flight.

## Authentication

### OAuth (interactive)

```bash
# Step 1: create a Google Cloud project and OAuth credentials
python3 scripts/auth_setup_guide.py --guide oauth
# Step 2: run auth setup
gws auth setup
# Step 3: validate
gws auth status --json
```

### Service account (headless / CI)

```bash
python3 scripts/auth_setup_guide.py --guide service-account

export GWS_SERVICE_ACCOUNT_KEY=/path/to/key.json
export GWS_DELEGATED_USER=admin@company.com
gws auth status
```

### Environment variables

```bash
python3 scripts/auth_setup_guide.py --generate-env   # .env template
```

| Variable | Purpose |
|----------|---------|
| `GWS_CLIENT_ID` | OAuth client ID |
| `GWS_CLIENT_SECRET` | OAuth client secret |
| `GWS_TOKEN_PATH` | Custom token storage path |
| `GWS_SERVICE_ACCOUNT_KEY` | Service account JSON key path |
| `GWS_DELEGATED_USER` | User to impersonate (service accounts) |
| `GWS_DEFAULT_FORMAT` | Default output format (json/ndjson/table) |

Validate authentication end to end (tests each service endpoint):

```bash
python3 scripts/auth_setup_guide.py --validate --json
```

## Modes / Frameworks

| Mode | How it works | Use when |
|------|--------------|----------|
| **Direct CLI mode** | Run `gws` service commands directly; pipe `--json` through `output_analyzer.py` | You know the exact command, or you validate it first with `gws schema <method>` / `--help` |
| **Recipe mode** | Run a named multi-step recipe from the bundled catalog | A common workflow (send-email, standup-report, inbox-zero, meeting-prep, …) already encapsulates the steps |
| **Persona mode** | Select a role bundle (Executive Assistant, Project Manager, HR, Sales, IT Admin, Developer, Marketing, Finance, Legal, Customer Support) to scope recipes to the role's daily workflow | The user wants a repeatable daily pattern rather than one-off commands |
| **Audit mode** | Run `workspace_audit.py` to check configuration and emit remediation commands | Security review, onboarding hygiene, or periodic compliance checks |

Decision rule: **recipe before raw commands** (recipes encapsulate ordering and
error handling); **persona before recipe-list** when the work is a recurring daily
cadence; **direct CLI only when no recipe covers it**.

## Procedure by Workflow

### Workflow 1 — Gmail automation

```bash
# Send
gws gmail users.messages send me --to "client@example.com" \
  --subject "Proposal" --body "Please find attached..." --attachment proposal.pdf

# Reply / forward
gws gmail users.messages reply me --thread-id <THREAD_ID> --body "Thanks..."
gws gmail users.messages forward me --message-id <MSG_ID> --to "manager@company.com"

# Search
gws gmail users.messages list me --query "from:client@example.com after:2025/01/01" --json \
  | python3 scripts/output_analyzer.py --count

# Labels and filters
gws gmail users.labels list me --json
gws gmail users.settings.filters create me \
  --criteria '{"from":"notifications@service.com"}' \
  --action '{"addLabelIds":["Label_123"],"removeLabelIds":["INBOX"]}'

# Bulk: archive all read email older than 30 days
gws gmail users.messages list me --query "is:read older_than:30d" --json \
  | python3 scripts/output_analyzer.py --select "id" --format json \
  | xargs -I {} gws gmail users.messages modify me {} --removeLabelIds INBOX
```

> **Ethical/operational guardrail:** bulk mailbox mutations are destructive at
> scale. Run with `--dry-run` first and confirm the scope before removing labels or
> archiving. Acting on behalf of a user (`me` is the authenticated account) should
> stay within tasks the user explicitly requested.

### Workflow 2 — Drive & Sheets

```bash
# List files
gws drive files list --json --limit 50 \
  | python3 scripts/output_analyzer.py --select "name,mimeType,size" --format table

# Upload, create a sheet, export
gws drive files create --name "Q1 Report" --upload report.pdf --parents <FOLDER_ID>
gws sheets spreadsheets create --title "Budget 2026" --json
gws drive files export <FILE_ID> --mime "application/pdf" --output report.pdf

# Sharing
gws drive permissions create <FILE_ID> --type user --role writer --emailAddress "colleague@company.com"
gws drive permissions create <FILE_ID> --type domain --role reader --domain "company.com"
gws drive permissions list <FILE_ID> --json

# Sheets data
gws sheets spreadsheets.values get <SHEET_ID> --range "Sheet1!A1:D10" --json
gws sheets spreadsheets.values update <SHEET_ID> --range "Sheet1!A1" \
  --values '[["Name","Score"],["Alice",95],["Bob",87]]'
gws sheets spreadsheets.values append <SHEET_ID> --range "Sheet1!A1" --values '[["Charlie",92]]'
```

### Workflow 3 — Calendar & meetings

```bash
# Create an event
gws calendar events insert primary \
  --summary "Sprint Planning" \
  --start "2026-03-15T10:00:00" --end "2026-03-15T11:00:00" \
  --attendees "team@company.com" --location "Conference Room A"

# List upcoming
gws calendar events list primary --timeMin "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --maxResults 10 --json

# Natural-language event
gws helpers quick-event "Lunch with Sarah tomorrow at noon"

# Free/busy across attendees
gws helpers find-time --attendees "alice@co.com,bob@co.com" \
  --duration 60 --within "2026-03-15,2026-03-19" --json

# Reports
gws recipes standup-report --json | python3 scripts/output_analyzer.py --format table
gws recipes meeting-prep --event-id <EVENT_ID>
```

### Workflow 4 — Security audit

```bash
# Full audit
python3 scripts/workspace_audit.py --json

# Specific services
python3 scripts/workspace_audit.py --services gmail,drive,calendar

# Demo mode (no gws required)
python3 scripts/workspace_audit.py --demo
```

Audit checks and risks:

| Area | Check | Risk |
|------|-------|------|
| Drive | External sharing enabled | Data exfiltration |
| Gmail | Auto-forwarding rules | Data exfiltration |
| Gmail | DMARC/SPF/DKIM records | Email spoofing |
| Calendar | Default sharing visibility | Information leak |
| OAuth | Third-party app grants | Unauthorized access |
| Admin | Super admin count | Privilege escalation |
| Admin | 2-Step verification enforcement | Account takeover |

Review and remediate:

```bash
python3 scripts/workspace_audit.py --json | python3 scripts/output_analyzer.py \
  --filter "status=FAIL" --select "area,check,remediation"
```

Some audit checks require the Workspace Admin role and the Admin SDK API; the audit
tool documents per-check prerequisites.

## Python Tools

| Script | Purpose | Usage |
|--------|---------|-------|
| `gws_doctor.py` | Pre-flight diagnostics | `python3 scripts/gws_doctor.py [--json] [--services gmail,drive]` |
| `auth_setup_guide.py` | Guided auth setup | `python3 scripts/auth_setup_guide.py --guide oauth` |
| `gws_recipe_runner.py` | Recipe catalog & runner | `python3 scripts/gws_recipe_runner.py --list [--persona pm]` |
| `workspace_audit.py` | Security/config audit | `python3 scripts/workspace_audit.py [--json] [--demo]` |
| `output_analyzer.py` | JSON/NDJSON analysis | `gws ... --json \| python3 scripts/output_analyzer.py --count` |

All five are stdlib-only, support `--json` output, and include a demo mode with
embedded sample data — so the catalog, audit, and analysis tooling works even before
`gws` is installed.

## References

- [references/gws-command-reference.md](references/gws-command-reference.md) —
  global flags, environment variables, per-service command lists, helper commands,
  schema introspection, auth/recipe/persona commands.
- [references/recipes-cookbook.md](references/recipes-cookbook.md) — the recipe
  catalog by category, with command sequences and persona mapping.
- [references/troubleshooting.md](references/troubleshooting.md) — installation,
  auth, API (429/403/404), output parsing, and platform-specific issues.
- [assets/persona-profiles.md](assets/persona-profiles.md) — the ten persona
  bundles with top commands and daily workflows.

## Best Practices

**Security:** use OAuth with minimal scopes (request only what each workflow needs);
store tokens in the system keyring, never in plain text; rotate service account
keys every 90 days; audit third-party OAuth grants quarterly; use `--dry-run` before
bulk destructive operations.

**Automation:** pipe `--json` through `output_analyzer.py` for filtering and
aggregation; use recipes for multi-step operations rather than chaining raw
commands; select a persona bundle to scope recipes to your role; use NDJSON
(`--format ndjson`) for streaming large result sets; set `GWS_DEFAULT_FORMAT=json`
in your shell profile for scripting.

**Performance:** use `--fields` to request only needed fields; use `--limit` when
browsing; use `--page-all` only when you need complete datasets; batch with recipes
rather than individual API calls; cache frequently accessed IDs (labels, folders) in
variables.

## Limitations

| Constraint | Impact |
|------------|--------|
| OAuth tokens expire after 1 hour | Re-auth needed for long-running scripts |
| API rate limits (per-user, per-service) | Bulk operations may hit 429 errors |
| Scope requirements vary by service | Must request correct scopes during auth |
| Pre-v1.0 CLI status | Breaking changes possible between releases |
| Google Cloud project required | Free, but requires Cloud Console setup |
| Admin API needs admin privileges | Some audit checks require the Workspace Admin role |
| Commands generated from Discovery Service | Command surface drifts as Google APIs change |

Required scopes by service — generate the exact list with:

```bash
python3 scripts/auth_setup_guide.py --scopes gmail,drive,calendar,sheets
```

| Service | Key scopes |
|---------|-----------|
| Gmail | `gmail.modify`, `gmail.send`, `gmail.labels` |
| Drive | `drive.file`, `drive.metadata.readonly` |
| Sheets | `spreadsheets` |
| Calendar | `calendar`, `calendar.events` |
| Admin | `admin.directory.user.readonly`, `admin.directory.group` |
| Tasks | `tasks` |

## Output Format

```text
Task: <what the user asked for>
gws command(s): <the commands run, or the recipe used>
Result: <outcome, or table/count summary>
Auth: <oauth | service-account> — scopes verified? yes/no
Verification: <how you confirmed it worked — command exit status, expected field present, doctor/audit re-run>
```

For destructive or bulk operations, always report the `--dry-run` result before the
real run.

## Corrections applied to the source skill

| Error in source | Correction | Confidence |
|-----------------|------------|------------|
| `npm install -g @anthropic/gws` (SKILL.md and troubleshooting reference) | **`npm install -g @googleworkspace/cli`** — verified against the project's own repository, which lists npm `@googleworkspace/cli` alongside GitHub Releases, Homebrew, and Nix. There is no `@anthropic/gws` package. | High |
| "43 built-in recipes" and "10 persona bundles" presented as CLI facts | Presented as **this skill's bundled catalog** (in `gws_recipe_runner.py` and `assets/persona-profiles.md`) rather than as a property of the CLI. The CLI's own recipe/skill surface is larger and version-dependent. | High |
| Installation implies an officially supported tool | Now carries the project's own disclaimer: **"This is not an officially supported Google product."** | High |
| Command syntax implied to be stable | Now flagged as **generated dynamically from Google's Discovery Service**, so commands drift; validate with `gws schema <method>` or `--help`. | High |

## Conflict Resolutions & Decision Rules

| Question | Decision rule |
|----------|---------------|
| OAuth or service account? | **OAuth for interactive/personal use; service account with domain-wide delegation for CI/headless and org-wide automation.** Service account requires `GWS_DELEGATED_USER` to be a valid admin and the client ID authorized in Admin Console > Security > API Controls. |
| Recipe or raw command chain? | **Recipe.** Recipes encapsulate multi-step operations atomically; ad-hoc chains re-implement error handling and ordering every time. Drop to raw commands only when no recipe covers the need. |
| JSON or NDJSON output? | **NDJSON for streaming large result sets** (`--format ndjson`); **JSON for small ones**. `output_analyzer.py` auto-detects both. |
| Hit a 429? | **Back off and narrow scope:** add a delay between bulk calls, reduce `--limit`, and page rather than `--page-all` everything. Bulk operations should not hammer a per-user/per-service quota. |
| Token expired mid-run? | `gws auth refresh`; if that fails, `gws auth setup`. Design long-running scripts to re-auth rather than assume a live token. |
| `gws` not installed but the user needs to see output? | Run the bundled tools in **demo mode** (`--demo`, or `gws_doctor.py` plain) — they emit representative sample output with no CLI and no credentials. |

## Confidence & Unverified Claims

- **Verified (high confidence):** the `gws` project exists at
  `github.com/googleworkspace/cli`; it is a Rust CLI for Google Workspace, installed
  via npm `@googleworkspace/cli`, GitHub Releases, Homebrew, and Nix; commands are
  generated dynamically from Google's Discovery Service; it is **not** an officially
  supported Google product.
- **High confidence:** the workflow shape (auth setup → service commands →
  `--json` piped through `output_analyzer.py`) and the five bundled Python tools are
  coherent and executable; the tools are stdlib-only with demo modes, so they can be
  exercised even without `gws` installed.
- **Unverified — exact command syntax and parameter names.** Because the command
  surface is generated from the Discovery Service, the specific invocations above
  (e.g. `gws gmail users.messages send me --to ...`, `gws helpers find-time
  --within`, `gws recipes meeting-prep --event-id`) are reproduced from the source
  skill and were not executed here. **Confirm with `gws schema <method>` or
  `gws <service> --help` before running anything you have not run before.**
- **Unverified — recipe and persona counts.** "43 recipes", "10 personas", "18
  services", and "22 helper commands" are the bundled catalog's figures, not a
  contract from the CLI. Expect drift.
- **Unverified — rate-limit figures.** The per-service quota numbers in the
  troubleshooting reference (Gmail 250 quota units/sec/user, Sheets 60 reads/min,
  etc.) are reproduced from the source and not confirmed against current Google
  documentation. Use them as a reason to back off, not as precise thresholds.
- **Unverified — scope lists.** The "required scopes by service" table is the
  bundled `auth_setup_guide.py`'s mapping; Google's actual scope names and minimum
  requirements per method can change. Regenerate with `auth_setup_guide.py --scopes`.
- **Security note:** this skill can read mail, exfiltrate Drive data, and modify
  sharing settings. Prefer `read`/`readonly` scopes until write scopes are needed,
> use `--dry-run` before bulk destructive operations, and never broaden scopes "just
in case" — the audit workflow itself flags third-party app grants as a risk vector,
which applies to this tooling too.
