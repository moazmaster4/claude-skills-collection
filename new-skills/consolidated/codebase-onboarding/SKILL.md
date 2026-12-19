---
name: codebase-onboarding
description: "Onboard anyone onto an unfamiliar codebase. Two modes: generate a CodeTour .tour file (persona-targeted, line-anchored interactive walkthrough for VS Code) or an onboarding document (README/ONBOARDING.md packet for new hires and contractors). Trigger for: onboard me to this repo, create a code tour, onboarding tour, architecture tour, explain how X works, vibe check, RCA tour, contributor guide, new joiner docs, handoff documentation, PR review tour, security walkthrough, or any structured explanation of a codebase."
version: 3.0.0
metadata:
  category: engineering
  domain: documentation / developer-experience
  merged_from:
    - code-tour
    - codebase-onboarding
  license: mixed (code-tour MIT)
---

# Codebase Onboarding

Explain a codebase to someone who doesn't know it yet, as a **narrative** — a story told to a
specific person about what matters, why it matters, and what to do next.

This skill produces two genuinely different artifacts. They are **modes**, not alternatives to be
merged into one: an interactive in-editor tour, and a static documentation packet.

## When to Use

- Onboarding a new team member, junior hire, or contractor
- A developer just cloned the repo and wants the shape of it ("vibe check", "quick tour")
- Rebuilding stale project docs after a large refactor
- Preparing internal handoff or handover documentation
- A standardized onboarding packet for a service or team
- Structured explanations with a goal: "explain how X works", "why did X break", "tour this PR",
  "security walkthrough", "architecture tour"
- Any request for a code walkthrough that should link to real files and line numbers

## Mode Selection — decide first, before exploring

The request's **artifact** determines the mode. If the user did not name one, infer it.

| Signal in the request | Mode |
|---|---|
| "tour", "walk me through", "vibe check", "explain how X works", "RCA tour", "tour this PR", "show me" | **A — Tour** |
| "onboarding doc", "README", "handoff documentation", "packet", "wiki page", "for the new hire to read", "put it in Notion/Confluence" | **B — Doc** |
| Persona named as a *task* (reviewer, investigator, refactorer, bug fixer) | **A — Tour** |
| Audience named as a *role to hand off to* (new hire, junior, contractor, team) | **B — Doc** (default) or A if they said "tour" |
| Nothing specified | **A — Tour**, new-joiner persona, standard depth |

Explicit rule: **A when the user will consume it inside the editor; B when it must survive outside
the editor** (onboarding reading, wiki export, sign-off, archival). When still ambiguous after one
message, default to A and say so in one line — do not ask a clarifying question, per the evals'
expectation that intent is inferred silently.

## Shared Step 0 — gather facts (both modes)

Before writing anything, explore the codebase. Do this in parallel: list the root directory, read
the README, check config files. Then identify language(s), framework(s), and project purpose; map
folder structure 1–2 levels deep; find entry points.

Use the bundled analyzer to get verifiable structural facts fast (stdlib-only Python, no
dependencies):

```bash
python3 scripts/codebase_analyzer.py /path/to/repo            # human-readable
python3 scripts/codebase_analyzer.py /path/to/repo --json      # machine-readable
python3 scripts/codebase_analyzer.py /path/to/repo --max-depth 3
```

It reports file count, detected languages, key config files, top extensions, the 20 largest files,
and a depth-limited directory tree. Use its output to ground every path and structure claim.

**Scope of the analyzer, and its hard limit:** it is a *fact-gathering* aid. It detects files,
extensions, and configs. It does **not** execute the build, run tests, or validate that setup
commands work. Structural facts from it are high-confidence; anything about runtime behavior,
dependencies resolving, or `pnpm dev` starting cleanly is still unverified and must be marked as
such or actually executed. Never let analyzer output masquerade as "I verified the setup works."

**Small-repo rule (both modes):** if the repo has fewer than 5 source files, produce the minimum
artifact — a quick-depth tour, or a one-page doc — regardless of persona or audience. There is not
enough to warrant a full treatment.

---

## MODE A — Tour

Create a **CodeTour** `.tour` file: a persona-targeted, step-by-step walkthrough that links
directly to files and line numbers, played inside VS Code with the CodeTour extension.

**Write only `.tour` JSON files. Never modify source code.** Tours are saved to `.tours/`.

### A.1 Infer persona, depth, and focus

One message should be enough. Infer silently.

| User says | Persona | Depth |
|---|---|---|
| "tour for this PR" | pr-reviewer | standard |
| "why did X break" / "RCA" | rca-investigator | standard |
| "onboarding" / "new joiner" | new-joiner | standard |
| "quick tour" / "vibe check" | vibecoder | quick |
| "architecture" | architect | deep |
| "security" / "auth review" | security-reviewer | standard |
| (no qualifier) | new-joiner | standard |

Full persona table (goal + must cover):

| Persona | Goal | Must cover |
|---|---|---|
| Vibecoder | Get the vibe fast | Entry point, main modules. Max 8 steps. |
| New joiner | Structured ramp-up | Directories, setup, business context |
| Bug fixer | Root cause fast | Trigger -> fault points -> tests |
| RCA investigator | Why did it fail | Causality chain, observability anchors |
| Feature explainer | End-to-end | UI -> API -> backend -> storage |
| PR reviewer | Review correctly | Change story, invariants, risky areas |
| Architect | Shape and rationale | Boundaries, tradeoffs, extension points |
| Security reviewer | Trust boundaries | Auth flow, validation, secret handling |
| Refactorer | Safe restructuring | Seams, hidden deps, extraction order |
| External contributor | Contribute safely | Safe areas, conventions, landmines |

When intent is ambiguous, default to **new-joiner** at **standard** depth — the most generally
useful.

### A.2 Read the actual files

**Every file path and line number must be verified.** A tour pointing to the wrong line is worse
than no tour. For volatile files where a line number will rot, use the `pattern` step type instead
of a hard line number.

### A.3 Write the tour

Save to `.tours/<persona>-<focus>.tour`.

```json
{
  "title": "Descriptive Title — Persona / Goal",
  "description": "Who this is for and what they'll understand after.",
  "steps": []
}
```

Step types:

| Type | When to use | Example |
|---|---|---|
| **Content** | Intro/closing only (max 2) | `{ "title": "Welcome", "description": "..." }` |
| **Directory** | Orient to a module | `{ "directory": "src/services", "title": "..." }` |
| **File + line** | The workhorse | `{ "file": "src/auth.ts", "line": 42, "title": "..." }` |
| **Selection** | Highlight a code block | `{ "file": "...", "selection": {...}, "title": "..." }` |
| **Pattern** | Regex match (volatile files) | `{ "file": "...", "pattern": "class App", "title": "..." }` |
| **URI** | Link to PR, issue, doc | `{ "uri": "https://...", "title": "..." }` |

Step counts by depth:

| Depth | Steps | Use for |
|---|---|---|
| Quick | 5–8 | Vibecoder, fast exploration |
| Standard | 9–13 | Most personas |
| Deep | 14–18 | Architect, RCA |

### A.4 Writing descriptions — the SMIG formula

- **S — Situation**: what is the reader looking at?
- **M — Mechanism**: how does this code work?
- **I — Implication**: why does this matter for this persona?
- **G — Gotcha**: what would a smart person get wrong?

### A.5 Narrative arc

1. **Orientation** — a `file` or `directory` step. Never a content-only first step: it renders blank
   in VS Code.
2. **High-level map** — 1–3 directory steps showing major modules.
3. **Core path** — file/line steps, the heart of the tour.
4. **Closing** — what the reader can now *do*, plus suggested follow-ups.

### A.6 Validate before finishing

- [ ] Every `file` path is relative to repo root (no leading `/` or `./`)
- [ ] Every `file` confirmed to exist
- [ ] Every `line` verified by reading the file
- [ ] First step has a `file` or `directory` anchor
- [ ] At most 2 content-only steps
- [ ] `nextTour` matches another tour's `title` exactly, if set

### A.7 Tour anti-patterns

| Anti-pattern | Fix |
|---|---|
| **File listing** — "this file contains the models" | Tell a story. Each step depends on the previous. |
| **Generic descriptions** | Name the specific pattern unique to this codebase. |
| **Line number guessing** | Never write a line you didn't verify by reading. |
| **Too many steps** for quick depth | Actually cut steps. |
| **Hallucinated files** | If it doesn't exist, skip the step. |
| **Recap closing** — "we covered X, Y, Z" | Tell the reader what they can now *do*. |
| **Content-only first step** | Anchor step 1 to a file or directory. |

---

## MODE B — Doc

Generate an onboarding **document** — a persisted, self-contained markdown packet (README,
`ONBOARDING.md`, or a `docs/` page) for engineers, tech leads, and contractors. Optimized for fast
fact-gathering and repeatable outputs.

**Write only documentation files** (root markdown, `docs/`, wiki pages). Do not edit source or
logic files — that is the same "never modify source" discipline as Mode A, scoped to docs.

### B.1 Recommended workflow

1. Run the analyzer (`scripts/codebase_analyzer.py`) against the target repository.
2. Capture key signals: file counts, detected languages, config files, top-level structure.
3. Fill the onboarding template in `references/onboarding-template.md`.
4. Tailor depth by audience (below).

### B.2 Audience framing

| Audience | Emphasize | De-emphasize |
|---|---|---|
| **Junior** | Setup + guardrails; follow tests as executable examples | Architectural deep-dives |
| **Senior** | Architecture, "why" behind decisions, operational and scaling concerns, ADRs | Step-by-step setup hand-holding |
| **Contractor** | Scoped ownership, integration boundaries, external wrappers | Broad architectural context |

### B.3 Document sections

Use the full template in `references/onboarding-template.md`. Required spine: What is this →
Quick Start (prerequisites table, setup under ~10 minutes, executable verification checklist) →
Architecture (system overview diagram + tech stack with a *why* column) → Key Files → Common
Developer Tasks → Debugging Guide (common errors, useful queries, log locations) → Contribution
Guidelines → Audience-Specific Notes.

Every setup phase ends with an executable verification checklist ("App loads on localhost",
"Health endpoint returns ok", "Tests pass").

### B.4 Doc pitfalls

- Writing docs without validating setup commands on a clean environment
- Mixing architecture deep-dives into contractor-oriented docs
- Omitting troubleshooting and verification steps
- Letting onboarding docs drift from current repo state

### B.5 Export targets

The doc can be pushed to Notion or Confluence. See `references/output-format-templates.md` for the
API call shapes. Treat those snippets as **pseudocode to adapt, not copy-paste** (see Confidence
section) — the markdown-to-blocks conversion is left to a converter you must actually have
installed.

### B.6 Doc best practices

1. Keep setup instructions executable and time-bounded.
2. Document the "why" for key architectural decisions.
3. Update docs in the same PR as behavior changes.
4. Treat onboarding docs as living operational assets, not one-time deliverables.

---

## Conflict resolutions (explicit decision rules)

The two source skills overlap on intent but differ on artifact, audience model, and verification
target. Resolutions:

1. **Tour vs doc, one artifact.** Never blend: a `.tour` file that contains a full README, or a
   markdown doc that is really a step list. Rule: pick by the mode-selection table; if the user
   wants both, produce two files and cross-reference the doc from the tour's closing step.
2. **Two audience models, both kept.** Mode A uses *task-oriented personas* (10: RCA, PR reviewer,
   refactorer...); Mode B uses *seniority-oriented audiences* (3: junior / senior / contractor).
   They are not contradictory — they slice the audience differently because the artifact demands
   it. Do not force one vocabulary onto both modes. Mapping for the overlap: "new joiner" (A) ≈
   "junior" (B) for ramp-up purposes; "architect" (A) ≈ "senior" (B) for rationale and tradeoffs.
3. **Verification target differs — verify the right thing.** Mode A verifies **line numbers and
   file existence** by reading. Mode B verifies **setup commands** by executing them on a clean
   environment. Applying A's check to B (or vice versa) produces a doc with verified paths and
   unverified setup, or a tour with runnable commands and wrong line numbers. Both failures ship
   confidently broken work.
4. **"Never modify source" is scoped per mode.** Mode A touches only `.tours/`. Mode B touches
   only documentation files. Neither edits source or logic. There is no conflict once the scope is
   stated; the original skills stated it differently because they had different write targets.
5. **Small-repo rule extends to both modes.** The rule came from Mode A; it is equally correct for
   Mode B (a 4-file repo does not need an ONBOARDING.md with a prerequisites table).

## Step-by-step procedure (both modes)

1. Decide the mode from the mode-selection table. State it in one line.
2. Explore the repo in parallel: root listing, README, configs. Identify languages, frameworks,
   purpose, entry points.
3. Run `scripts/codebase_analyzer.py` (optional in Mode A, recommended in Mode B) to ground
   structural facts.
4. Infer persona/depth (Mode A) or audience (Mode B) silently from the request.
5. Read the actual files you intend to reference — every one of them.
6. Produce the artifact:
   - Mode A → `.tours/<persona>-<focus>.tour`, following the narrative arc and step counts.
   - Mode B → markdown packet from `references/onboarding-template.md`, tailored by audience.
7. Validate against the mode's checklist (A.6 or B.3's verification checkboxes).
8. Close with what the reader can now *do*, and suggested follow-ups.

## Output format

- **Mode A**: one JSON file at `.tours/<persona>-<focus>.tour`, relative paths, verified lines,
  at most 2 content-only steps, first step anchored to a file or directory.
- **Mode B**: one markdown file (`README.md` section, `ONBOARDING.md`, or `docs/onboarding.md`)
  following the template spine, with executable verification checks after each setup phase.

## Confidence & unverified claims

- **High.** The workflow, persona/depth tables, SMIG formula, step counts, narrative arc,
  anti-patterns, validation checklist, and doc template spine are internally coherent, mutually
  consistent, and operationally executable. The analyzer script is stdlib-only and was
  smoke-tested (valid directory → report; non-existent path → clean exit 1 with a message).
- **Medium.** The CodeTour `.tour` field set (`title`, `description`, `steps[]`, `file`, `line`,
  `directory`, `pattern`, `selection`, `uri`, `nextTour`) is corroborated by the CodeTour schema
  but was **not live-verified** — the web search service returned no links this session. Before
  shipping a tour to a team, open one `.tour` in VS Code with the CodeTour extension installed and
  confirm the fields render. Step `description` fields support Markdown; keep markup light.
- **Low.** The `$schema: "https://aka.ms/codetour-schema"` shortlink and the
  `github.com/microsoft/codetour` repo URL were carried from the source skill and are unverified;
  the extension is also distributed as `vsls-contrib.codetour` on the VS Code marketplace and lives
  under `microsoft/vsls-contrib`. Omit the `$schema` line if it does not resolve for you.
- **Low.** The Notion and Confluence snippets in `references/output-format-templates.md` are
  unverified: the Notion one references `@notionhq/client` (an npm dependency the user must
  install) and its "use notion-to-md" note describes a converter direction that does not match the
  call it annotates. Treat as pseudocode and rewrite against your actual client and converter.
- **Dropped.** The source skill's cross-references used fictional `engineering/`-prefixed paths
  (`engineering/pr-review-expert`). Sibling skills in this environment live directly under the
  skills root, so the paths were removed rather than propagated. The unverified
  `coder/code-server` example-tour URL was dropped for the same reason.

## References

- Bundled: `scripts/codebase_analyzer.py`, `references/onboarding-template.md`,
  `references/output-format-templates.md` — all self-contained, no reliance on old member files.
- CodeTour extension (VS Code marketplace, `vsls-contrib.codetour`) — the player for Mode A output.
