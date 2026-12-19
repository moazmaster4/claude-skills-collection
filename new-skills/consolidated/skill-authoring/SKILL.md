---
name: skill-authoring
description: "Author a well-structured Claude Code skill from scratch, or restructure an existing one. This skill should be used when the user asks to create, build, write, update, or refactor a skill; when deciding what belongs in SKILL.md versus scripts/, references/, or assets/; when a skill's description does not trigger reliably; or when a template still carries TODO placeholders before shipping. Owns the deep authoring craft: trigger and description design, structure-pattern selection, progressive-disclosure budgeting, and the pre-ship self-review. Triggers: create a skill, write a skill, build a skill, author a skill, make a new skill, my skill never triggers, skill description is too vague, skill is too long, package this skill, scaffold a skill, SKILL.md template."
version: 1.0.0
license: Apache-2.0
metadata:
  merged_from_family: skill-authoring
  domain: agents / claude-code
  members_read: 1
  members:
    - skill-creator (Anthropic skill-authoring guide, Apache-2.0, /root/.claude/skills/skill-creator/)
  scripts_bundled:
    - scripts/init_skill.py (verbatim from skill-creator)
    - scripts/package_skill.py (verbatim from skill-creator)
    - scripts/quick_validate.py (verbatim from skill-creator)
  references_bundled:
    - references/trigger_craft.md
  updated: 2026-09-20
---

# Skill Authoring — the craft of writing a skill that gets used

Author new skills, and restructure existing ones, to the standard anatomy. This
skill owns the *craft*: what makes a skill selectable, how to choose its
structure, where each piece of knowledge belongs, and what to check before it
ships. One source member was merged; it is expanded here with the trigger design
and self-review material the source treats only briefly.

---

## When to use

Use this skill when the task is **writing or restructuring a skill itself**,
rather than doing the work a skill enables.

| Intent | Mode |
|--------|------|
| Author a new skill from examples or a spec | [A — Author from scratch](#mode-a--author-from-scratch) |
| Choose how to organize a skill's sections | [B — Structure-pattern selection](#mode-b--structure-pattern-selection) |
| Decide what belongs in SKILL.md vs scripts/references/assets | [C — Resource-budget design](#mode-c--resource-budget-design) |
| Fix, shorten, or re-trigger an existing skill | [D — Rewrite an existing skill](#mode-d--rewrite-an-existing-skill) |
| Write or repair the description so the skill actually fires | [A](#mode-a--author-from-scratch) step 4, then `references/trigger_craft.md` |

**Do not use this skill for:**

- Finding, vetting, or installing an existing skill from outside —
  `/root/skills_merged/skill-collection/` (Modes A, B, D, E).
- Extracting a skill from a *proven pattern, debugging discovery, or auto-memory*
  — `/root/skills_merged/skill-creation/`. That is extraction of lived
  knowledge; this skill is authoring to a spec. See
  [C4](#c4--extraction-vs-authoring).
- Deep validation, runtime testing, quality scoring, or tier classification of a
  finished skill — `/root/skills_merged/skill-testing/` (four-tool QA pipeline).
  `quick_validate.py` here is the author's fast inner loop, not a substitute.
- Security scanning of an untrusted skill —
  `/root/skills_merged/skill-security-audit/`. Authors should self-audit before
  publishing; see [Step 7](#step-7--pre-ship-self-review).
- Packaging and validating as part of a collection workflow —
  `/root/skills_merged/skill-collection/` Mode C. That mode is the condensed
  quick-start; this skill is the full craft. See
  [C1](#c1--who-owns-authoring-this-skill-or-skill-collection-mode-c).

---

## The anatomy everything else assumes

```
skill-name/
├── SKILL.md (required)
│   ├── YAML frontmatter: name (required), description (required)
│   └── Markdown instructions
├── scripts/     - Executable code; deterministic, token-efficient, may run unread
├── references/  - Docs loaded into context as needed
└── assets/      - Files used in output (templates, icons, fonts, boilerplate)
```

**Progressive disclosure — three loading levels.** Design against all three, not
just the first.

1. **Metadata** (`name` + `description`) — always in context, ~100 words. This is
   the *only* thing that decides selection. See `references/trigger_craft.md`.
2. **`SKILL.md` body** — loaded when the skill triggers. Keep under ~5k words.
3. **Bundled resources** — loaded as needed; effectively unbounded, because
   scripts can execute without being read into context.

The body is written for **another instance of the agent**, one that has none of
the context the author has. Include what is beneficial and non-obvious: real
procedural knowledge, domain-specific detail, reusable assets. Omit what the
reader already knows.

---

## Modes / frameworks

### Mode A — Author from scratch

The source member's six-step process, in order. Skip a step only with a stated
reason — the steps skipped are usually the ones whose absence shows up later.

**Step 1 — Understand the skill with concrete examples.**

Gather real usage examples, either direct from the user or generated and
validated by user feedback. Ask:

- "What functionality should the skill support? X, Y, anything else?"
- "Can you give examples of how this would be used?"
- "What would a user say that should trigger this skill?"

Ask the most important question first, and follow up as needed. Do not ask too
much in a single message — overwhelming the user early yields confident answers
to questions that were never the point.

Conclude when there is a clear sense of the functionality the skill should
support. This step remains valuable for an existing skill; skip it only when the
usage patterns are already clearly understood.

**Step 2 — Plan the reusable contents.**

For each example, consider executing it from scratch and identify what would be
rewritten or re-discovered every time:

| Recurring cost | Becomes |
|----------------|---------|
| The same code rewritten each time | a `scripts/` file |
| The same boilerplate output produced each time | an `assets/` template |
| Table schemas, API shapes, policies re-discovered each time | a `references/` file |

Worked examples from the source member:

- `pdf-editor` handling "rotate this PDF" → rotation code rewritten every time →
  `scripts/rotate_pdf.py`.
- `frontend-webapp-builder` handling "build me a todo app" → the same HTML/React
  boilerplate each time → `assets/hello-world/`.
- `big-query` handling "how many users logged in today" → schemas and
  relationships re-discovered every time → `references/schema.md`.

**Step 3 — Initialize.**

Skip only if the skill already exists and needs iteration or packaging — in that
case go straight to Mode D or to packaging.

```bash
scripts/init_skill.py <skill-name> --path <output-directory>
```

Generates the skill directory, a `SKILL.md` template with frontmatter and TODO
placeholders, and `scripts/`, `references/`, and `assets/` with example files to
customize or delete. **Gate the name before running it** — see
[C2](#c2--the-name-gate-gap-in-init_skillpy).

**Step 4 — Edit.**

Start from the reusable contents identified in Step 2; that work may require
user input (brand assets for `assets/`, policy documents for `references/`).
Delete every example file and directory the skill does not need.

Write the body in **imperative/infinitive form** — verb-first, objective,
instructional. "To accomplish X, do Y", not "You should do X". Write the
`description` in **third person** ("This skill should be used when...").

Complete `SKILL.md` by answering, in order:

1. What is the purpose of the skill, in a few sentences?
2. When should the skill be used?
3. In practice, how should the skill be used? — every bundled resource developed
   in Step 2 is referenced here, or the reader will not know it exists.

Then read `references/trigger_craft.md` and write the description to that
standard. Do not leave Step 4 with a TODO still in the description.

**Step 5 — Package.**

```bash
scripts/package_skill.py <path/to/skill-folder> [output-directory]
```

Validates first (frontmatter format and required fields, naming convention,
description quality, resource references), then builds a zip named after the
skill. On validation failure it reports errors and exits without packaging —
fix and re-run. Validation is also available standalone:

```bash
scripts/quick_validate.py <skill_directory>
```

`quick_validate.py` checks: `SKILL.md` present; frontmatter delimited; `name`
and `description` present; `name` hyphen-case (`^[a-z0-9-]+$`, no leading,
trailing, or doubled hyphens); no angle brackets in `description`. That is five
checks — it is not a full quality gate. See
[C3](#c3--validation-depth-quick_validatepy-vs-skill-testing) and
[Step 7](#step-7--pre-ship-self-review).

**Step 6 — Iterate.**

Use the skill on real tasks; notice struggles and inefficiencies; identify how
`SKILL.md` or the bundled resources should change; implement and test again.
Most iteration requests arrive right after use, while the failure is fresh —
capture it then.

### Mode B — Structure-pattern selection

The `init_skill.py` template embeds four organization patterns. Choose before
writing, not after, and mix them when the skill needs it.

| Pattern | Fits | Shape |
|---------|------|-------|
| **Workflow-based** | Sequential processes with clear step order | Overview → decision tree → Step 1 → Step 2 … |
| **Task-based** | A collection of distinct operations on the same artifact | Overview → quick start → Task A → Task B … |
| **Reference/guidelines** | A standard or specification to be applied | Overview → guidelines → specifications → usage |
| **Capabilities-based** | Several interrelated features of one integrated system | Overview → core capabilities → numbered features |

Examples from the source: document skills are workflow-based (a decision tree
into read/create/edit); file-format skills are task-based (merge, split,
extract); brand and coding-standard skills are reference/guidelines; product and
platform skills are capabilities-based.

Most real skills combine patterns — task-based at the top, workflow-based for the
one genuinely sequential operation. Delete the template's guidance section once
the choice is made; it exists to be read once.

### Mode C — Resource-budget design

Three resource kinds, separated by how the reader encounters them.

| Kind | Loaded into context? | Include when | Examples |
|------|----------------------|--------------|----------|
| `scripts/` | No — may execute unread | The same code is rewritten repeatedly, or deterministic reliability matters | `rotate_pdf.py`, `fill_fillable_fields.py` |
| `references/` | Yes, as needed | Documentation the reader should consult while working | `schema.md`, `api_docs.md`, `policies.md` |
| `assets/` | No — used in the produced output | The skill needs files that end up in what the user gets back | `logo.png`, `slides.pptx`, `frontend-template/`, `font.ttf` |

Two rules that do the real work:

- **Avoid duplication.** Information lives in either `SKILL.md` or a
  `references/` file, never both. Prefer `references/` for detail; keep only
  essential procedural instructions in `SKILL.md`. This keeps `SKILL.md` lean
  while the detail stays discoverable.
- **Index large references.** If a reference file is large (>10k words), include
  grep search patterns for it in `SKILL.md`, so the reader can find the right
  part without loading the whole file.

Note the trade in `scripts/`: they are token-efficient and may run unread, but
they still need to be *readable*, because the reader will open them for patching
and environment-specific adjustment.

### Mode D — Rewrite an existing skill

Use when the skill already exists and the request is to fix, shorten, or
re-trigger it rather than replace it. Step 3 is skipped; Steps 1, 2, 4–6 still
apply.

Diagnose by symptom, then apply the matching fix.

| Symptom | Diagnosis | Fix |
|---------|-----------|-----|
| Never fires, or fires on the wrong thing | Description lacks trigger conditions or a scope fence | Rewrite the description; `references/trigger_craft.md` |
| `SKILL.md` is long and slow to work from | Detail accumulated in the body | Move detail to `references/`; apply the avoid-duplication rule |
| Same content in two places | Duplication across body and reference | Keep one, prefer the reference |
| Reader misses a bundled script entirely | Step 4 question 3 was never answered | Add the explicit reference and how to invoke it |
| Ships with `[TODO:` text or placeholder files | Template was initialized and never finished | Step 7 checklist |
| Works only in its origin project | Hardcoded paths, URLs, credentials | Replace with parameters; see [Step 7](#step-7--pre-ship-self-review) |

A rewrite is finished when the skill reads correctly to someone who has never
seen the original.

---

## Conflict resolutions

### C1 — Who owns authoring: this skill, or skill-collection Mode C?

`skill-collection` absorbed `skill-creator` as its Mode C "Author-a-skill" — a
condensed ~80-line summary inside the collection lifecycle, aimed at a user who
is finding, vetting, and installing skills and authors one along the way. This
skill is the full craft.

*Resolution: two depths, one rule.* **The task is authoring-centered — "write me a
skill", "fix this skill's triggers", "this skill is too long" — use this skill.
The task is collection-centered — "find and install a skill", "package this for
distribution", "vet this candidate" — use `skill-collection`, whose Mode C is
sufficient in context.** When `skill-collection` Mode C's summary is not enough,
it defers here; when this skill's packaging step is all that is needed, it
defers there. Neither contradicts the other: the same six steps, at different
depth, for different entry points.

### C2 — The name gate gap in `init_skill.py`

`init_skill.py`'s usage text states a 40-character maximum and a hyphen-case
requirement for skill names, but the script **enforces neither**. Verified
directly: `init_skill.py "bad name" --path …` happily creates a directory
literally named `bad name`, and `init_skill.py` accepts a 50-character name that
`quick_validate.py` then passes. The name rule is documented but not machine-
checked at the only point where it is cheap to check — before files exist.

*Resolution: keep the scripts verbatim and gate manually.* The bundled scripts
are byte-identical to `skill-collection`'s copies; diverging them would create
three disagreeing versions of the same artifact. **Before running
`init_skill.py`, confirm the name matches `^[a-z0-9-]+$`, has no leading,
trailing, or doubled hyphens, is at or under 40 characters, and matches the
intended directory name exactly.** If it does not, choose a different name
rather than creating a directory that will fail validation later.

The 40-character figure is the source member's stated convention; it is not
verified against any runtime limit, and the bundled validator does not enforce
it. Treat it as the target, not as a measured constraint.

### C3 — Validation depth: `quick_validate.py` vs skill-testing

`quick_validate.py` performs five checks. `skill-testing`'s `skill_validator.py`
checks frontmatter schema, required sections, README presence and length, script
syntax, argparse, main guards, stdlib-only imports, and tier thresholds. An
author who treats the five-check pass as "the skill is valid" will ship skills
that fail the deeper gate.

*Resolution: sequence, never substitute.* **`quick_validate.py` is the author's
fast inner loop during editing; `skill-testing` is the pre-ship gate.** Run the
fast check repeatedly while writing; run the full pipeline before publishing or
promoting.

### C4 — Extraction vs authoring

`skill-creation` extracts a *proven pattern or debugging discovery* from
auto-memory or an inline description, with dry-run preview. This skill authors
*to a spec or a set of examples*, from scratch, against the standard anatomy.

*Resolution: split by where the knowledge comes from.* **The knowledge already
exists as a lived pattern that just worked → `skill-creation`. The skill is being
designed to a spec or a set of examples → this skill.** "Save this thing that
just worked" routes out; "build a skill that does X" routes in.

`skill-collection` C4 states the same split but names its own Mode C as the
authoring destination, because Mode C is its condensed in-context view of the
procedure documented in full here. There is no disagreement: the extraction
boundary is identical in both, and the depth split between Mode C and this skill
is governed by [C1](#c1--who-owns-authoring-this-skill-or-skill-collection-mode-c).

### C5 — Frontmatter schema: `name`/`description`, or the legacy capitalised fields

`quick_validate.py` requires lowercase `name` and `description` and nothing else.
`skill-testing`'s `skill_validator.py` requires capitalised
`Name, Tier, Category, Dependencies, Author, Version`, plus required Markdown
sections and a README. A skill authored to this skill's convention can fail that
validator, and the reverse.

*Resolution: adopted unchanged from `skill-testing` Rule 3, so the three skills
never disagree.* **Author in the modern lowercase schema (`name`, `description`)
as primary. If the skill will be scored by `skill_validator.py`, add the legacy
fields alongside the lowercase ones, and treat `frontmatter_complete` as
advisory rather than blocking for merged-format skills.** Both are conditionally
correct; the schema follows the spec the skill was authored against.

### C6 — Writing voice

The source member requires an imperative body and a third-person description.
Sibling skills use directive `USE FOR / DO NOT USE FOR` phrasing in their
frontmatter.

*Resolution: both, in their own slots.* **Bodies are imperative and third-person;
the frontmatter `description` may carry directive USE FOR / DO NOT USE FOR
scoping — those directives are third-person scoping, not second-person address,
so the two rules coexist.** Never address the reader as "you" in either place.

### C7 — License attribution

`skill-collection`'s metadata describes this member's license as "MIT-style".
The source `LICENSE.txt` is **Apache License 2.0** (verified by reading the file
header). Corrected here to `Apache-2.0`; `skill-collection`'s metadata is
inaccurate on this one point and should not be relied on for licensing.

---

## Step-by-step procedure (end-to-end authoring)

Run in order. Skip a step only with a stated reason.

1. **Gather examples.** Collect real usage examples and the wording a user would
   say to trigger the skill (Mode A, Step 1). Record the trigger phrases — they
   are the input to the description.
2. **Name the skill.** Confirm the name passes the C2 gate before any file is
   created.
3. **Plan the resources.** For each example, classify the recurring cost as
   code, boilerplate output, or re-discovered knowledge (Mode A, Step 2).
4. **Select the structure.** Choose a pattern from Mode B, or a stated mixture.
5. **Initialize.** `scripts/init_skill.py <name> --path <dir>`. Skip only if the
   skill exists and the task is a rewrite (Mode D).
6. **Edit.** Build the reusable resources first, then write `SKILL.md` answering
   the three Step 4 questions, in imperative voice. Replace every TODO. Delete
   every unused example file.
7. **Pre-ship self-review.** The checklist below.
8. **Validate.** `scripts/quick_validate.py <dir>` as the fast pass; the full
   `skill-testing` pipeline before publishing.
9. **Package.** `scripts/package_skill.py <dir> [outdir]` when a distributable
   zip is wanted.
10. **Report.** In the output format below.
11. **Iterate after real use** (Mode A, Step 6) — failures observed in use are
    the only reliable input to the next revision.

### Step 7 — Pre-ship self-review

Every item is a specific, observed failure mode. All must pass before packaging.

- [ ] `SKILL.md` has valid YAML frontmatter with `name` and `description`.
- [ ] `name` is hyphen-case, no leading/trailing/doubled hyphens, at or under 40
      characters, and matches the directory name exactly.
- [ ] No `[TODO:` text remains anywhere, including in the description.
- [ ] No angle brackets in the description (`quick_validate.py` rejects these).
- [ ] The description names a capability *and* trigger conditions, in third
      person, and carries a scope fence against its nearest sibling.
- [ ] The body is imperative/infinitive — no second-person address.
- [ ] Every bundled script, reference, and asset is actually referenced from
      `SKILL.md`, with how to invoke it.
- [ ] No example or placeholder file survives from the template — no
      `scripts/example.py`, `references/api_reference.md`,
      `assets/example_asset.txt`.
- [ ] No information appears in both `SKILL.md` and a `references/` file.
- [ ] No hardcoded project-specific paths, URLs, or credentials.
- [ ] Code examples are complete and copy-pasteable, not fragments.
- [ ] The skill still makes sense read cold, without the originating context.

For skills that ship code, add a self-audit pass before publishing: run the
`skill-security-audit` triage against your own skill, and do not ship what you
would refuse to install. Reject on sight in your own code as in anyone else's:
`os.system`, `eval`, `subprocess(..., shell=True)`, base64 payloads, unpinned
runtime installs, network exfiltration of env or keys, hidden files, binaries,
symlinks — and prompt-injection instructions aimed at overriding standing
instructions.

---

## Output format

```text
Skill authored: <skill-name>

Files:
  SKILL.md          (<n> lines, <n> words — body under ~5k words: yes/no)
  scripts/          (<n> files: <names>)
  references/       (<n> files: <names>)
  assets/           (<n> files: <names>)

Structure pattern: <workflow | task | reference | capabilities | mixed: …>
Description:       <capability + triggers present: yes/no> <scope fence: yes/no>
Self-review:       <n>/<12> checks pass — failures listed
Validation:        <PASS/FAIL — quick_validate.py message>
Deep validation:   <PASS/FAIL/“not run” — skill-testing result>
Package:           <path to zip, or "not packaged">

Iteration notes:   <observed struggles to address in the next revision, or "none yet">
```

---

## Confidence & unverified claims

**High confidence.** The anatomy, the three-level progressive-disclosure model,
the naming rules, and the six-step process are internally coherent and
self-contained, with the three bundled scripts present and readable. The
resource-kind table and the avoid-duplication rule are operationally executable
as written. Every conflict resolution C1–C7 was checked against the named sibling
or against the script source, and the two that were testable were exercised:

- **C2 was verified by execution** — `init_skill.py` created a directory named
  `bad name` and accepted a 50-character name, both of which the documented rule
  forbids; `quick_validate.py` passed the 50-character name.
- **C7 was verified by reading** `/root/.claude/skills/skill-creator/LICENSE.txt`,
  whose header is the Apache License, Version 2.0.
- The bundled scripts are **byte-identical** (md5-verified) to
  `/root/skills_merged/skill-collection/scripts/`, so no version divergence
  exists between the two homes of the same artifacts.

**Medium confidence.** The sibling boundaries (C1, C3, C4, C5) are inferred from
reading the merged siblings' own stated boundaries, which are internally
consistent with each other. C5 reproduces `skill-testing` Rule 3 deliberately, so
the two skills cannot contradict each other; whether a given runtime's
`skill_validator.py` actually treats `frontmatter_complete` as advisory was not
exercised here.

**Low confidence / unverified — do not assert as fact.**

- **The 40-character name limit** is the source member's own stated convention,
  appearing only in `init_skill.py`'s usage text. It is not enforced by any
  bundled script, and no runtime limit was measured. Treat as a target.
- **The ~5k-word body budget and the >10k-word reference threshold** are the
  source member's heuristics, not measured context limits. They are sound
  guidance and are presented as guidelines, not constraints.
- **The four structure patterns** and their attributed examples (document, file-
  format, brand, and product skills) are the source member's claims about skills
  not present in this tree; the patterns themselves are sound, but the named
  example skills were not located or inspected here.
- **The worked examples** in Mode A Step 2 (`pdf-editor`, `frontend-webapp-
  builder`, `big-query`) are illustrative from the source member; none of these
  skills exists in this tree and none was verified.
- **The description word band (40–120 words)** in `references/trigger_craft.md`
  is craft guidance derived from the source member's "~100 words" metadata
  figure, not a measured selection optimum.

Where a low-confidence item is load-bearing, the text above says so and gives the
operational fallback (manual name gate in C2, the full validation pipeline in C3,
the self-review checklist in Step 7) rather than asserting the claim.
