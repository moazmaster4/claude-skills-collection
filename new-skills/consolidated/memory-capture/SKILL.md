---
name: memory-capture
version: 1.0.0
description: >-
  Deliberately save a fact, decision, gotcha or preference into Claude Code
  auto-memory (MEMORY.md) so it loads at the start of every session in this
  project. Use when the user says "remember this", "remember that", "save this
  to memory", "note this for later", "don't forget that", "add this to your
  memory", "write that down", or when a discovery is too important to leave to
  auto-capture — a hard-won debugging insight, a project convention not written
  in CLAUDE.md, a tool-specific gotcha, an architecture decision, a rejected
  alternative, or a user preference. Also use when the user explicitly asks to
  remember something and it is a note (true but not yet enforced) rather than a
  rule.
metadata:
  family: memory-capture
  domain: personal / agents / claude-code
  source_members:
    - remember
  consolidated_from: 1 member
  invocation_aliases:
    - /si:remember
  sibling_boundaries:
    - claude-memory-rules — owns PROMOTION (note -> enforced rule in CLAUDE.md / .claude/rules/), the canonical memory_dir.sh resolver and the capacity ladder. This skill only WRITES notes; it never edits rule files.
    - memory-curation — owns the JUDGMENT layer: reviewing MEMORY.md, ranking promotion candidates, extracting recurring solutions into skills. This skill performs no review or ranking; it is the write path those modes feed from.
    - memory-health-dashboard — owns the session/agent status board, which is unrelated to auto-memory despite the name. Capacity of MEMORY.md is reported here and by claude-memory-rules/memory_status.sh.
    - personal-knowledge-base / llm-wiki — own a curated, interlinked Obsidian-style vault for sources that compound over time (papers, books, research). Auto-memory is a project-scoped scratchpad; the vault is a knowledge base. Ingest a source there, do not file it as a memory line.
  updated: 2026-09-21
---

# memory-capture — Save Knowledge Deliberately

Auto-capture records what Claude happens to notice. It is good at observations
("this project uses pnpm") and poor at the parts that matter most: decisions,
rejections, constraints, and the one-line gotcha that cost an hour to find. This
skill is the deliberate, user-invoked write into auto-memory for exactly those.

The distinction from every sibling is the verb:

| Skill | Verb | Artefact |
|---|---|---|
| **memory-capture** (this) | **write a note** | `MEMORY.md` bullet |
| claude-memory-rules | promote a rule | `CLAUDE.md` / `.claude/rules/` |
| memory-curation | judge what to keep, promote or extract | review report |
| personal-knowledge-base | ingest a source | vault pages + index |

## When to use

| Situation | Example |
|---|---|
| Hard-won debugging insight | "CORS errors on /api/upload come from the CDN, not the backend" |
| Project convention not in CLAUDE.md | "We use barrel exports in src/components/" |
| Tool-specific gotcha | "Jest needs `--forceExit` or it hangs on DB tests" |
| Architecture decision | "We chose Drizzle over Prisma for type-safe SQL" |
| A rejected alternative | "Evaluated yarn and rejected it — lockfile split" |
| A user preference | "Reza prefers explicit error handling over try-catch-all" |
| A constraint with a consequence | "Node 20 LTS only — v22 breaks the build" |

Natural-language triggers: "remember this/that", "save this to memory", "note
this for later", "don't forget", "write that down", "add this to your memory".
Legacy command form `/si:remember <text>` still works as an alias.

## When NOT to use

- **Enforced rules.** If the user wants Claude *made* to do something —
  "always", "never", "from now on", "make it a rule" — that is promotion, not
  capture. Use `claude-memory-rules`. A note is background context; a rule is an
  instruction. Rule G of that skill also blocks secrets harder, because
  `CLAUDE.md` is committed.
- **Cross-project rules.** Wanting it to hold in every project is a *global*
  promotion (`claude-memory-rules`, target `~/.claude/CLAUDE.md` — verify that
  file exists first, it is unverified on this machine). Capture here can only
  flag an entry `#global`; it cannot move it.
- **Temporary / session context.** "We are currently debugging the login bug"
  dies with the session. Say it in conversation.
- **A source worth compounding over time** — a paper, book, article, or research
  thread. That is `personal-knowledge-base` / `llm-wiki`, which maintain an
  interlinked vault, cross-references and an index. Filing it as one memory line
  throws away the structure that makes it useful.
- **Secrets.** Never. The script blocks credential shapes before writing; see
  Rule E.
- **Judging what memory is worth keeping.** That is `memory-curation`. This
  skill writes; it does not review, rank, prune or archive.

## The memory stack (enough to pick a target)

| File | Who writes | Scope | Loaded |
|---|---|---|---|
| `~/.claude/projects/<encoded>/memory/MEMORY.md` | Claude (auto) **+ this skill** | Project learnings | First ~200 lines only |
| `~/.claude/projects/<encoded>/memory/*.md` | Claude (overflow) | Topic notes | On demand |
| `./CLAUDE.md` | claude-memory-rules | Project rules | Full file, every session |
| `.claude/rules/*.md` | claude-memory-rules | Scoped rules | When matching paths open |

Encoding is dashes, not URL: `/root/r` → `-root-r`. Capture always writes to the
current project's memory — that is the scope auto-memory understands.

## Modes

### MODE: fact (default)

A one-line bullet appended to `MEMORY.md`. Runs the full procedure below through
`scripts/remember.sh`. This is the source member's original workflow and the
default for every trigger.

### MODE: decision

For a *choice* rather than an observation. Captures the rationale and the
rejected alternatives, because that is the part auto-capture cannot see, and
marks high-stakes entries `IMPORTANT:` so they survive later pruning. Uses
`templates/entry-styles.md` style 3, and may link a topic file when the
reasoning needs more than one line.

Decision rule **D-decision**: if the user's input contains "we chose / we
evaluated / we rejected / decided to", route here rather than to the fact mode —
the rejection is the payload.

### MODE: topic

The entry is the seed for a longer note: write a one-line `- [Title](title.md)`
link in `MEMORY.md` plus the topic file alongside it, in the same memory
directory. Use only when one line genuinely cannot carry the knowledge; a topic
file costs nothing at startup, but a topic file nobody reads again is clutter
the curation sibling will have to flag.

## Conflict resolutions — explicit decision rules

These resolve defects found in the source member, and collisions with its
siblings. Apply in order.

**Rule A — Resolve the memory directory with the script, never the inline
formula. (HIGH — verified)** The member resolves memory with
`$HOME/.claude/projects/$(pwd | sed 's|/|%2F|g; s|%2F|/|; s|^/||')/memory`.
The formula is self-defeating: it URL-encodes slashes, then un-encodes only the
first one, and lands on `/root/.claude/projects/root%2Fr/memory`, which does not
exist. Real installs encode `/root/r` as `-root-r`. Consequence of getting this
wrong: the duplicate grep silently returns nothing, the skill concludes "nothing
like this recorded yet", and it writes a duplicate that the user then sees
twice. **Always** use `scripts/memory_dir.sh`.

**Rule B — On divergence, the session's loaded MEMORY.md outranks path
resolution; confirm before writing. (HIGH — verified on this machine)** Two
auto-memory dirs coexist here with different contents — `-/memory` (15 lines,
the one this session actually loaded) and `-root-r/memory` (9 lines, the one
path resolution returns). They disagree, so a write to the resolved path can be
invisible next session. Resolution: when the script warns `DIVERGENT`, show both
candidates (`memory_dir.sh --all`), state which one the session loaded, and ask
which to write to. Do not silently pick. This mirrors Rule B of
`claude-memory-rules`, which faces the same hazard on its deletes.

**Rule C — On a near-duplicate, extend or sharpen; never append a second
statement of the same fact. (MEDIUM)** The member says to *show* the existing
entry and ask "update or add new?", which leaves the door open to a duplicate
that then drifts. Resolution: default to merging into the existing line — the
same rule that stops two rules of the same behaviour from contradicting each
other applies to two notes. Ask only when the match is genuinely ambiguous, and
never delete a line without explicit confirmation; deletion is the curation
sibling's job, and it archives rather than deletes.

**Rule D — A second capture of the same knowledge is the promotion signal, not
a third note. (MEDIUM)** The member says "if you're remembering the same thing
twice, promote it to CLAUDE.md". The siblings set the thresholds differently —
review flags at 2+ occurrences, promotion fires at 3+ independent sessions or on
an explicit ask. Resolution: **capture is the sensor**. The second deliberate
capture of the same pattern is exactly the 2-occurrence flag, so this skill
suggests promotion at that point and hands off. It does not promote itself
(that is `claude-memory-rules`) and does not count sessions (that is
`memory-curation`). A user asking to remember has already decided to record;
the count is bypassed for the *note*, not for the *rule*.

**Rule E — Secrets are blocked at capture with the same gate promotion uses.
(HIGH)** The member's "never store credentials" is advisory text after the
write would already have happened. Escalate it to a hard pre-write gate — the
same credential-shape and credential-assignment patterns as `claude-memory-rules`
Rule G — because a secret in memory is one promotion away from a secret in a
committed rules file. Also block absolute home paths; they break for every other
contributor. Fail closed: when a hit is ambiguous, ask rather than write.

**Rule F — Report capacity as used, on the shared five-band ladder. (MEDIUM)**
The member's warning threshold (180 lines) and its "n/200 lines" line are both
sound, but the surrounding skill set has settled on one ladder so every skill
reports the same band. Use it, always phrased as *used*:

| Lines | Band | Action |
|---|---|---|
| < 120 | HEALTHY | none |
| 120–149 | WATCH | review at the next natural break |
| 150–179 | YELLOW | promote proven patterns, drop stale entries |
| 180–199 | RED | review now — past line 200 nothing loads |
| >= 200 | CRITICAL | entries past 200 are silently dropped at startup |

Warn at RED and CRITICAL, not at a bare 180 threshold. At YELLOW, suggest
promotion rather than warning.

**Rule G — Timestamps are part of a claim, not metadata on it. (MEDIUM —
resolves an internal contradiction)** The member's description promises
"timestamp and context" while its own Step 3 says "entries don't need
timestamps, IDs, or metadata. They're notes, not database records." The body is
right and the description was inherited marketing: real `MEMORY.md` entries are
timestamp-free one-liners, and the load budget is better spent on content.
Resolution: no timestamps by default; add a date **only** when the fact is
time-bounded and will become false on its own ("as of 2026-09 ..."). Dates
*are* used when an entry is marked as promoted or archived, but that is the
curation sibling writing an audit trail, not this skill annotating a note.

**Rule H — The `command:` / `/si:` binding is plugin-specific. (HIGH)** The
member is authored as the `/si:remember` slash command of a plugin family.
Once the skill stands alone, that binding does nothing. Resolution: dropped as
a mechanism, kept as an alias users may still type. The real trigger surface is
the `description` field, which is what Claude Code actually matches on — the
same fix `memory-health-dashboard` applied to its `/hub:status` binding.

## Procedure

### Step 1 — Resolve and verify the memory directory

```bash
bash scripts/memory_dir.sh --all          # read the warnings
MEMORY_DIR=$(bash scripts/memory_dir.sh)  # capture only the path
```

If the script warns `DIVERGENT`, apply Rule B before going further: name the
candidates, state which one this session loaded, ask which to write to. If it
exits 1, auto-memory is disabled or absent for this project — say so plainly
and stop; do not invent a directory and write into it.

### Step 2 — Parse the knowledge

Extract **what** (the concrete fact, command or value), **why it matters**
(context, if given), **scope** (this project / this file type / global), and —
the field most often skipped — **what was rejected**, if the input is a
decision. Route to MODE: decision when it is one (D-decision).

### Step 3 — Distil to one line

One bullet. Imperative or declarative, no backstory, and carrying the concrete
command or value rather than the concept. Use `templates/entry-styles.md`:
"Build with `pnpm build`", not "the project uses pnpm". If one line cannot hold
it, MODE: topic and link out.

### Step 4 — Security gate

```bash
printf '%s\n' "$ENTRY" | grep -inE '(sk[-_][A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|xox[baprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(password|passwd|secret|token|api[_-]?key)[[:space:]]*[:=][[:space:]]*[^[:space:]])' || true
```

A hit means stop, genericise (`$API_KEY`), and ask before retrying (Rule E).
`scripts/remember.sh` runs this for you and exits 2 on a hit.

### Step 5 — Duplicate check

```bash
bash scripts/remember.sh "<entry>" --dry-run
```

The script extracts distinctive words, greps `MEMORY.md`, and exits 3 with the
candidate lines when it finds a close match. On a match, apply Rule C: merge
into the strongest existing line rather than appending. `--dry-run` also
reports the capacity band without writing.

### Step 6 — Write

```bash
bash scripts/remember.sh "<entry>"          # append to MEMORY.md
bash scripts/remember.sh "<entry>" --global # flag as cross-project
```

The script appends `- <entry>`, reports the new line count and band, and emits
the capacity guidance from Rule F. It does not write IDs, timestamps or
metadata. For MODE: topic, additionally create the topic file in the same
memory directory and make the entry a link.

### Step 7 — Suggest the right graduation, as a pointer

Read the knowledge for what it actually is, and point at the sibling that owns
the next step. This skill never performs the graduation.

| It reads like | Pointer |
|---|---|
| An imperative, always/never, convention ("make Claude always X") | `claude-memory-rules` — promote to a rule |
| Something already captured once before | `claude-memory-rules` — Rule D, second capture is the promotion signal |
| A fix that repeats across projects, non-obvious, multi-step | `memory-curation` — extract into a skill |
| "What has Claude learned?" / memory feels full | `memory-curation` — review mode |

If it is none of those, it is a note, and a note is a legitimate final state.
Do not promote to feel productive.

### Step 8 — Confirm

Use the output format below. Never claim a save that did not happen; the script
exits non-zero on every failure path and the confirmation must reflect it.

## Output format

```
Saved to auto-memory

  "{{entry}}"

  {{path}}/MEMORY.md: {{n}}/200 lines [{{BAND}}]
  Claude sees this at the start of every session in this project.
```

When the band is YELLOW/RED/CRITICAL, append the matching line from Rule F.
When Rule C merged the entry instead of appending, say so:

```
Merged into an existing entry

  line {{n}}: "{{revised line}}"
  (appending a duplicate would let the two drift apart)
```

When the security gate fired, when the directory could not be resolved, or when
divergence blocked the write pending confirmation, report that in the same
shape with a reason and no success line.

## Files in this skill

| Path | Purpose |
|---|---|
| `scripts/remember.sh` | The full capture: secret gate → duplicate check → write → capacity report. `--dry-run`, `--global`, `--stdin` |
| `scripts/memory_dir.sh` | Resolves the auto-memory dir; `--all` lists candidates and detects divergence (Rules A, B). Functionally identical to the canonical `claude-memory-rules` resolver, bundled so this skill stands alone |
| `templates/entry-styles.md` | The five entry styles: fact, concrete value, decision-with-rejection, time-bounded, `#global` — plus what never goes in |

## Confidence & unverified claims

- **HIGH — the memory-dir formula in the source member is broken.** Verified by
  evaluation: it yields `/root/.claude/projects/root%2Fr/memory`, which does not
  exist. The real encoding is `-root-r`, verified on disk. This is why Rule A
  and the bundled script exist.
- **HIGH — divergent auto-memory dirs are a real write hazard.** Verified on
  this machine: `-/memory` at 15 lines (the one this session loaded) and
  `-root-r/memory` at 9 lines, with different contents. Rule B exists because
  path resolution and session loading do not agree.
- **HIGH — entries are timestamp-free one-liners.** Verified against the actual
  `MEMORY.md` on this machine: title, optional topic-file link, one clause, no
  dates or IDs. This resolves the member's internal contradiction (Rule G).
- **MEDIUM — the five-band capacity ladder.** The ~200-line cap on what loads at
  startup is used consistently across the whole sibling set and matches the
  load behaviour they describe, but the intermediate band boundaries are an
  agreed operating convention, not a documented hard limit. If the cap is wrong,
  what breaks is the urgency of the warning, not the write itself.
- **MEDIUM — "second capture is the promotion signal" (Rule D).** It is the
  coherent reading of three sibling statements that each set a different
  threshold (member: twice; curation: 2 sessions; memory-rules: 3+ or explicit).
  It is a synthesis for consistency, not something any source documents.
- **MEDIUM — "entries past 200 lines are not loaded at startup."** Asserted by
  every sibling in this set and consistent with the capped-load model; not
  independently confirmed against Claude Code's implementation.
- **LOW — `~/.claude/CLAUDE.md` as a global target.** No such file exists on
  this machine. Named only because two siblings reference it; this skill never
  writes there, and any global graduation is handed to `claude-memory-rules`
  with that caveat attached.
- **Unverified — the `/si:remember` command binding.** It belongs to the source
  plugin's command namespace and is kept only as a user-facing alias (Rule H);
  the skill is triggered by `description`, not by the command key.
- **Not reasserted (dropped):** the member's description claim that capture adds
  a "timestamp" — contradicted by its own body and by every real entry on disk
  (Rule G). No version numbers, plugin-marketplace install paths, or hook
  overhead figures are carried over, since the single member carried none.

## Provenance

Single-member family. Source member: `remember`
(`/root/.claude/skills/remember/SKILL.md`), authored as the `/si:remember`
command. It carried no scripts or templates — its duplicate check was an inline
shell formula (broken, Rule A) and its output was hand-written prose. The two
scripts and the template here are new, written to make the member's own
documented steps actually execute. The original member is untouched.
