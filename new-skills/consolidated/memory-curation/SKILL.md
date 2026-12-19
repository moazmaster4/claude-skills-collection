---
name: memory-curation
description: >-
  Curate Claude Code's auto-memory into durable project knowledge. Review MEMORY.md
  for promotion candidates, stale entries, broken topic links and duplicates;
  graduate proven patterns into CLAUDE.md and .claude/rules/; extract recurring
  solutions into reusable skills. Use when: reviewing what Claude has learned about
  a project; a learning keeps recurring and should become an enforced rule; MEMORY.md
  is filling up or past capacity; a debugging solution is worth turning into a skill;
  checking memory health; a referenced topic file or source path has gone missing.
version: 1.0.0
metadata:
  source: self-improving-agent
  domain: agents / claude-code
  siblings:
    - claude-memory-rules   # owns promote/status mechanics + memory_dir.sh + the capacity ladder
    - skill-creation        # owns SKILL.md authoring standards for extracted skills
  updated: 2026-09-20
---

# Memory Curation

> Auto-memory captures. This skill curates.

Claude Code's auto-memory records project patterns, debugging insights and user
preferences in `MEMORY.md` plus topic files. It has no judgment about which
learnings are temporary, which deserve to become enforced rules, or which
solutions are good enough to become reusable skills. That judgment is the work
here.

## When to use

| Signal | Mode |
|--------|------|
| "What has Claude learned about this project?" | **review** |
| A learning has recurred across sessions and deserves to be a rule | **promote** |
| MEMORY.md is long, or the status check shows YELLOW/RED/CRITICAL | **review** then **promote** |
| A MEMORY.md entry points at a topic file or source path that no longer exists | **review** |
| Two memory entries say substantially the same thing | **review** (consolidate) |
| A decision or constraint must be recorded deliberately, not left to auto-capture | **remember** |
| A fix or workflow is non-obvious and repeats across projects | **extract** |
| "How full is my memory / is anything stale?" | **status** |

Anti-signal: general coding practice, or knowledge inseparable from one
codebase's internals. That belongs in a comment or a rule, not in a portable
skill — see **extract**.

## Scope and boundaries

This skill is the **analysis and judgment layer**. It deliberately does not
reimplement two neighbouring skills:

- **Promotion mechanics and the capacity ladder** are owned by
  `/root/skills_merged/claude-memory-rules`. That skill ships
  `scripts/memory_dir.sh` (the only validated auto-memory directory resolver)
  and `scripts/memory_status.sh`. Use them; do not hand-roll the encoded project
  path — the naive `%2F` formula resolves to a directory that does not exist, so
  every grep silently returns nothing and the analysis wrongly concludes "no
  prior knowledge in memory".
- **SKILL.md authoring standards and quality gates** are owned by
  `/root/skills_merged/skill-creation`. The **extract** mode below decides
  *whether* a pattern is worth a skill and isolates the reusable shape; it then
  hands off to `skill-creation` for the actual scaffolding.

## The memory stack

| File | Who writes | Scope | Loaded |
|------|-----------|-------|--------|
| `./CLAUDE.md` | You (+ promote) | Project rules | Full file, every session |
| `~/.claude/CLAUDE.md` | You | Global preferences | Full file, every session |
| `~/.claude/projects/<encoded>/memory/MEMORY.md` | Claude (auto) | Project learnings | Treated as capped at 200 lines |
| `~/.claude/projects/<encoded>/memory/*.md` | Claude (overflow) | Topic-specific notes | On demand |
| `.claude/rules/*.md` | You (+ promote) | Scoped rules | When a matching file is opened |
| `~/.claude/projects/<encoded>/memory/archive/*.md` | This skill | Promotion records | Never auto-loaded |

```
CLAUDE.md  ─┐                ┌─ .claude/rules/*.md   (scoped, globs)
             │   review ────►├─ archive/promotion-*.md (traceability)
MEMORY.md  ──┤   promote ───►└─ CLAUDE.md            (global, full load)
             │   extract ────►─ new skill ──► skill-creation (handoff)
topic files ─┘   remember ───►─ MEMORY.md / topic file (deliberate capture)
```

## Modes

| Mode | Purpose | Owned here? |
|------|---------|-------------|
| **review** | Analyze memory; produce a ranked curation report | yes — core |
| **promote** | Graduate one proven pattern into an enforced rule | decision here, mechanics via `claude-memory-rules` |
| **status** | Capacity + health dashboard | via `claude-memory-rules/scripts/memory_status.sh` |
| **remember** | Capture a deliberate decision that auto-capture would miss | yes |
| **extract** | Decide whether a pattern is worth a portable skill | decision here, authoring via `skill-creation` |

---

## Mode: review (the core)

Run `scripts/review.sh`. It resolves the memory directory through the sibling
script, then reports:

1. **Capacity** on the shared ladder — MEMORY.md `healthy <120 | watch 120-149
   | yellow 150-179 | red 180-199 | critical >=200`; CLAUDE.md `healthy <150 |
   watch 150-200 | critical >200`.
2. **Already-enforced entries** — memory entries where two or more distinctive
   content words from the title *and* the note also appear in `CLAUDE.md` or
   `.claude/rules/`. Both sources are read because a memory entry titled "Always
   Run Tests" and a rule reading "run pytest before committing" are the same
   learning with no shared title vocabulary. Generic boilerplate words are
   excluded so they cannot manufacture a false match. These are archive
   candidates, never deletions.
3. **Broken topic links** — `- [Title](file.md)` entries whose `file.md` is absent.
4. **Stale file references** — paths with code extensions that no longer exist.
5. **Duplicate pairs** — entries sharing two or more title words.

```bash
bash scripts/review.sh                       # human report
bash scripts/review.sh --json                # machine-readable
CLAUDE_PROJECT_DIR=/path bash scripts/review.sh
```

Then apply judgment, in this order of value:

1. **Fix what is wrong** (broken links, stale refs) — cheap, immediate, no risk.
2. **Consolidate duplicates** into one entry, keeping the more specific title.
3. **Promote** entries with real recurrence (decision rule D2).
4. **Archive** the already-enforced entries, after verifying the rule loads.

Never promote to hit a line-count target. Promote because the pattern is proven;
the line count tells you when to *stop deferring* the decision, not what to pick.

---

## Mode: promote

A promotion moves a learning from Claude's scratchpad into the project's rule
system. The voice change is the point:

- **MEMORY.md (capture):** "I noticed this project uses pnpm" — background context.
- **CLAUDE.md (rule):** "Use pnpm, not npm" — enforced instruction.

### Where to promote

| Knowledge applies to | Target |
|---------------------|--------|
| The whole project, all files | `CLAUDE.md` |
| A file type, directory, or workflow | `.claude/rules/<scope>.md` with a `paths:` glob |
| Every project on this machine | `~/.claude/CLAUDE.md` |
| Reusable across unrelated projects | a skill (see **extract**) |

Scoped rules load only when a matching file is open — zero overhead otherwise —
so prefer `.claude/rules/` whenever the pattern has a natural file scope. Use
`templates/rule-scoped.md`.

### Procedure (5 steps, archive-first)

1. **Cite the evidence.** Name the sessions or projects where the pattern
   recurred, and state what would break if the rule were wrong. No evidence, no
   promotion — downgrade it to a plain note.
2. **Write the rule** in imperative voice at the chosen target.
3. **Record the graduation** in `memory/archive/` using
   `templates/promotion-record.md`, including the exact rule text. This is the
   rollback path: if the rule file is later deleted, the knowledge survives.
4. **Verify it loads.** A scoped rule must match its globs; a `CLAUDE.md` rule
   must appear in the next session's loaded context.
5. **Archive the memory entry** — move it out of `MEMORY.md` into the archive
   record, and only after step 4 passes.

### Decision rules (conflict resolutions)

**D1 — Archive, never auto-delete.** The source skill's lifecycle ended each
promotion by *removing* the MEMORY.md entry. That conflicts with two things:
auto-memory may simply re-record the same observation (causing flapping), and
deletion is destructive. So a promotion archives first and prunes only after the
rule is verified live — and pruning a memory entry is a deletion, so it is
confirmed with the user rather than done silently.

**D2 — Recurrence is counted in independent sessions, not occurrences.** The
source said "recurs 2-3x" without a unit. A single long session can produce three
mentions of one quirk that is never seen again. Rule: **2 independent sessions**
= rule candidate; **3+ sessions, or 2+ projects** = skill-extraction candidate.
Aligns with `skill-creation`'s "recurring across 2+ projects" criterion.

**D3 — Promotion buys enforcement and visibility, not priority.** The source
claimed promoted rules "have higher priority". There is no reliable evidence that
`CLAUDE.md` overrides `MEMORY.md` by precedence — they are different injection
points. Treat promotion as *conversion of a note into an instruction* plus
*full-file rather than capped loading*. If a `CLAUDE.md` rule and a `MEMORY.md`
note disagree, resolve it by editing one of them; do not rely on assumed
precedence to win the argument.

**D4 — Promote the pattern, not the incident.** "The build broke on Node 22" is an
incident. "This project requires Node 20 LTS; v22 breaks the build" is a rule.
Promote the latter.

---

## Mode: remember

Deliberate capture, for the class of knowledge auto-memory reliably *under*-records:
decisions, rejections and constraints, rather than observations.

Auto-capture is good at "Claude noticed this project uses pnpm". It is poor at
"we evaluated pnpm, npm and yarn and rejected yarn because of the lockfile
split" — the rejection rationale is the valuable part and it is invisible to
observation.

Write the entry with the rationale and the rejected alternative, and mark
high-stakes entries so they are never silently pruned:

```markdown
- [Project requires Node 20 LTS](node-version.md) — v22 breaks the build;
  evaluated v22 and bun, rejected both. IMPORTANT: do not upgrade without a CI run.
```

Decision rule **D5**: `remember` is not a substitute for promotion. If the thing
matters enough to record deliberately, ask whether it matters enough to be a
rule. Capture is for things that are true but not yet enforced.

---

## Mode: extract

Decide whether a proven pattern deserves to become a standalone skill. This mode
owns the **decision**; `skill-creation` owns the **authoring**.

A learning is extraction-eligible when **any** is true:

| Criterion | Signal |
|-----------|--------|
| Recurring | Same issue across 2+ projects, or 3+ sessions |
| Non-obvious | Required real debugging to discover |
| Portable | Not tied to one codebase's specifics |
| Multi-step | A fix that is easy to forget or get out of order |
| User-flagged | "Save this as a skill", "I want to reuse this" |

Then produce the handoff brief, and stop — do not write the SKILL.md here:

1. **Name the pattern** in imperative form ("audit memory before deleting a
   branch", not "how I once dealt with branches").
2. **Write the trigger phrases** — the wording a future session would naturally
   use. A skill that cannot be triggered is a skill that is never used.
3. **List the failure modes** the pattern defends against. These become the
   anti-signals in the new skill.
4. **Hand off to `skill-creation`** with evidence + triggers + failure modes.

Decision rule **D6**: extraction and promotion are different graduations. A rule
changes behaviour *in this project*; a skill changes capability *everywhere*. If
the knowledge only helps this repo, it is a rule even if it recurs often.

---

## Mode: status

Delegated — run the sibling dashboard rather than re-deriving health:

```bash
bash /root/skills_merged/claude-memory-rules/scripts/memory_status.sh [--brief]
```

Interpretation is owned here: a RED or CRITICAL verdict means *review now*; a
WATCH verdict means *review at the next natural break*, not immediately.
`CLAUDE.md` past 200 lines is a scoping problem, not a deletion problem — move
patterns into `.claude/rules/`.

---

## Output format

A review ends with a report containing exactly these sections, so a later session
can diff it against a previous one:

```
## Memory Curation Report — <project> — <date>
Capacity        MEMORY.md N lines [STATE] · CLAUDE.md N lines [STATE] · rules/ N
Archive         N entries already enforced (list, with target rule file for each)
Broken links    N (entry -> missing file)
Stale refs      N (path list)
Duplicates      N pairs (list)
Promotions      N proposed, each with evidence count and target
Extractions     N proposed, each with trigger phrases and failure modes
Deferred        entries reviewed and deliberately left as notes, with the reason
```

Every "Deferred" line is load-bearing: it records that a human looked and chose
not to act, which stops the same candidate from being re-flagged every review.

## Confidence and unverified claims

**High.** The file layout under `~/.claude/projects/<encoded>/memory/`, the
existence of topic overflow files, full-file loading of `CLAUDE.md` each session,
`.claude/rules/*.md` with `paths:` globs loading only for matching files, and the
`AGENTS.md` / `.github/copilot-instructions.md` equivalents on Codex CLI and
GitHub Copilot are all directly observable or standard documented behaviour.

**Medium.** The 200-line MEMORY.md capacity ladder. It is used consistently by
the sibling `claude-memory-rules` skill and its scripts, so it is treated here as
the *agreed operating convention* rather than re-derived — but it was not
verifiable against official documentation, and a truncation boundary may differ by
version or setting. Consequence if wrong: the ladder would be a soft capacity
guide rather than a hard "not loaded" boundary, and the review's urgency messaging
would be too alarmist. The curation logic (archive, consolidate, promote) does not
depend on the exact number, so a wrong threshold degrades the report's urgency,
not its correctness.

**Low / dropped — do not reassert.** The source skill's claim that auto-memory
arrived in "v2.1.32+" (version number unverifiable, and unnecessary — the feature
is either present or not). Its OpenClaw / ClawHub behaviour and `clawhub install`
path (external tool, unverified). Its "~30 tokens per error" hook overhead
(unverifiable performance figure). Its `../playwright-pro/` relative link (broken
from this location). Its plugin-marketplace install instructions (not applicable
to a merged skill directory). All removed rather than repeated.

**Dropped for thesis consistency, not for accuracy:** the source described an
`error-capture` PostToolUse hook that appends failed-command output to
auto-memory. Whatever its merits, a *capture* hook contradicts this skill's own
premise — auto-memory is capture, curation is judgment — so it is not part of
memory-curation. Capture is auto-memory's job; if a capture hook is wanted, it
belongs with the memory tooling, not here.

## Bundled files

- `scripts/review.sh` — the review analysis (capacity, already-enforced, broken
  links, stale refs, duplicates). Plain text or `--json`.
- `templates/rule-scoped.md` — `.claude/rules/` scaffold with `paths:` globs.
- `templates/promotion-record.md` — archive record; the rollback path for every
  promotion.
