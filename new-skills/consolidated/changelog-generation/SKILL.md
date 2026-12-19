---
name: changelog-generation
description: >-
  Generate release notes and changelogs from Conventional Commits, and lint
  commit messages against the Conventional Commits spec. Use when the user
  asks to generate a changelog, write release notes, produce a CHANGELOG.md
  entry, create release notes for a tag, figure out the semantic version bump
  from commit history, infer major/minor/patch from commits, lint commit
  messages, enforce conventional commits in CI, block bad commit messages in a
  PR check, generate per-package changelogs in a monorepo, or convert git
  history into user-facing notes. Outputs Keep a Changelog-style markdown or
  machine-readable JSON, plus a strict commit linter.
version: 2.0.0
metadata:
  family: changelog-generation
  domain: engineering
  category: release management / documentation
  tier: powerful
  source_members:
    - changelog-generator
  bundled_assets:
    - scripts/generate_changelog.py
    - scripts/commit_linter.py
    - references/changelog-formatting-guide.md
    - references/ci-integration.md
    - references/monorepo-strategy.md
  language: python3 (stdlib only)
  conventions: conventional commits, keep a changelog, semver
---

# Changelog Generation

Produce consistent, auditable release notes from Conventional Commits. The
pipeline is deliberately split into three independent stages — commit parsing,
semantic-bump inference, and changelog rendering — so a team can automate
releases without losing editorial control.

Two stdlib-only scripts do the work (no `pip install` needed):

- `scripts/generate_changelog.py` — parse commits, infer the semver bump,
  render markdown or JSON, optionally prepend into `CHANGELOG.md`.
- `scripts/commit_linter.py` — validate commit subjects against Conventional
  Commits; exits non-zero under `--strict`.

## When to use

- Before publishing a release tag
- In CI to auto-generate release notes
- In PR checks to block malformed commit messages
- In monorepos where package changelogs need scope-based filtering
- Whenever raw git history must become user-facing notes

## When NOT to use

- **Writing the release notes by hand for a curated, marketing-style
  announcement** — the generator emits factual, commit-derived bullets; it
  will not write a narrative or a customer-marketing voice. Generate the draft,
  then edit.
- **Projects not using Conventional Commits** — the parser silently ignores
  non-conventional subjects, so the output will be empty or misleadingly
  partial. Adopt the convention (and the linter) first, or do not use this.
- **Changelog from PR titles rather than commits** — the scripts read commit
  subjects from git or a file. If your source of truth is PR titles, extract
  them into a text file and pass `--input`; do not pretend commits are the
  source.

## Modes

### Mode 1 — Generate (source: changelog-generator)

Produce a changelog entry. Input sources, in priority order:
`--input` file (one subject per line) → stdin → git range
(`--from-tag`/`--to-tag` or `--from-ref`/`--to-ref`).

```bash
# From a git tag range
python3 scripts/generate_changelog.py \
  --from-tag v1.3.0 --to-tag v1.4.0 --next-version v1.4.0 --format markdown

# From a ref range
python3 scripts/generate_changelog.py \
  --from-ref v1.3.0 --to-ref HEAD --next-version v1.4.0

# From stdin
git log v1.3.0..v1.4.0 --pretty=format:'%s' | \
  python3 scripts/generate_changelog.py --next-version v1.4.0

# From a file, as JSON (for CI consumption)
python3 scripts/generate_changelog.py --input commits.txt --next-version v1.4.0 --format json

# Prepend straight into CHANGELOG.md
python3 scripts/generate_changelog.py \
  --from-tag v1.3.0 --to-tag HEAD --next-version v1.4.0 --write CHANGELOG.md
```

The generated markdown ends with a machine-readable hint comment,
`<!-- recommended-semver-bump: major|minor|patch -->`. In JSON mode the bump is
a plain field.

### Mode 2 — Lint (source: changelog-generator)

Validate commit subjects before merge.

```bash
# On a PR's commit range, blocking on violations
python3 scripts/commit_linter.py --from-ref origin/main --to-ref HEAD --strict --format text

# From a file or stdin
python3 scripts/commit_linter.py --input commits.txt --strict
cat commits.txt | python3 scripts/commit_linter.py --format json
```

Without `--strict` the linter reports violations but exits 0; with `--strict`
any violation exits 1. Other exit codes: `2` for a usage/input error. A subject
is valid iff it matches `<type>(<scope>)?: <summary>` with a summary of 1–120
characters and a lowercase-alphanumeric scope.

### Mode 3 — Release governance (source: changelog-generator)

The recommended end-to-end flow for a predictable release:

1. Lint the commit history for the target range (Mode 2).
2. Generate the changelog draft (Mode 1).
3. Manually adjust wording for customer clarity.
4. Validate the recommended semver bump against your intent.
5. Tag the release only after the changelog is approved.

### Mode 4 — Monorepo (source: changelog-generator)

Choose a changelog layout, then use commit scopes to filter:

| Strategy | When | Tradeoff |
|---|---|---|
| Single root changelog | Product-wide releases, small teams | Simple, loses package-level detail |
| Per-package changelogs | Independent versioning, large teams | Clear ownership, harder to see the whole |
| Hybrid (root summary + package detail) | Both of the above | Best of both, more maintenance |

```bash
# Changelog for the 'payments' package only
git log v1.3.0..HEAD --pretty=format:'%s' | grep '^[a-z]*\(payments\)' | \
  python3 scripts/generate_changelog.py --next-version v1.4.0 --format markdown
```

Rules: scope must match a package/directory name exactly; unscoped commits go
to the root changelog only; multi-package changes get separate scoped commits,
not one mega-commit; the root changelog aggregates breaking changes from all
packages. Full strategy in `references/monorepo-strategy.md`.

## Conventional Commit rules

Supported types:

| Type | Renders to section |
|---|---|
| `feat` | Added |
| `fix` | Fixed |
| `perf`, `refactor` | Changed |
| `security` | Security |
| `deprecated` | Deprecated |
| `remove` | Removed |
| `docs`, `test`, `build`, `ci`, `chore` | **no section — parsed, then dropped** |

Breaking changes: `type(scope)!: summary`, or a `BREAKING CHANGE:` footer (see
R1 — the footer path is broken in the shipped script).

SemVer mapping: breaking → `major`; non-breaking `feat` → `minor`; everything
else → `patch`.

## Section ordering

The rendered order is **Security, Added, Changed, Deprecated, Removed, Fixed**,
with a leading `### Breaking` block when breaking changes exist. Empty sections
are omitted.

> Deviation note: this is **not** the canonical Keep a Changelog order, which
> puts Security last (`Added, Changed, Deprecated, Removed, Fixed, Security`).
> The member deliberately promotes Security to the top so that security fixes
> are the first thing a reader sees in a release note. That is a defensible
> editorial choice, and it is kept — but if your tooling or compliance process
> expects strict Keep a Changelog output, say so and reorder.

## Conflict resolutions (decision rules)

Defects and contradictions found in the member, resolved explicitly. R1 and R2
were confirmed by running the shipped scripts.

### R1 — `BREAKING CHANGE:` footer detection is dead code (confirmed bug)

The documentation lists two ways to mark a breaking change: the `!` subject
marker and a `BREAKING CHANGE:` footer. **Only the `!` marker works.** Verified
by execution:

- The generator reads one subject per line and skips any line that does not
  match the `<type>...: <summary>` regex. A `BREAKING CHANGE:` footer sits on
  its own line, never matches, and is discarded — the breaking check
  (`"BREAKING CHANGE" in line`) only ever runs on lines that *already* matched
  the type regex, which a footer line cannot be.
- With `git log --pretty=format:%s` only subjects are read at all, so a footer
  in the commit body never reaches the parser. Switching to `%B` does not help,
  because the line still fails the type regex (verified).

**Resolution:** treat `type(scope)!:` as the only reliable breaking marker.
Mention `BREAKING CHANGE:` footers as *supported by the spec, not by this
toolchain*. If footer-style detection matters, the fix is in
`scripts/generate_changelog.py`: parse multi-line commit bodies and treat a
`BREAKING CHANGE:` line as a modifier on the preceding matched subject rather
than as a subject of its own. That is a code change to the copied script, and
it is optional — the `!` marker covers the same need with less machinery.
**Confidence: high** (reproduced with both `%s` and `%B` input).

### R2 — Breaking changes are duplicated across sections (confirmed bug)

The member's own "Output Quality Checks" promise that "duplicate bullets across
sections are removed." The shipped script does not do this: a `feat!` commit is
both breaking (→ `### Breaking`) and a `feat` (→ `### Added`), so it appears
twice. Verified by execution — `feat!: rename config field` rendered into both
sections in the same run.

**Resolution:** keep both renderings as a decision rule rather than silently
picking one, because they serve different readers:

- **Use the current behavior** (breaking bullet + section bullet) when the
  `### Breaking` block is a *summary index* at the top and the section bullet
  is the full detail. Readers scanning for migration risk go to the top;
  readers of the full notes find it in context. Acceptable, arguably desirable.
- **Deduplicate** when the two bullets are word-for-word identical, which is
  the common case and what makes it look like a bug. In that case drop the
  section copy and keep the breaking entry, or replace the section bullet with
  a pointer.

If you want the quality check to hold as written, dedupe in
`build_entry()`: when a commit is both breaking and section-mapped, emit it in
`### Breaking` only. **Confidence: high** (reproduced).

### R3 — `docs`/`test`/`build`/`ci`/`chore` are silently dropped

These types parse successfully (the linter accepts them) but have no entry in
the section map, so they vanish from the generated changelog without a trace.
This is **intentional** and matches the member's own pitfall #4, "treating
docs/chore changes as user-facing features" — internal work is not release
news. The problem is only that it is *silent*: a user feeding 200 commits and
getting a 3-bullet changelog cannot tell whether the tool ignored 197 commits
or whether their history is non-conventional.

**Resolution:** keep the drop, and surface it. The linter already reports
total/valid/invalid counts — read them, and if `invalid` is high relative to
`total` the history is not conventional and the output is not trustworthy.
**Confidence: high.**

### R4 — The linter rejects valid `BREAKING CHANGE:` footer lines

Feeding a file that contains a standalone `BREAKING CHANGE: ...` line makes the
linter count it invalid (verified: 6 input lines, 5 valid, the footer flagged).
This is the same root cause as R1 and resolves the same way: the footer is not
a commit subject and should not appear in a subject list. If you generate the
input file from commit *subjects* only, this never occurs.
**Confidence: high.**

### R5 — Script paths differ between the docs and an installed layout

The CI examples invoke
`engineering/changelog-generator/scripts/commit_linter.py`, matching the
source-repo layout, but the README installs the skill to
`~/.claude/skills/changelog-generator`. After installation the paths do not
match, so a copied CI snippet fails.

**Resolution:** reference the scripts by their location relative to *this*
skill directory — `scripts/commit_linter.py` and
`scripts/generate_changelog.py` — and, when wiring CI, copy the scripts into
the repo (e.g. `tools/`) or vendor them, so the pipeline does not depend on a
skill directory outside the repository. A CI job that reads files from
`~/.claude` is fragile across runners. **Confidence: high.**

### R6 — `--write` also writes in JSON mode

In JSON mode the script prints JSON and *additionally* prepends a markdown
entry to the `--write` target. That is useful (machine-readable output for CI
plus a human-readable file) but undocumented and surprising. If you pass
`--write` with `--format json`, expect both behaviors; if you only want JSON,
do not pass `--write`. **Confidence: high.**

## Step-by-step procedure

1. **Confirm the source of truth.** Are the release notes derived from commits
   in a git range, or from an externally prepared list? Decide the input mode
   (`--from-tag`/`--to-tag`, `--from-ref`/`--to-ref`, `--input`, or stdin).
2. **Lint first.** Run `scripts/commit_linter.py --strict` over the same range.
   If the invalid count is material, fix the history or accept that the
   changelog will be incomplete — do not publish a partial changelog and call
   it complete.
3. **Mark breaking changes with the `!` subject marker** (R1). Do not rely on
   `BREAKING CHANGE:` footers.
4. **Generate the draft.**
   `scripts/generate_changelog.py --next-version <v> --format markdown`.
   For a monorepo, filter by scope first (Mode 4).
5. **Review the bump.** Compare `<!-- recommended-semver-bump: ... -->` against
   your intent. The inference is mechanical: one breaking commit means major,
   regardless of everything else. If the bump is wrong for your release
   policy, the *commits* are wrong, not the tool.
6. **Edit for humans.** Each bullet should be one user-visible change, leading
   with impact rather than implementation. Rewrite vague summaries. Add a
   migration note for every breaking change.
7. **Write the file.** Use `--write CHANGELOG.md` to prepend, or apply the
   edited draft manually. Never overwrite historical sections — always prepend.
8. **Tag after approval**, not before.

## Output format

```markdown
## [v1.4.0] - 2026-09-18

### Breaking
- rename config field

### Added
- api: add pagination to list endpoint

### Fixed
- auth: handle expired refresh tokens

<!-- recommended-semver-bump: minor -->
```

Rules (from `references/changelog-formatting-guide.md`):
- One bullet = one user-visible change
- Lead with impact, not implementation detail
- Short and actionable
- Migration note for every breaking change
- Empty sections omitted; scoped commits rendered as `scope: summary`

JSON output mirrors the same structure as an object with `version`,
`release_date`, `sections`, `breaking_changes`, and `bump` fields.

## Common pitfalls

1. Mixing merge-commit messages into release commit parsing (the scripts use
   `--no-merges`, but a hand-built input file can include them)
2. Vague commit summaries that cannot become release notes
3. Failing to include migration guidance for breaking changes
4. Treating `docs`/`chore` changes as user-facing (they are dropped — see R3)
5. Overwriting historical changelog sections instead of prepending
6. Relying on `BREAKING CHANGE:` footers (see R1)
7. Publishing the generated draft without a human editorial pass

## Best practices

1. Keep commits small and intent-driven.
2. Scope commit messages (`feat(api): ...`) in multi-package repos.
3. Enforce the linter in PR pipelines.
4. Review the generated markdown before publishing.
5. Tag releases only after changelog generation succeeds.
6. Keep an `[Unreleased]` section for manual curation when needed.

## CI policy

- Run `commit_linter.py --strict` on all PRs; block merge on violations.
- Auto-generate draft release notes on tag push.
- Require human approval before writing into `CHANGELOG.md` on the main branch.

Ready-to-adapt workflows for GitHub Actions and GitLab CI are in
`references/ci-integration.md`. Copy the scripts into the repo (see R5) rather
than pointing CI at a skill directory.

## Failure handling

- **No valid conventional commits found** — fail early; do not generate
  misleading empty notes. The script raises and exits 2.
- **Invalid git range** — the error names the exact range that failed.
- **Missing write target** — a safe `# Changelog` header is scaffolded first.
- **Ambiguous input** — input priority is `--input` → stdin → git range; if
  none yield lines, exit 2 with an actionable message.

## Confidence & unverified claims

- **High:** the Conventional Commits type set, the SemVer mapping (breaking →
  major, `feat` → minor, else → patch), the section map, and the input
  priority order — all verified by reading and running both scripts.
- **High:** R1, R2, R4 — confirmed by executing the shipped scripts against
  crafted inputs, not inferred from reading.
- **High:** R5 and R6 — direct reading of the control flow.
- **Medium:** the section-ordering deviation from canonical Keep a Changelog
  (see "Section ordering"). The member's choice is internally consistent and
  defensible, but the *claim* that it renders "Keep a Changelog" sections is
  only loosely true.
- **Low:** the monorepo scope-filtering recipe (`grep '^[a-z]*\(payments\)'`)
  works for the common case but is a regex over a formatted git stream; it
  breaks on types or scopes containing uppercase, and it does not handle a
  commit that legitimately belongs to two packages. Verify against your actual
  history before relying on it for a real release.
- **Low:** the "3-5 plugins" style of detail does not apply here, but the same
  caution does: no claim in this skill has been validated against a specific
  Team's real release cadence. The governance flow (Mode 3) is advisory, not an
  audited process.

## Cross-references

- **release-manager** / release workflows — this skill generates the notes; a
  release-management skill owns the tagging, artifact publishing, and rollback
  process around them.
- **ci-cd-pipeline-builder** — for wiring the linter and the draft-generation
  step into a pipeline; the CI snippets in `references/ci-integration.md` are a
  starting point, not a complete pipeline.
