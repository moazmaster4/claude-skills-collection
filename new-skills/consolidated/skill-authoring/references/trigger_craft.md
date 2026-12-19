# Description & Trigger Craft

Deep material on the two frontmatter fields that decide whether a skill is ever
selected. Load this when a skill is technically correct but never fires, or when
a description needs to be written or rewritten. SKILL.md carries the rule; this
file carries the rewrites.

## Why these two fields carry the whole load

Selection happens on metadata alone. The reader at decision time sees the skill
name and the description, and nothing else — not the carefully written body, not
the bundled scripts, not the examples. A skill whose body is excellent and whose
description is vague is functionally identical to a skill that does not exist.

Two consequences:

1. Time spent on the body before the description is settled is at risk.
2. The description is the *only* place to encode the trigger conditions.

## Anatomy of a selecting description

A description that selects well has four parts, in this order. Not all are always
needed, but each omission narrows the skill's reach.

| Part | Purpose | Example fragment |
|------|---------|------------------|
| **Capability** | What the skill does, stated as a capability not a file | "Validate, test, and score the quality of Claude Code skills" |
| **Trigger conditions** | The specific scenarios that should fire it | "Use when checking a skill's directory structure and SKILL.md/README against a spec" |
| **Artifact or output** | What the user gets back | "Ships four stdlib-only CLI tools plus a 53-test unit suite" |
| **Scope fence** | What it is *not* for, if it is easily confused with a sibling | "Do not use this to test ordinary application code" |

The capability and trigger conditions are mandatory. The artifact and the scope
fence are added whenever confusion with a sibling is plausible — which, in a
large skill tree, is usually.

## Trigger phrase design

Trigger conditions are matched against the user's *actual wording*, not against
the task's true nature. Write the conditions in the vocabulary the user will
speak, which is often less precise than the skill's own terminology.

Two vocabularies to collect, deliberately:

- **Symptom vocabulary** — the words used when the problem is felt but not
  diagnosed: "it's slow", "the build breaks", "this keeps happening".
- **Request vocabulary** — the words used when the fix is being asked for:
  "audit this", "check before install", "how do I X".

A skill that only indexes its own nouns (the names of its own modes and tools)
misses both. The strongest trigger conditions are built from symptom vocabulary,
because that is what the user says *first*.

For skills that rescue a failure, the single highest-value trigger is the
**searchable failure string** — the literal error message a user would paste.
Include it verbatim in the description or the body. A rescue skill that cannot be
found by its error string is never invoked, no matter how correct its fix.

## Rewrites: vague to selecting

Each rewrite below keeps the capability true and adds the missing parts.

### 1. Missing trigger conditions

```text
BEFORE: Guide for creating effective skills.
AFTER:  Author a well-structured Claude Code skill from scratch. Use when the
        user asks to create, update, or restructure a skill; when bundling
        scripts, references, or assets into a skill package; or when a skill's
        description needs to actually trigger.
```

The "before" form describes a topic. The "after" form names the acts that should
fire it.

### 2. Capability stated as a noun, not an act

```text
BEFORE: Skill management functionality for PDF documents.
AFTER:  Merge, split, and extract text from PDF files. Use when the user wants
        to combine PDFs, pull pages out of a PDF, or read text out of a PDF
        form.
```

"Functionality" indexes nothing a user would say.

### 3. No scope fence against a near-duplicate sibling

```text
BEFORE: Turn a proven pattern into a standalone skill.
AFTER:  Turn a proven pattern or debugging discovery into a standalone, portable
        skill. Use when the user says "save this as a skill" or a fix repeats
        across projects. This is extraction of lived knowledge — for authoring
        a skill to a new spec from examples, use skill-authoring instead.
```

The fence costs six words and removes the most common routing failure.

### 4. Trigger conditions in the skill's jargon instead of the user's

```text
BEFORE: Invoke when the progressive-disclosure budget exceeds the reference
        threshold.
AFTER:  Use when a skill's SKILL.md has grown too long, or when the same
        reference material is being restated in two places.
```

## Anti-patterns

Patterns that produce a skill which exists on disk and never fires.

- **The topic sentence.** A description that names a domain ("Database design
  guidance") without naming an act. Nothing in a user request maps to it.
- **The second-person address.** "Use this skill when you want to..." Addressing
  the reader breaks the third-person convention the metadata layer expects. See
  Conflict resolution C6.
- **Angle brackets in the description.** `<placeholder>`-style text in a shipped
  description. `quick_validate.py` rejects this outright; it is a sign the
  template was never finished.
- **Scope creep in the description.** One description listing five unrelated
  capabilities. Each added capability dilutes the match on the others. Split the
  skill instead.
- **The unwritten trigger.** A body that opens with "This skill helps with..." and
  never states when to use it. The body is loaded only *after* selection, so it
  cannot repair a missing trigger.
- **The finished TODO.** A shipped description still reading
  `[TODO: Complete and informative explanation...]`. Generated by `init_skill.py`
  and never replaced. Check for this explicitly before packaging.

## Verifying a description before shipping

Three checks, in increasing cost.

1. **Read the description alone.** Cover the body. From the description only,
   could you say what the skill does and when to use it? If not, rewrite.
2. **Speak the trigger conditions aloud as a user request.** "Audit this skill"
   is something a user types. "Perform a multi-dimensional quality assessment" is
   not.
3. **Test against a sibling.** Show the description next to the nearest
   competing skill's description and ask which one a given request selects. If
   both plausibly match, neither has a scope fence.

## Word budget

Description length is a trade, not a rule: longer descriptions carry more trigger
conditions and more dilution. The practical band is roughly 40–120 words. Below
40, trigger conditions are usually missing; above 120, the description starts
collecting capabilities that should be their own skill.
