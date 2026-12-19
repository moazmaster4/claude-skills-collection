---
name: skill-creation
description: >-
  Turn a proven pattern, debugging solution, or recurring workflow into a
  standalone, portable Claude Code skill. Use when: the user says "save this as a
  skill", a fix or workflow repeats across projects and should be packaged, a
  debugging discovery is non-obvious and worth reusing, or an existing skill needs
  to be scaffolded to a standard structure with SKILL.md, README, and examples.
  Produces self-contained skills with quality gates.
version: 1.1.0
metadata:
  source: extract
  domain: devtools
  updated: 2026-09-17
---

# Skill Creation from Patterns

Transforms a recurring pattern or debugging solution into a standalone, portable
skill that can be installed in any project.

## When to Use

A learning qualifies for skill extraction when **any** of these are true:

| Criterion | Signal |
|-----------|--------|
| **Recurring** | Same issue across 2+ projects |
| **Non-obvious** | Required real debugging to discover |
| **Broadly applicable** | Not tied to one specific codebase |
| **Complex solution** | Multi-step fix that is easy to forget |
| **User-flagged** | "Save this as a skill", "I want to reuse this" |

**Anti-signal:** if the knowledge is already general coding practice, or is
inseparable from one codebase's specifics, it does not belong in a portable skill.

## Modes / Frameworks

| Mode | Source material | Use when |
|------|-----------------|----------|
| **Memory-driven extraction** | Auto-memory entries found by keyword grep | A prior session recorded the real debugging path — the most reliable source, since it reflects what actually happened |
| **Description-driven extraction** | The user's inline description | No memory match exists, or the user is describing a convention rather than a debugging discovery |
| **Dry-run preview** | `--dry-run` | You want to see the generated file layout and naming before anything is written to disk |

Both extraction modes produce the same file structure and pass the same quality
gates; they differ only in where the source knowledge comes from.

## Usage

```bash
/si:extract <pattern description>                     # Interactive extraction
/si:extract <pattern> --name docker-m1-fixes          # Specify skill name
/si:extract <pattern> --output ./skills/              # Custom output directory
/si:extract <pattern> --dry-run                        # Preview without creating files
```

## Procedure

### Step 1 — Identify the pattern

Read the user's description. Search auto-memory for related entries:

```bash
MEMORY_DIR="$HOME/.claude/projects/$(pwd | sed 's|/|%2F|g; s|%2F|/|; s|^/||')/memory"
grep -rni "<keywords>" "$MEMORY_DIR/"
```

If matches exist in auto-memory, use those entries as source material. If not, use
the user's description directly.

### Step 2 — Determine skill scope

Ask at most 2 questions:

- "What problem does this solve?" (if not clear)
- "Should this include code examples?" (if applicable)

Do not over-interview — the point is to capture a validated pattern, not to
redesign it.

### Step 3 — Generate the skill name

Rules:

- Lowercase, hyphens between words.
- Descriptive but concise (2–4 words).
- Examples: `docker-m1-fixes`, `api-timeout-patterns`, `pnpm-workspace-setup`.

### Step 4 — Create the skill files

```
<skill-name>/
├── SKILL.md            # Main skill file with frontmatter
├── README.md           # Human-readable overview
└── reference/          # (optional) Supporting documentation
    └── examples.md     # Concrete examples and edge cases
```

### Step 5 — Write SKILL.md to the standard structure

```markdown
---
name: "skill-name"
description: "<one-line description>. Use when: <trigger conditions>."
---

# <Skill Title>

> One-line summary of what this skill solves.

## Quick Reference

| Problem | Solution |
|---------|----------|
| {{problem 1}} | {{solution 1}} |
| {{problem 2}} | {{solution 2}} |

## The Problem

{{2-3 sentences explaining what goes wrong and why it's non-obvious.}}

## Solutions

### Option 1: {{Name}} (Recommended)

{{Step-by-step with code examples.}}

### Option 2: {{Alternative}}

{{For when Option 1 doesn't apply.}}

## Trade-offs

| Approach | Pros | Cons |
|----------|------|------|
| Option 1 | {{pros}} | {{cons}} |
| Option 2 | {{pros}} | {{cons}} |

## Edge Cases

- {{edge case 1 and how to handle it}}
- {{edge case 2 and how to handle it}}
```

### Step 6 — Run the quality gates

Before finalizing, verify:

- [ ] SKILL.md has valid YAML frontmatter with `name` and `description`.
- [ ] `name` matches the folder name (lowercase, hyphens).
- [ ] Description includes "Use when:" trigger conditions.
- [ ] Solutions are self-contained (no external context needed).
- [ ] Code examples are complete and copy-pasteable.
- [ ] No project-specific hardcoded values (paths, URLs, credentials).
- [ ] No unnecessary dependencies.

### Step 7 — Report

```text
Skill extracted: {{skill-name}}

Files created:
  {{path}}/SKILL.md          ({{lines}} lines)
  {{path}}/README.md         ({{lines}} lines)
  {{path}}/reference/examples.md  ({{lines}} lines)

Source: MEMORY.md entries at lines {{n, m, ...}} (retained — the skill is
portable, the memory is project-specific)
```

## Examples

### Extracting a debugging pattern

```bash
/si:extract "Fix for Docker builds failing on Apple Silicon with platform mismatch"
```

Creates `docker-m1-fixes/SKILL.md` with:

- The platform mismatch error message (the searchable string).
- Three solutions (build flag, Dockerfile, docker-compose).
- A trade-offs table.
- A performance note about Rosetta 2 emulation.

### Extracting a workflow pattern

```bash
/si:extract "Always regenerate TypeScript API client after modifying OpenAPI spec"
```

Creates `api-client-regen/SKILL.md` with:

- Why manual regen is needed.
- The exact command sequence.
- A CI integration snippet.
- Common failure modes.

## Tips

- Extract patterns that would save time in a *different* project.
- Keep skills focused — one problem per skill.
- **Include the error messages people would search for** — a skill that cannot be
  found by its failure string is never invoked.
- Test the skill by reading it without the original context — does it still make
  sense?

## Output Format

The final report is the Step 7 block: the skill name, the files created with line
counts, the source (memory entries or user description), and how to install it.

## Conflict Resolutions & Decision Rules

| Question | Decision rule |
|----------|---------------|
| Use auto-memory entries or the user's description? | **Memory first** — it is the durable record of what actually happened. Fall back to the description only when memory has no match. Never delete or move the memory entries: the skill is portable, the memory is project-specific, and both should coexist. |
| One solution or several? | **Several, ranked.** The structure mandates a Recommended option plus an alternative with a trade-offs table — a single solution gives the reader no escape hatch when their constraints differ. |
| How much to interview? | **At most 2 questions.** The pattern is already proven; extended interviewing risks inventing requirements the user never had. |
| Naming: clever or boring? | **Boring and searchable.** 2–4 hyphenated words describing the problem. A clever name cannot be found. |

## Confidence & Unverified Claims

- **High confidence:** the extraction workflow, the SKILL.md template, and the
  quality gates are internally coherent and produce operationally usable skills.
  The quality-gate checklist in particular is a strong safeguard against the most
  common failure (a skill that only works in its origin project).
- **Unverified — memory directory path formula.** The
  `$HOME/.claude/projects/$(pwd | sed 's|/|%2F|g; ...')/memory` construction is the
  source skill's heuristic for locating auto-memory. It is fragile (the exact
  encoding of the project path can differ between Claude Code versions and
  platforms). If the grep returns nothing, do not conclude the memory is absent —
  fall back to the user's description rather than asserting no prior knowledge.
- **Unverified — the `skill-extractor` agent.** The source skill says to "spawn the
  `skill-extractor` agent for the actual file generation." Such a named subagent
  may not exist in a given installation. If it does not, generate the files directly
  — the SKILL.md template in Step 5 is the complete specification and does not
  require the subagent.
- **Unverified — install/publish commands.** The source skill's report block
  references `/plugin install` and `clawhub publish {{path}}`. Neither command was
  verifiable. Do not present them as working commands; describe installation as
  "copy the skill directory into your skills directory" unless the target
  platform's install mechanism is known.
- **Note on this merged skill:** this skill itself follows the source structure but
  intentionally deviates in one way — it adds a "Confidence & unverified claims"
  section, which the source template omits. That addition is deliberate (it is what
  the consolidation task requires) and is a reasonable extension of the template for
  skills that make factual claims.
