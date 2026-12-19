# Monorepo patterns

## Common layouts

### apps + packages (default choice)

- `apps/*`: deployable applications
- `packages/*`: shared libraries, UI kits, utilities
- `tooling/*`: lint/build config packages

### domains + shared (bounded-context orgs)

- `domains/*`: bounded-context product areas
- `shared/*`: cross-domain code with strict API contracts

### service monorepo (backend-first)

- `services/*`: backend services
- `libs/*`: shared service contracts and SDKs

## Dependency rules

- Prefer one-way dependencies from apps/services to packages/libs.
- Keep cross-app imports disallowed unless explicitly approved.
- Keep `types` packages runtime-free to avoid unexpected coupling.
- Detect violations mechanically, not by code review alone — run
  `scripts/monorepo_analyzer.py <root> --json` and check for cycles in
  `dependency_graph`. A cycle means a dependency rule is already being violated.

## Build/CI patterns

- Use affected-only CI (`--filter` or `nx affected`) for incremental work, and a
  scheduled or release-gated full run for drift detection (CR-1).
- Enable remote cache for build and test tasks (CR-4 for the exceptions).
- Split lint/typecheck/test tasks to isolate failures quickly.
- Give every task accurate `inputs`/`outputs`: an over-broad cache key makes
  unrelated changes invalidate the cache, an under-broad one lets stale artifacts
  be reused as though they were fresh.

## Release patterns

- Use Changesets for versioning unless the repo is already on Lerna fixed mode (CR-2).
- Keep package publishing automated and reproducible.
- Use prerelease channels for unstable shared package changes.
- Changelog text for a published package should be derived from its changesets,
  not hand-written — for scope-based filtering of git-derived changelogs across
  packages, see the sibling skill `changelog-generation` (Mode 4), which is the
  authority for that job.
