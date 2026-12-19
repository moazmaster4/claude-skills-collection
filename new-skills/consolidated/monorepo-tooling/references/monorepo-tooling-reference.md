# Monorepo tooling reference

Covers Turborepo, Nx, pnpm workspaces, Lerna, and Changesets. Corrected and
modernized from the v1 reference; see SKILL.md "Conflict resolutions" for the
decisions behind each change.

---

## Turborepo

### turbo.json task config

Turborepo 2.0 (2024) renamed the `pipeline` key to **`tasks`**. `tasks` is the
canonical key on any current install; `pipeline` is the legacy spelling still
read by v2 with a deprecation warning, and it is gone from newer releases.
**Write `tasks` in new files.**

```json
{
  "$schema": "https://turbo.build/schema.json",
  "globalEnv": ["NODE_ENV", "DATABASE_URL"],
  "tasks": {
    "build": {
      "dependsOn": ["^build"],
      "outputs": [".next/**", "dist/**", "build/**"],
      "env": ["NEXT_PUBLIC_API_URL"]
    },
    "test": {
      "dependsOn": ["^build"],
      "outputs": ["coverage/**"],
      "cache": true
    },
    "lint": {
      "outputs": [],
      "cache": true
    },
    "dev": {
      "cache": false,
      "persistent": true
    },
    "type-check": {
      "dependsOn": ["^build"],
      "outputs": []
    }
  }
}
```

- `dependsOn: ["^build"]` — build a package's dependencies first (topological order).
- `persistent: true` on `dev` — long-running process; never cache it.

### Key commands

```bash
# Build everything (respects dependency order) — full mode, see CR-1
turbo run build

# Build only affected packages (incremental mode)
turbo run build --filter=...[HEAD^1]     # changed since last commit (local)
turbo run build --filter=...[origin/main] # changed vs main — the CI-safe form

# Test only affected
turbo run test --filter=...[origin/main]

# Run for a specific app and all its dependencies
turbo run build --filter=@myorg/web...

# Run for a specific package only (no dependencies)
turbo run build --filter=@myorg/ui

# Dry-run — see what would run without executing
turbo run build --filter=...[origin/main] --dry-run

# Enable remote caching (Vercel Remote Cache)
turbo login
turbo link
```

**`HEAD^1` vs `origin/main`:** `HEAD^1` is fine for a quick local check but fails
on the first commit and on shallow clones. Use `origin/main` in CI (and pair it
with `fetch-depth: 0`), per CR-1.

### Remote caching setup

```bash
# .turbo/config.json (auto-created by `turbo link`)
{
  "teamid": "team_xxxx",
  "apiurl": "https://vercel.com"
}

# Self-hosted cache server (open-source alternative, no vendor lock-in)
TURBO_API=http://your-cache-server.internal \
TURBO_TOKEN=your-token \
TURBO_TEAM=your-team \
turbo run build
```

If remote cache silently does nothing in CI, check `TURBO_TOKEN` and
`TURBO_TEAM` are actually set in the job, and confirm a cache write happened with
`turbo run build --summarize` (inspect `turbo-summary.json`).

---

## Nx

### Project graph and affected commands

```bash
# Install
npx create-nx-workspace@latest my-monorepo

# Visualize the project graph (opens browser)
nx graph

# Show affected projects on the current branch
nx show projects --affected
nx affected:graph

# Run only affected tests / builds (current syntax)
nx affected -t test
nx affected -t build

# Run affected with explicit base/head (for CI)
nx affected -t test --base=origin/main --head=HEAD
```

**Legacy note:** `nx affected:apps` / `nx affected:libs` were deprecated in Nx 15
and removed in later releases. If a repo still uses them, the modern replacement
is `nx show projects --affected --type=app|lib` plus `nx affected -t <target>`.

### nx.json configuration

```json
{
  "$schema": "./node_modules/nx/schemas/nx-schema.json",
  "targetDefaults": {
    "build": {
      "dependsOn": ["^build"],
      "cache": true
    },
    "test": {
      "cache": true,
      "inputs": ["default", "^production"]
    }
  },
  "namedInputs": {
    "default": ["{projectRoot}/**/*", "sharedGlobals"],
    "production": ["default", "!{projectRoot}/**/*.spec.ts", "!{projectRoot}/jest.config.*"],
    "sharedGlobals": []
  },
  "parallel": 4,
  "cacheDirectory": ".nx/cache"
}
```

Prefer a repo-relative `cacheDirectory` (`.nx/cache`) over an absolute path such
as `/tmp/nx-cache`: absolute paths break the Nx daemon's file-watching when the
checkout moves, and they collide across concurrently running CI jobs.

---

## pnpm workspaces

### pnpm-workspace.yaml

```yaml
packages:
  - 'apps/*'
  - 'packages/*'
  - 'tools/*'
```

Create the file with a heredoc, never with `echo "...\n..."` — plain `echo` in
bash emits the literal `\n` characters and produces invalid YAML:

```bash
cat > pnpm-workspace.yaml <<'EOF'
packages:
  - 'apps/*'
  - 'packages/*'
EOF
```

### workspace: protocol — dev-time vs publish-time

| You write | Dev resolution | Published as |
|---|---|---|
| `"@myorg/ui": "workspace:*"` | local, any version | exact `1.2.3` |
| `"@myorg/utils": "workspace:^"` | local, any version | `^1.2.3` |
| `"@myorg/types": "workspace:~"` | local, any version | `~1.2.3` |
| `"@myorg/utils": "workspace:^1.5.0"` | local, `>=1.5.0` | `^1.5.0` |

Publishing a package that still contains a bare `workspace:*` in its manifest
fails in pnpm. That is exactly what Changesets exists to fix: `changeset
publish` rewrites every `workspace:` reference into the resolved real version
before it hits the registry (CR-3).

```json
// apps/web/package.json
{
  "name": "@myorg/web",
  "dependencies": {
    "@myorg/ui": "workspace:*",
    "@myorg/utils": "workspace:^"
  }
}
```

### Useful pnpm workspace commands

```bash
# Install all packages across workspace
pnpm install

# Run script in a specific package
pnpm --filter @myorg/web dev

# Run script in all packages
pnpm --filter "*" build

# Run script in a package and all its dependencies
pnpm --filter @myorg/web... build

# Add a dependency to a specific package
pnpm --filter @myorg/web add react

# Add a shared dev dependency to root
pnpm add -D typescript -w

# List workspace packages
pnpm ls --depth -1 -r
```

---

## Cross-package impact analysis

When a shared package changes, determine what is affected before you ship.

```bash
# Turborepo — dry-run shows the blast radius without executing
turbo run build --filter=...[origin/main] --dry-run

# Nx
nx show projects --affected --base=origin/main --head=HEAD

# Manual analysis with pnpm (no build tool required)
# Find all packages that depend on @myorg/utils:
grep -r '"@myorg/utils"' packages/*/package.json apps/*/package.json

# Structured with jq
for pkg in packages/*/package.json apps/*/package.json; do
  name=$(jq -r '.name' "$pkg")
  if jq -e '.dependencies["@myorg/utils"] // .devDependencies["@myorg/utils"]' "$pkg" > /dev/null 2>&1; then
    echo "$name depends on @myorg/utils"
  fi
done

# Machine-readable, no jq needed — the bundled analyzer
python3 scripts/monorepo_analyzer.py . --json
```

The analyzer is the recommended default: it parses manifests directly and emits
the graph plus an "orphans" list (packages nothing depends on — release and
dead-code candidates).

---

## Dependency graph visualization

```bash
# Analyzer (Python stdlib only) — most robust first read
python3 scripts/monorepo_analyzer.py /path/to/monorepo

# Mermaid diagram for docs — set your org scope
ORG=@myorg node scripts/gen-dep-graph.js
ORG=@myorg OUT=docs/graph.md PM=pnpm node scripts/gen-dep-graph.js
```

`gen-dep-graph.js` warns if it emits zero edges, because that usually means the
package manager's `--json` schema changed rather than that the workspace is
empty. Treat zero edges as a signal to re-run the analyzer, not as a conclusion.

**Example output:**

```mermaid
graph TD
  web --> ui
  web --> utils
  web --> types
  mobile --> ui
  mobile --> utils
  mobile --> types
  admin --> ui
  admin --> utils
  api --> types
  ui --> utils
```

---

## Claude Code configuration (workspace-aware CLAUDE.md)

Place a root CLAUDE.md plus per-package CLAUDE.md files.

```markdown
# /CLAUDE.md — Root (applies to all packages)

## Monorepo Structure
- apps/web       — Next.js customer-facing app
- apps/admin     — Next.js internal admin
- apps/api       — Express REST API
- packages/ui    — Shared React component library
- packages/utils — Shared utilities (pure functions only)
- packages/types — Shared TypeScript types (no runtime code)

## Build System
- pnpm workspaces + Turborepo
- Always use `pnpm --filter <package>` to scope commands
- Never run `npm install` or `yarn` — pnpm only
- Run `turbo run build --filter=...[origin/main]` before committing

## Task Scoping Rules
- When modifying packages/ui: also run tests for apps/web and apps/admin (they depend on it)
- When modifying packages/types: run type-check across ALL packages
- When modifying apps/api: only need to test apps/api

## Package Manager
pnpm — version pinned in the packageManager field of root package.json
```

```markdown
# /packages/ui/CLAUDE.md — Package-specific

## This Package
Shared React component library. Zero business logic. Pure UI only.

## Rules
- All components must be exported from src/index.ts
- No direct API calls in components — accept data via props
- Every component needs a Storybook story in src/stories/

## Testing
- Component tests: `pnpm --filter @myorg/ui test`

## Publishing
- Version bumps via changesets only — never edit package.json version manually
- Run `pnpm changeset` from repo root after changes
```

The single most effective line in a root CLAUDE.md is an explicit containment
rule — "When working on X, only touch files in apps/X" — because a generic
CLAUDE.md is the direct cause of Claude editing the wrong package.

---

## Migration: multi-repo → monorepo

```bash
# Prerequisite: git-filter-repo installed (pip install git-filter-repo) and a
# FRESH clone of each source repo — filter-repo refuses a dirty/reused clone.

# Step 1: Create monorepo scaffold
mkdir my-monorepo && cd my-monorepo
pnpm init
cat > pnpm-workspace.yaml <<'EOF'
packages:
  - 'apps/*'
  - 'packages/*'
EOF

# Step 2: Move repos with git history preserved (never move files manually)
mkdir -p apps packages

# For each existing repo:
git clone https://github.com/myorg/web-app
cd web-app
git filter-repo --to-subdirectory-filter apps/web  # rewrites history into the subdir
cd ..
git remote add web-app ./web-app
git fetch web-app --tags
git merge web-app/main --allow-unrelated-histories

# Step 3: Update package names to scoped
# In each package.json, change "name": "web" to "name": "@myorg/web"

# Step 4: Replace cross-repo npm deps with workspace:
# apps/web/package.json: "@myorg/ui": "1.2.3" -> "@myorg/ui": "workspace:*"

# Step 5: Add shared configs to root
cp apps/web/.eslintrc.js .eslintrc.base.js
# Each package extends it: { "extends": ["../../.eslintrc.base.js"] }

# Step 6: Add Turborepo
pnpm add -D turbo -w
# Create turbo.json (see above — use the "tasks" key)

# Step 7: Unified CI (see CI section below)

# Step 8: Validate — FULL build here, deliberately, not --filter (CR-1)
turbo run build test lint
```

Step 8 is the one place an unscoped full run is correct: you are establishing a
new baseline, so there is no meaningful "affected" set yet. Once the baseline is
green, CI switches to `--filter`.

---

## CI patterns

### GitHub Actions — affected only

```yaml
# .github/workflows/ci.yml
name: "ci"

on:
  push:
    branches: [main]
  pull_request:

jobs:
  affected:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0          # full history needed for affected detection

      - uses: pnpm/action-setup@v4        # pin to the latest major

      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: pnpm

      - run: pnpm install --frozen-lockfile

      # Local turbo cache as a fallback alongside the remote cache
      - uses: actions/cache@v4
        with:
          path: .turbo
          key: ${{ runner.os }}-turbo-${{ github.sha }}
          restore-keys: ${{ runner.os }}-turbo-

      # Only test/build affected packages
      - name: "build-affected"
        run: turbo run build --filter=...[origin/main]
        env:
          TURBO_TOKEN: ${{ secrets.TURBO_TOKEN }}
          TURBO_TEAM: ${{ vars.TURBO_TEAM }}

      - name: "test-affected"
        run: turbo run test --filter=...[origin/main]

      - name: "lint-affected"
        run: turbo run lint --filter=...[origin/main]
```

### GitLab CI — parallel stages

```yaml
# .gitlab-ci.yml
stages: [install, build, test, publish]

variables:
  PNPM_CACHE_FOLDER: .pnpm-store

cache:
  key: pnpm-$CI_COMMIT_REF_SLUG
  paths: [.pnpm-store/, .turbo/]

install:
  stage: install
  script:
    - pnpm install --frozen-lockfile
  artifacts:
    paths: [node_modules/, packages/*/node_modules/, apps/*/node_modules/]
    expire_in: 1h

build:affected:
  stage: build
  needs: [install]
  script:
    - turbo run build --filter=...[origin/main]
  artifacts:
    paths: [apps/*/dist/, apps/*/.next/, packages/*/dist/]

test:affected:
  stage: test
  needs: [build:affected]
  script:
    - turbo run test --filter=...[origin/main]
  coverage: '/Statements\s*:\s*(\d+\.?\d*)%/'
  artifacts:
    reports:
      coverage_report:
        coverage_format: cobertura
        path: "**/coverage/cobertura-coverage.xml"
```

---

## Publishing: Changesets (default) and Lerna (legacy)

Per CR-2, default to Changesets for every new or greenfield monorepo. Keep Lerna
only for repos already committed to it, or when you specifically want single
coordinated "fixed" versioning across all packages at once.

### Changesets

```bash
# Install
pnpm add -D @changesets/cli -w
pnpm changeset init

# After making changes, create a changeset (interactive)
pnpm changeset

# In CI — version packages and update changelogs
pnpm changeset version

# Publish all changed packages (rewrites workspace: refs — see CR-3)
pnpm changeset publish

# Pre-release channel (alpha/beta)
pnpm changeset pre enter beta
pnpm changeset
pnpm changeset version   # produces 1.2.0-beta.0
pnpm changeset publish --tag beta
pnpm changeset pre exit  # back to stable releases
```

Automated publish workflow (opens a "Version Packages" PR on merge to main,
publishes when that PR is merged):

```yaml
# .github/workflows/release.yml
name: "release"

on:
  push:
    branches: [main]

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 20
          registry-url: https://registry.npmjs.org

      - run: pnpm install --frozen-lockfile

      - name: "create-release-pr-or-publish"
        uses: changesets/action@v1
        with:
          publish: pnpm changeset publish
          version: pnpm changeset version
          commit: "chore: release packages"
          title: "chore: release packages"
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}
```

### Lerna (legacy / fixed mode only)

```bash
npx lerna version --conventional-commits   # bump + changelog across packages
npx lerna publish from-package             # publish already-versioned packages
```

Do not introduce Changesets into a repo that already has a working Lerna fixed
flow; mixing both versioning systems produces double bumps and divergent
changelogs.

---
