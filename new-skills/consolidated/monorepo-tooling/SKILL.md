---
name: monorepo-tooling
description: >-
  Monorepo build tooling and navigation for JS/TS workspaces — Turborepo, Nx, pnpm
  workspaces, Lerna, and Changesets. Use when the user says "monorepo", "turborepo"
  or "turbo", "Nx workspace", "pnpm workspaces", "lerna", "changesets", "affected
  packages", "build only what changed", "what breaks if I change this package",
  "cross-package impact analysis", "multi-repo to monorepo migration", "publish
  packages from a monorepo", "dependency graph of my packages", or works in a repo
  with apps/* + packages/* where a full rebuild is slow. Covers affected-only
  builds and tests, remote caching, the workspace: protocol, coordinated versioning
  and publishing, history-preserving migration, and workspace-aware CLAUDE.md.
version: 2.0.0
license: Apache-2.0
metadata:
  family: monorepo-tooling
  domain: engineering / build
  supersedes:
    - monorepo-navigator
  bundled_assets:
    - scripts/monorepo_analyzer.py
    - scripts/gen-dep-graph.js
    - references/monorepo-tooling-reference.md
    - references/monorepo-patterns.md
---

# Monorepo Tooling

**Domain:** Monorepo architecture / build systems
**Ecosystem scope:** JS/TS (Turborepo, Nx, pnpm/npm workspaces, Lerna, Changesets).
For Bazel, Gradle/Maven multi-module, Go workspaces, Cargo workspaces, Pants, or
Rush, use MODE 7 (manual scan) — the bundled analyzer does not detect them.

---

## Overview

Navigate, manage, and optimize monorepos: cross-package impact analysis, selective
builds and tests on affected packages only, remote caching, dependency-graph
visualization, history-preserving multi-repo → monorepo migration, and coordinated
versioning/publishing. Includes the workspace-aware Claude Code configuration that
makes an agent productive inside a monorepo without editing the wrong package.

Full command syntax, config templates, and CI manifests live in
`references/monorepo-tooling-reference.md`; layouts and governance rules in
`references/monorepo-patterns.md`.

---

## When to use

Use when:

- Multiple packages or apps share code (UI components, utils, types, API clients).
- Builds are slow because everything rebuilds when anything changes.
- Migrating from multiple repos into a single repo (with history preserved).
- Packages are published to npm and need coordinated versioning.
- Teams work across several packages and need one shared toolchain.
- An agent needs to know which files it is allowed to touch per package.

Skip when:

- Single-app project with no shared packages.
- Repo or team boundaries are fully isolated — polyrepo is genuinely fine.
- Shared code is minimal and copy-paste overhead is acceptable.

Boundary with sibling skills (no overlap, complementary):

- **changelog-generation** — git-derived, scope-filtered changelogs for monorepos.
  That skill owns changelog *text generation*; this skill owns the changeset
  *versioning/publishing* workflow.
- **cicd-pipeline-setup** — generic CI generator; it points at this skill for
  monorepo build-graph splitting, which is exactly the `--filter` recipes here.
- **tech-debt-analysis** — explicitly single-repo; it defers monorepo package
  scoping to this skill.

---

## Tool selection

| Tool | Best for | Key feature |
|---|---|---|
| **Turborepo** | JS/TS monorepos, simple pipeline config | Best-in-class remote caching, minimal config |
| **Nx** | Large enterprises, plugin ecosystem | Project graph, code generation, affected commands |
| **pnpm workspaces** | Workspace protocol, disk efficiency | `workspace:*` for local package refs |
| **Lerna** | npm publishing with single coordinated versioning | Batch publish, conventional commits (legacy — CR-2) |
| **Changesets** | Modern per-package versioning, preferred default | Changelog generation, pre-release channels |

Default recommendation for a new monorepo: **pnpm workspaces + Turborepo +
Changesets**. Reach for Nx when you need code generation, a rich plugin
ecosystem, or non-JS project types in the same graph.

---

## Modes

Seven named modes. Pick by the job, not by the tool.

**MODE 1 — Reconnaissance & impact analysis.** Determine tooling, enumerate
packages, build the internal dependency graph, find blast radius of a change.
Primary tool: `scripts/monorepo_analyzer.py` (stdlib only, no package manager
needed) + `turbo run <task> --filter=...[origin/main] --dry-run`.

**MODE 2 — Greenfield setup.** Choose tools (matrix above), create
`pnpm-workspace.yaml` (heredoc, never `echo`), add shared base configs at root,
add Turborepo with the `tasks` key, add Changesets.

**MODE 3 — Multi-repo → monorepo migration.** History-preserving via
`git filter-repo --to-subdirectory-filter` + `--allow-unrelated-histories` merge.
Requires a fresh clone of each source repo and `git-filter-repo` installed. Ends
with a deliberate full validation build.

**MODE 4 — CI: affected-only pipelines.** `--filter=...[origin/main]` on every
PR job plus `fetch-depth: 0`; GitHub Actions or GitLab templates in the reference.
Remote cache configured via `TURBO_TEAM` / `TURBO_TOKEN` (or a self-hosted
server).

**MODE 5 — Versioning & publishing.** Changesets by default (`pnpm changeset` →
`version` → `publish`); Lerna only for existing fixed-mode repos (CR-2).

**MODE 6 — Dependency graph visualization.** Mermaid for docs and architecture
review. `scripts/gen-dep-graph.js` (live, package-manager-backed) or
`scripts/monorepo_analyzer.py` (robust, manifest-backed). Both are kept because
they answer different questions — see the reference's note on the zero-edges
warning.

**MODE 7 — Manual scan (non-JS or no tooling).** Glob manifests, parse each one,
build the graph by hand. The fallback when the workspace is Gradle/Maven,
Cargo, Go, Bazel, Pants, or Rush, or when no Node toolchain is available.

---

## Conflict resolutions

Decisions reached by stress-testing the member's own advice against itself. Each
is cited below as CR-n from the procedure.

**CR-1 — "Always scope with `--filter`" vs. the unfiltered full build in the
migration procedure.** Both are conditionally true, and the original skill stated
"always" while simultaneously running `turbo run build test lint` unfiltered.

- *Hypotheses considered:* (a) filtering is always right — fastest feedback;
  (b) full builds catch cross-package drift filtering misses; (c) small shop,
  filter by day and build fully on a schedule; (d) enterprise, filter in PR CI
  plus a mandatory full build on the release branch.
- *Resolution:* **use `--filter=...[origin/main]` for every incremental/PR run;
  use a full unscoped run for cold starts — initial setup, post-migration
  validation (MODE 3 step 8), release-branch gating, and a periodic (e.g. nightly)
  drift check.** The unfiltered run is a deliberate baseline act, not a mistake.
- *Failure mode of filtering:* consumers missing from the dependency graph
  because a `workspace:` ref is absent or mis-scoped, or a public-type change not
  captured by turbo's `inputs`. The periodic full run is the safety net.
- **Confidence: high** — the member contained both statements with no rule
  reconciling them; the conditional rule matches how affected-detection actually
  behaves (there is no meaningful "affected" set on a cold start).

**CR-2 — Changesets vs. Lerna.** The tool table says Changesets is "preferred
over Lerna"; the reference still documents Lerna batch publishing.

- *Resolution:* **Changesets is the default for new and greenfield monorepos;
  Lerna is retained as a legacy/fixed-mode mode only.** Reach for Lerna when the
  repo already has a working Lerna fixed flow, or when a single coordinated
  version bump across all packages at once is an explicit requirement. **Never
  mix both** — double bumps and divergent changelogs result.
- *Stress test:* "always Changesets" is wrong for a repo whose release automation
  and CI are built around Lerna; the migration cost exceeds the benefit until
  there is another forcing function. Hence conditional, not absolute.
- **Confidence: high** — Changesets is the community default and remains
  maintained; Lerna is still published but is legacy for new projects.

**CR-3 — `workspace:*` "always use local version" is imprecise.** The original
comment omitted what happens at publish time, which is precisely where the
failure occurs.

- *Resolution:* stated explicitly as a dev-time vs publish-time table
  (`workspace:*` → exact, `workspace:^` → caret, `workspace:~` → tilde on
  publish). Publishing a manifest still containing a bare `workspace:` fails in
  pnpm, and `changeset publish` is the mechanism that rewrites them to real
  versions.
- **Confidence: high** on the dev-time resolution and the rewrite mechanism;
  **medium** on the exact pnpm failure wording across every pnpm major — treat
  "it fails" as "it is an error you must resolve before publish," and verify
  against the repo's pinned pnpm version.

**CR-4 — "Remote cache is not optional."** Over-strong absolute. It is the right
default for teams with CI, but presented as unconditional it is false for solo
developers, air-gapped environments, and repos that cannot use a third-party
cache endpoint.

- *Resolution:* **strong default for any team >1 with shared CI; optional but
  recommended otherwise.** If vendor endpoint policy blocks Vercel Remote Cache,
  a self-hosted open-source cache server satisfies the recommendation without
  lock-in. Local `.turbo`/`.nx` caching plus affected-only already captures most
  of the win; remote cache additionally reuses work across machines and branches.
- **Confidence: high** — the conditional preserves the original intent (remote
  cache is where the real speedup lives) without making an unsupported
  universality claim.

**CR-5 — `turbo.json` `pipeline` vs `tasks`, and Nx `affected:apps`/`affected:libs`.**
Stale API surface in the original examples.

- *Resolution:* canonical keys/commands updated — Turborepo **`tasks`** (renamed
  from `pipeline` in Turborepo 2.0, 2024; `pipeline` still read by v2 with a
  deprecation warning); Nx **`nx affected -t <target>`** and
  **`nx show projects --affected`** (`affected:apps`/`affected:libs` deprecated in
  Nx 15, removed later). Legacy spellings are recorded in the reference so an
  existing repo's files remain readable, but nothing new is written with them.
- **Confidence: high** on the Turborepo rename and the Nx deprecation;
  **medium** on the exact Nx removal version — do not cite a specific Nx minor.

**CR-6 — Two graph builders disagree in principle.** `gen-dep-graph.js` asks the
package manager; `monorepo_analyzer.py` reads manifests. They are complementary,
not contradictory.

- *Resolution:* **use MODE 1 / the analyzer for a first read and any automation;
  use the JS script when the graph must reflect the installed resolution (after a
  lockfile change).** The JS script now warns on zero edges, because that
  symptom is usually a `pnpm ls --json` schema mismatch rather than an empty
  workspace — a silent-empty graph was the original's trap.
- **Confidence: high.**

**Bugs fixed while consolidating (not conflicts):**

- **Invalid YAML generation.** `echo "packages:\n  - 'apps/*'..." > pnpm-workspace.yaml`
  in the migration procedure: plain `echo` in bash emits the literal `\n`
  characters, producing a malformed workspace file that silently breaks
  `pnpm install`. Replaced with a heredoc. **High confidence this was a real bug.**
- **Silent empty graph.** `gen-dep-graph.js` hard-coded `@myorg/` and could emit
  an empty file with no signal. Now org-scope-parameterized (`ORG=`), supports
  yarn/npm, and warns explicitly.
- **Analyzer gap.** `parse_pnpm_workspace` expanded every list entry through
  `glob`, so a pnpm negation entry (`!apps/private`) was globbed as a path.
  Negation entries are now honored correctly: positive patterns are matched
  first, then negative patterns subtract from the set (verified against a
  synthetic workspace).
- **Frontmatter.** The original had `description: "Monorepo Navigator"` — a bare
  title with no trigger phrases, plus no `version` or metadata. This is why a
  monorepo question would likely not invoke the skill at all; the description now
  carries explicit trigger phrases.

---

## Procedure

Canonical sequence. Steps 1-3 are always run; 4-9 are mode-dependent.

1. **Reconnaissance.** Run the analyzer on the repo root. Read detected tooling,
   package list, internal dependency graph, and the orphans list (packages nothing
   depends on — release and dead-code candidates).
   `python3 scripts/monorepo_analyzer.py <root>` (add `--json` for machine use).
   If nothing is detected and the repo is not JS/TS, switch to MODE 7.

2. **Confirm the layout and dependency rules.** Map the repo to a layout from
   `references/monorepo-patterns.md` (apps+packages / domains+shared / services).
   Verify dependencies run one-way from apps to packages, and check the analyzer
   graph for cycles — a cycle means a dependency rule is already violated.

3. **Establish blast radius.** For any change to a shared package, produce the
   affected set before shipping: `turbo run <task> --filter=...[origin/main] --dry-run`
   (Turborepo), `nx show projects --affected --base=origin/main` (Nx), or the
   analyzer's graph. Report it as blast radius, not just as a pass/fail.

4. **[MODE 2/3] Set up or migrate.** Greenfield: workspace file, root base
   configs, Turborepo (`tasks`), Changesets. Migration: fresh clones,
   `git filter-repo --to-subdirectory-filter <dir>`, scope the package names,
   replace cross-repo deps with `workspace:`, then a deliberate **full**
   `turbo run build test lint` as the new baseline (CR-1).

5. **[MODE 4] Wire CI.** Affected-only per PR with `fetch-depth: 0`, plus remote
   cache configured (`TURBO_TOKEN`/`TURBO_TEAM`, or a self-hosted server) and the
   local cache as fallback. Add a scheduled or release-gated full run for drift
   detection (CR-1). Templates for GitHub Actions and GitLab are in the reference.

6. **[MODE 6] Emit the graph artifact.** Generate the Mermaid diagram for docs and
   review. Treat a zero-edge result as a schema warning, re-verify with the
   analyzer (CR-6).

7. **[MODE 5] Version and publish.** `pnpm changeset` per change, `changeset
   version` and `changeset publish` in CI; pre-release channels for unstable
   shared work. Never hand-edit `package.json` versions in a monorepo. Lerna only
   per CR-2.

8. **Configure Claude Code for the workspace.** Write the root CLAUDE.md (the map:
   every package, its purpose, dependency rules, package-manager lock-in) plus a
   per-package CLAUDE.md per package that gets regular work. The single highest-
   value line is an explicit containment rule ("When working on X, only touch
   files in apps/X"). Full templates are in the reference.

9. **Report.** Produce the output format below.

---

## Output format

Report findings in this structure:

```markdown
## Monorepo assessment: <root>

**Tooling detected:** Turborepo, pnpm-workspaces  (via scripts/monorepo_analyzer.py)
**Layout:** apps + packages — 14 packages, 2 orphans
**Dependency direction:** OK / CYCLE FOUND: a -> b -> a

### Blast radius of changing <package>
Affected: @myorg/web, @myorg/admin
Command to verify: turbo run test --filter=...[origin/main]

### Findings
1. [severity] <finding> — <fix>
2. ...

### Recommended next actions
1. <action>
2. <action>
```

Severity scale: **block** (build/publish is broken or will be), **warn** (correct
today, breaks on the next change), **info** (improvement).

Always include the exact command to verify a finding. Findings without a
reproducible command are not actionable in a monorepo, where the failure is
usually a scoping problem rather than a local one.

---

## Common pitfalls

| Pitfall | Fix |
|---|---|
| `turbo run build` without `--filter` on every PR | Use `--filter=...[origin/main]` in CI; keep full runs for baseline/release (CR-1) |
| `workspace:*` refs cause publish failures | `pnpm changeset publish` rewrites them to real versions (CR-3) |
| All packages rebuild on unrelated file changes | Tune `inputs` in turbo.json to exclude docs and config from the cache key |
| Shared tsconfig makes one package break all type-checks | Use `extends` properly — each package extends root and overrides `rootDir`/`outDir` |
| `pnpm-workspace.yaml` malformed after scaffolding | Write it with a heredoc, never `echo "...\n..."` |
| git history lost during migration | `git filter-repo --to-subdirectory-filter` before merging — never move files manually |
| Remote cache not working in CI | Verify `TURBO_TOKEN` and `TURBO_TEAM` are set in the job; confirm with `turbo run build --summarize` |
| CLAUDE.md too generic — agent edits the wrong package | Add an explicit "When working on X, only touch files in apps/X" rule per package |
| Empty dependency graph from the generator | Usually a `pnpm ls --json` schema mismatch — re-verify with the analyzer (CR-6) |
| `affected:apps` / `pipeline` in old config files | Legacy spellings — new files use `nx affected -t` / turbo `tasks` (CR-5) |

---

## Best practices

1. **Root CLAUDE.md defines the map** — every package, its purpose, and the dependency rules.
2. **Per-package CLAUDE.md defines the rules** — what is allowed, forbidden, and how to test.
3. **Scope incremental commands with `--filter`; baseline with a full run** (CR-1).
4. **Remote cache by default for teams, self-hostable when policy requires it** (CR-4).
5. **Changesets over manual versioning, Lerna only for legacy fixed mode** (CR-2).
6. **Shared configs at root, extended in packages** — `tsconfig.base.json`, `.eslintrc.base.js`, `jest.base.config.js`.
7. **Impact analysis before merging shared-package changes** — run the affected check, communicate the blast radius.
8. **Keep `types` packages pure TypeScript** — no runtime code, no dependencies.
9. **Verify dependency rules mechanically** — the analyzer's graph catches cycles that review misses.

---

## Confidence & unverified claims

- **High:** CR-1, CR-2, CR-4, CR-6 and the bug fixes. The conditional rules match
  the tools' actual affected-detection and publishing behavior, and the
  `echo`-produces-literal-`\n` bug is a bash fact.
- **High on the rename itself, medium on deprecation details (CR-5):** Turborepo
  2.0 renamed `pipeline` → `tasks`, and Nx 15 deprecated `affected:apps` /
  `affected:libs`. Do not cite the exact Nx version in which removal happened —
  that was not verified. Treat `pipeline` as legacy-but-readable in v2 rather
  than hard-removed.
- **Medium (CR-3 wording):** the dev-time resolution and the changeset rewrite are
  solid; the precise pnpm error for a still-present bare `workspace:` may differ
  across pnpm majors. Verify against the repo's pinned version before quoting an
  error message.
- **Medium, scope boundary:** the analyzer and all recipes cover JS/TS ecosystems
  only. The MODE 7 manual fallback is a procedure, not a tested implementation,
  and was not validated against Bazel/Gradle/Cargo/Go/Pants/Rush.
- **Not verified:** no claims are made here about relative performance of
  Turborepo vs Nx at any specific scale. The tool-selection matrix reflects the
  source skill's guidance, which is directional, not benchmarked.
- **Search note:** one web search was attempted to confirm the Turborepo
  `pipeline` → `tasks` rename from a primary source; it returned no results, so
  the claim above rests on pre-existing knowledge and is labeled accordingly.

---

## Files in this skill

| Path | Contents |
|---|---|
| `SKILL.md` | This file — modes, conflict resolutions, procedure, output format |
| `scripts/monorepo_analyzer.py` | Detect tooling, workspaces, dependency graph, orphans (stdlib only) |
| `scripts/gen-dep-graph.js` | Mermaid dependency diagram from the live package-manager tree |
| `references/monorepo-tooling-reference.md` | Turborepo, Nx, pnpm, Lerna, Changesets commands and configs; CI templates; migration; workspace-aware CLAUDE.md |
| `references/monorepo-patterns.md` | Layouts, dependency rules, build/CI/release patterns |
