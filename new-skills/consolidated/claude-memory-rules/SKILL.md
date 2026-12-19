---
name: claude-memory-rules
version: 1.0.0
description: >-
  Graduate a proven pattern from Claude Code auto-memory (MEMORY.md) into an
  enforced project rule in CLAUDE.md or .claude/rules/. Use when: the user asks
  to promote / graduate / harden a learning into a rule; a pattern keeps
  recurring in memory and should become a permanent instruction; the user says
  "make Claude always do X" or "add a rule for X"; moving a convention out of
  notes into something enforced every session; cleaning up a memory entry that
  is really a policy. Also use to audit existing promoted rules for staleness,
  duplication, or contradiction.
metadata:
  family: claude-memory-rules
  domain: agents / claude-code
  source_skills:
    - promote
  sibling_boundaries:
    - memory-capture (remember) — writing facts INTO MEMORY.md. This skill only reads memory; it does not capture.
    - memory-curation (self-improving-agent) — deciding WHAT to promote (/si:review, candidate finding, /si:extract). This skill performs the promotion once a candidate is known.
    - memory-health-dashboard (status) — capacity/health reporting. This skill consumes that report; it does not replace it.
---

# claude-memory-rules — Graduate Learnings Into Enforced Rules

Auto-memory is **capture**. It records what Claude noticed, in a note format, and
only the first 200 lines load at startup. This skill is the **graduation** step:
it takes a pattern that has proven itself and rewrites it as a prescriptive rule
in the project's rule system, where it loads in full on every session and is
treated as an instruction rather than background context.

The distinction is the whole point:

| MEMORY.md (descriptive note) | CLAUDE.md (enforced instruction) |
|---|---|
| "The project uses pnpm workspaces. npm install failed. The lock file is pnpm-lock.yaml." | `- Package manager: pnpm (not npm). Use \`pnpm install\`.` |

## When to use

**Use when:**
- The user asks to promote, graduate, harden, or make-permanent a learning.
- A pattern has appeared 3+ times in auto-memory, or the user has corrected
  Claude about it more than once.
- The user phrases a want as policy: "always", "never", "from now on", "make it
  a rule", "add to CLAUDE.md".
- A project convention that any contributor should know, currently living only
  in notes.

**Do NOT use when:**
- It is a one-off debugging note or session-specific context. Leave it in
  auto-memory, or see the `memory-capture` family.
- The pattern is expected to change soon (mid-migration, experimental branch).
  Promoting it turns a temporary fact into a persistent, silent error.
- It is already covered by an existing rule — see Step 7 (coverage check).
- The user only wants to know what Claude has learned — that is the
  `memory-curation` family's review, not a promotion.

## Memory architecture (needed to pick a target)

| File | Who writes | Scope | Loaded |
|---|---|---|---|
| `./CLAUDE.md` | You (+ this skill) | Project rules | Full file, every session |
| `~/.claude/CLAUDE.md` | You | Global, all your projects | Full file, every session |
| `~/.claude/projects/<path>/memory/MEMORY.md` | Claude (auto) | Project learnings | **First 200 lines only** |
| `~/.claude/projects/<path>/memory/*.md` | Claude (overflow) | Topic notes | On demand |
| `.claude/rules/*.md` | You (+ this skill) | Scoped rules | When matching paths open — see Decision Rule D |

Promoted rules load in full and outrank background memory. That is the value.
The cost is that a wrong promotion corrupts every future session silently —
which is why Step 10 attaches a removal criterion to every rule it writes.

## Modes

### MODE: single (default)
Promote one named pattern. Invoked as a direct request (`/si:promote <pattern>`,
"promote the pnpm thing"). This is the source skill's original workflow and the
default path.

### MODE: batch
Act on a list of promotion candidates that a **prior review** already produced.
Reads the candidate list, then runs the single workflow per candidate, batching
the confirmation prompts. Boundary: finding and ranking candidates belongs to
the `memory-curation` family. This mode never invents its own candidates — it
only graduates a list handed to it.

### MODE: audit
Run the lifecycle backwards: examine rules that are *already promoted* in
`CLAUDE.md`, `~/.claude/CLAUDE.md`, and `.claude/rules/`, and flag:
- **Stale** — the rule describes a tool, path, or version that no longer exists.
  Verify with a disk check before flagging; a rule is stale only if its
  referenced artefact is verifiably gone.
- **Duplicate** — two rules enforcing the same behaviour in different sections.
- **Contradiction** — two rules that cannot both hold ("use npm" / "use pnpm").
- **Unowned** — a rule with no degradation signal (see Step 10), so nobody knows
  when it should be retired.

Report findings; do not delete rules without confirmation.

## Conflict resolutions — explicit decision rules

These resolve contradictions found inside the source skill, or between it and
its siblings. Apply them in order.

**Rule A — Resolve the memory directory with the script, never the inline formula.**
The source skill resolves memory with
`$HOME/.claude/projects/$(pwd | sed 's|/|%2F|g; s|%2F|/|; s|^/||')/memory`.
That formula is self-defeating (it URL-encodes slashes, then un-encodes the
first one) and resolves to a directory that does not exist. Real installs
encode `/root/r` as `-root-r`. Consequence of getting this wrong: every grep
silently returns nothing, and the skill concludes there is nothing to promote.
**Always** use `scripts/memory_dir.sh`.

**Rule B — When candidate memory dirs diverge, confirm before editing.**
Multiple `~/.claude/projects/*/memory` directories can coexist with *different*
contents (verified on this machine: a 14-line file and a 9-line file), and
Claude Code may load a different one than the resolver picks. `memory_dir.sh`
warns on stderr when this happens and `--all` lists candidates. **Promotion is a
write, and Step 9 is a delete**: never act on a divergent pair without stating
which MEMORY.md the session actually loaded.

**Rule C — Mark the source entry; delete only on explicit confirmation.**
The source skill says to *remove* the promoted entry, and also says to *ask for
confirmation* — it leaves the ordering ambiguous, and removal is irreversible.
Auto-memory is managed by Claude Code, so hand-deletion risks desync and
re-capture of the same pattern. Default to **marking**:
`- ~~old entry~~ → promoted to CLAUDE.md#Build on 2026-09-20`. Delete only when
the user explicitly says so, or when the entry duplicates an existing rule.
Marking preserves the audit trail and still frees visual space.

**Rule D — Probe before writing `paths`-frontmatter rules.**
The source skill's primary output template is a `.claude/rules/<topic>.md` file
with a `paths` YAML block. This could not be verified against the running
install (see Confidence). So: **probe first** — write the rule file, then confirm
the install actually surfaces it on matching paths (Step 9.1). If it does not,
fall back to a section in `CLAUDE.md` whose bullets name the paths explicitly.
Scoped `paths` files when supported; plain CLAUDE.md sections always work.

**Rule E — Threshold: review flags at 2+, promote requires 3+ or an explicit ask.**
The `memory-curation` sibling says a pattern recurring "2-3x" is a promotion
candidate; the source skill says "3+ times". These conflict. Resolution: the
*review* pass flags at 2+ occurrences; the *promotion* itself fires at 3+ —
unless the user explicitly requests it, in which case the request IS the
approval and the count is bypassed. A user invoking promotion has already
decided.

**Rule F — Report capacity as used, with the five-band ladder.**
The source skill's confirmation reads "n/200 lines remaining", which is
backwards (200 is the cap, not the budget). Use this ladder, shared with the
status script, and always say "used":

| Lines | Band | Action |
|---|---|---|
| < 120 | HEALTHY | none |
| 120–149 | WATCH | promote at the next natural break |
| 150–179 | YELLOW | promote proven patterns, drop stale entries |
| 180–199 | RED | promote now — past line 200 nothing loads |
| >= 200 | CRITICAL | entries past 200 are silently dropped at startup |

CLAUDE.md uses a simpler ladder: healthy < 150, watch 150–199, critical >= 200.
At critical, move scoped patterns into `.claude/rules/`.

**Rule G — Promotion escalates blast radius, so it escalates the secret check.**
The source skill's "do not store secrets" guidance applies to *capture*. It is
strictly more urgent here: CLAUDE.md is committed to git, so a promoted secret
is a committed secret. Step 6 blocks on this before any write.

## Procedure

### Step 1 — Resolve and verify the memory directory
```bash
# Warnings and the candidate list go to the terminal, not the variable:
bash scripts/memory_dir.sh --all
# Only the path is captured (warnings stay on stderr):
MEMORY_DIR=$(bash scripts/memory_dir.sh)
```
Read the warnings. If candidates diverge (Rule B), state which MEMORY.md the
session loaded and get confirmation before proceeding.

### Step 2 — Parse the request
Extract **what** (the concrete behaviour), **why** (context, if given), and
**scope** (project / file-type / global). If vague, ask exactly one clarifying
question — "What specific behaviour should Claude follow?" or "All files, or
specific paths?" — not both.

### Step 3 — Find the pattern in memory
```bash
grep -ni "<keywords>" "$MEMORY_DIR/MEMORY.md"
```
Show the matches and confirm they are what the user means. If nothing matches,
say so and ask whether to promote from the conversation directly instead of
from memory.

### Step 4 — Decide whether to promote
Promote when: appeared 3+ times, or user corrected Claude more than once, or it
is a convention any contributor should know, or it prevents a recurring mistake,
or the user explicitly asked (Rule E).
Decline when: one-off debugging note, session-specific context, likely to change
soon, or already covered. Declining is a real outcome — say so plainly rather
than promoting anyway.

### Step 5 — Choose the target

| Pattern scope | Target | Example |
|---|---|---|
| Whole project | `./CLAUDE.md` | "Use pnpm, not npm" |
| Specific file types | `.claude/rules/<topic>.md` (Rule D) | "API handlers need validation" |
| All your projects | `~/.claude/CLAUDE.md` | "Prefer explicit error handling" |

If the user did not specify, recommend one from scope and say why.

### Step 6 — Security gate (before any write)
Scan the candidate rule for secrets and machine-specific values. Two patterns
run together: credential *shapes* (fire anywhere they appear) and credential
*assignments* (fire only when a key word is followed by a value):
```bash
printf '%s\n' "$RULE_TEXT" | grep -inE \
  '(sk[-_][A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|'\
'gho_[A-Za-z0-9]{36}|xox[baprs]-[A-Za-z0-9-]{10,}|'\
'-----BEGIN [A-Z ]*PRIVATE KEY-----|'\
'(password|passwd|secret|token|api[_-]?key)[[:space:]]*[:=][[:space:]]*[^[:space:]])' \
  || true
```
If it matches: **stop**. Report the hit, strip or genericise the value
(`$API_KEY`, `$HOME/...`), and ask before retrying. Never promote a literal
credential, and never promote an absolute home path (`/Users/you/...`,
`/home/you/...`) — it breaks for every other contributor. Fail closed: when in
doubt about a hit, ask rather than promote.

### Step 7 — Coverage check
Grep the chosen target (and sibling rule files) for the concept before writing:
```bash
grep -niE "<core verb|tool name>" ./CLAUDE.md ./.claude/rules/*.md 2>/dev/null
```
If existing text already covers it, **extend or sharpen** that text instead of
adding a new rule. A second statement of the same rule is how contradictions
start.

### Step 8 — Distil into a rule
Transform the note into an instruction. Validated distillation rules, kept from
the source skill:
- One line per rule where possible.
- Imperative voice — "Use X", "Always Y", "Never Z".
- Include the command or the example, not just the concept.
- No backstory — just the instruction.

Before → after, for the pnpm example, is shown in the table at the top of this
file.

### Step 9 — Write, then verify
For `CLAUDE.md`: read it, find or create the right section, append the rule
under it. If the file would pass 200 lines, propose `.claude/rules/` instead
(Rule F).

For `.claude/rules/`: create the file if needed, add the `paths` frontmatter
when scoped, then the rule bullets. Use `templates/rules-file.md`.

**9.1 — Verify it loaded.** State, in the confirmation, exactly how the rule
will be observed: which file it is in, which section, and (for scoped rules)
which paths trigger it. If scoped rules are not supported by this install (Rule
D), move the content into a CLAUDE.md section and say you did.

### Step 10 — Attach a degradation signal
Every promoted rule gets a review date and a falsification criterion — one line
that says what observation would prove it wrong:
```markdown
<!-- review: 2026-12-20 · retire if the repo no longer contains pnpm-lock.yaml -->
```
This is the inversion guard: promotion calcifies a belief into silent
enforcement, so write down how to detect that the belief has gone stale.

### Step 11 — Mark or remove the source entry
Apply Rule C. Mark by default:
```markdown
- ~~Original note text~~ → promoted to CLAUDE.md#Build on 2026-09-20
```
Delete only on explicit confirmation, and only after verifying the rule is
written and correct.

### Step 12 — Confirm
Use the output format below.

## Output format

```
Promoted to {{target}}
  Rule: "{{distilled rule}}"
  Source: MEMORY.md line {{n}} ({{marked | removed}})
  Loaded: {{how and when Claude will see this rule}}
  Memory: {{n}}/200 lines used [{{BAND}}]
  Review: {{date}} — {{falsification criterion}}
```
If you declined, or the write was blocked by the security gate, say that in the
same shape with a reason and no fake success line.

## Files in this skill

| Path | Purpose |
|---|---|
| `scripts/memory_dir.sh` | Resolve the auto-memory dir; `--all` lists candidates and detects divergence (Rule A, B) |
| `scripts/memory_status.sh` | Capacity dashboard implementing the five-band ladder (Rule F) |
| `templates/rules-file.md` | Scoped `.claude/rules/` file template (Rule D) |

## Confidence & unverified claims

- **Low — `.claude/rules/*.md` with `paths` frontmatter.** This is the source
  skill's primary output artefact and could not be verified against the running
  install; no such directory exists on this machine and the supporting web
  lookup returned no results. Handled by Rule D (probe, then fall back to a
  CLAUDE.md section). Treat any rule written this way as unconfirmed until it is
  observed loading.
- **Low — `~/.claude/CLAUDE.md` as a global file.** No such file exists on this
  machine. Listed as a target because the source skill and its sibling both
  name it, but the global target is unverified here; prefer project-local
  targets.
- **High — the memory-dir formula in the source skill is broken.** Verified by
  evaluation: it yields `/root/.claude/projects/root%2Fr/memory`, which does not
  exist. The real encoding is `-root-r`, also verified on disk.
- **High — candidate memory dirs can diverge.** Verified on this machine
  (`-/memory` 14 lines vs `-root-r/memory` 9 lines, different content), which is
  why Rule B and the divergence warning exist.
- **Medium — the capacity ladder thresholds.** The 200-line MEMORY.md cap and
  the five bands come from the source skill set and the pre-existing status
  script in this directory; the 200 cap is consistent with the load behaviour
  the siblings describe, but the intermediate band boundaries are conventions,
  not documented hard limits.
- **Medium — "promoted rules outrank auto-memory".** Consistent across all
  source skills and is the stated rationale for promoting at all; not
  independently verified against Claude Code's precedence implementation.
- **Unverified — platform adaptations** (OpenClaw `workspace/MEMORY.md`, Codex
  `AGENTS.md`, Copilot `copilot-instructions.md`) appear in the sibling skill.
  Not tested here; do not rely on them.
