---
name: frontend-development
description: Builds and hardens React, Next.js, TypeScript, and Tailwind CSS frontends. Use when the user asks to "scaffold a frontend project", "create a Next.js app", "scaffold a React app", "generate a component", "generate a custom hook", "create a client component or server component", "add tests or a Storybook story to a component", "analyze bundle size", "reduce bundle size", "find heavy dependencies", "optimize Next.js performance", "improve Core Web Vitals (LCP, CLS, INP)", "split code or lazy-load a component", "choose Server vs Client Components", "set up React Query, React Hook Form, Zod, or NextAuth", "implement accessibility (a11y, ARIA, keyboard nav, contrast)", "review frontend code quality", or "refactor React state management". Ships three working Python CLI tools plus three reference guides.
version: 2.0.0
metadata:
  family: frontend-development
  domain: engineering
  merged_from:
    - senior-frontend
  source_skill_dir: /root/.claude/skills/senior-frontend
  consolidation_notes: >
    Single-member family. Member read in full: SKILL.md, 3 reference docs
    (react_patterns.md, nextjs_optimization_guide.md, frontend_best_practices.md),
    and 3 scripts. All three scripts were executed end-to-end (scaffold -> generate
    -> analyze) to verify their real CLI surfaces; every documented flag below was
    run, not read. That run reproduced three real defects, which are fixed in the
    copies shipped here: (1) the scaffolder put dev-only feature deps (vitest,
    testing-library, storybook) into `dependencies`, so its own output scored 65/D
    on its own analyzer -- it now scores 90/A; (2) the component generator
    double-prefixed hooks, emitting `useUseFeatureFlag.ts` for input
    `use-feature-flag` and mangling camelCase (`useDebounce` -> `Usedebounce`);
    (3) the bundle analyzer emitted duplicate warnings via substring matching
    ("vitest" matched both "vitest" and "vite") and produced false positives on
    names like "flawless-ui" and "address-parser". Two stale-API notes were added
    to the Next.js reference (unstable_cache -> "use cache"; FID -> INP) and one
    framework error was corrected (the withAuth HOC used react-router's <Navigate>
    in a Next.js-first skill). No member files under /root/.claude/skills were
    modified.
---

# Frontend Development

Frontend development patterns, performance optimization, and automation for
React / Next.js applications with TypeScript and Tailwind CSS. Consolidated from
the `senior-frontend` skill.

The three scripts are **pure Python standard library** — `argparse`, `json`,
`re`, `pathlib`, `typing` only. No `pip install`, no Node required to *run* them
(though the generated project needs `npm install`). Paths below are relative to
this skill directory.

---

## When to use

Reach for this skill when the task is browser/UI-side:

- Scaffolding a new Next.js (App Router) or React + Vite project with TypeScript,
  Tailwind, and opinionated config out of the box.
- Generating a component (client, server, or hook) with a test and/or Storybook
  story already wired up.
- Diagnosing bundle bloat: heavy dependencies, dev-only packages leaked into
  production deps, untree-shakeable imports, missing Next.js config.
- Optimizing a Next.js app: Server vs Client Component boundaries, `next/image`,
  `next/font`, dynamic imports, Suspense streaming, caching/revalidation,
  Core Web Vitals.
- Implementing accessibility: semantic HTML, keyboard navigation and focus
  trapping, ARIA, color contrast, screen-reader-only content.
- Reviewing React code quality: composition patterns, state management choice,
  performance memoization, and the standard anti-patterns.
- Implementing forms (React Hook Form + Zod), data fetching (React Query), or
  auth (NextAuth) in a scaffolded project.

Do **not** use for backend/API design, infrastructure-as-code, or CI/CD — those
are separate skills. Do not use for non-React frameworks (Vue, Svelte, Angular);
nothing here applies to them.

---

## Tools (verified CLI reference)

> Every command below was executed against the shipped script. Flags listed here
> are the real flags. `--dry-run` exists on the two generators and was confirmed
> to create no files.

### 1. Project scaffolder — `scripts/frontend_scaffolder.py`

Generates a complete project tree with config files. Overwrites nothing: if the
target directory already exists it errors (verified: exits 1 with
`Error: Directory already exists`).

```bash
# Next.js App Router (default)
python3 scripts/frontend_scaffolder.py my-app --template nextjs
python3 scripts/frontend_scaffolder.py my-app --template nextjs --features auth,api,forms,testing,storybook

# React + Vite
python3 scripts/frontend_scaffolder.py my-app --template react --features testing

# Preview without writing, or get machine-readable output
python3 scripts/frontend_scaffolder.py my-app --dry-run
python3 scripts/frontend_scaffolder.py my-app --template nextjs --json

# Introspect
python3 scripts/frontend_scaffolder.py --list-templates
python3 scripts/frontend_scaffolder.py --list-features
```

| Flag | Values | Notes |
|------|--------|-------|
| `name` (positional) | any string | Project directory name; kebab-case recommended |
| `--template` | `nextjs` \| `react` | default `nextjs` |
| `--features` | comma-separated | `auth, api, forms, testing, storybook` |
| `--dir` / `-d` | path | Output parent; default `.` |
| `--dry-run` | flag | Lists files, writes nothing |
| `--json` | flag | Machine-readable result |

Verified: `--features auth,api,forms,testing,storybook --template nextjs` produces
39 files; `--template react --features testing` produces 24. An unknown feature
exits 1 with the valid list printed.

**Feature dependency routing was fixed in this version.** `testing` and
`storybook` features are dev-only and now land in `devDependencies`; `auth`,
`api`, and `forms` are runtime deps and land in `dependencies`. Before this fix
the scaffold shipped vitest in `dependencies` and scored 65/D on its own bundle
analyzer; the same command now scores 90/A.

Note that `--features api` deliberately still adds `axios`. The bundle analyzer
flags axios as heavy (14KB, native `fetch` or `ky` are lighter). That is an
intentional default, not an oversight — swap to `ky` or native `fetch` in the
generated `lib/api-client.ts` if bundle size matters.

### 2. Component generator — `scripts/component_generator.py`

```bash
python3 scripts/component_generator.py Button --dir src/components/ui
python3 scripts/component_generator.py ProductCard --type server --with-test
python3 scripts/component_generator.py use-debounce --type hook --dir src/hooks
python3 scripts/component_generator.py Modal --with-test --with-story --flat
python3 scripts/component_generator.py NavBar --dry-run
```

| Flag | Values | Notes |
|------|--------|-------|
| `name` (positional) | PascalCase, kebab-case, or camelCase | Normalized to PascalCase |
| `--type` | `client` \| `server` \| `hook` | default `client` |
| `--dir` / `-d` | path | default `src/components` |
| `--with-test` | flag | Skipped for `--type hook` |
| `--with-story` | flag | Skipped for `--type hook` |
| `--no-index` | flag | Skip the `index.ts` barrel |
| `--flat` | flag | Write into `--dir` directly, no subdirectory, no `index.ts` |
| `--dry-run` | flag | Prints the plan, writes nothing |

**Hook naming was fixed in this version.** Hooks are now named correctly for any
input style: `use-feature-flag` -> `useFeatureFlag`, `useDebounce` ->
`useDebounce`, `user-prefs` -> `useUserPrefs`. Previously every hook was
double-prefixed (`useUseFeatureFlag`) and camelCase was mangled
(`useDebounce` -> `Usedebounce`). A hook is written to
`<dir>/use<Name>/use<Name>.ts`.

The default client/server template renders a generic `<div>` wrapper with a
`className` prop — a skeleton, not a semantic element. When the component is
interactive, change that `<div>` to the correct element (`<button>`, `<nav>`,
`<main>`). See the accessibility section; do not ship a `<div onClick>`.

### 3. Bundle analyzer — `scripts/bundle_analyzer.py`

Reads `package.json` and (optionally) source files. Requires a `package.json` in
the target directory or it exits 1 with `Error: No valid package.json found`.

```bash
python3 scripts/bundle_analyzer.py /path/to/project
python3 scripts/bundle_analyzer.py . --verbose
python3 scripts/bundle_analyzer.py . --verbose --json
```

| Flag | Notes |
|------|-------|
| `project_dir` (positional) | default `.` |
| `--verbose` / `-v` | Adds import-pattern scanning of `src/`, `app/`, `pages/` and emits an `imports` key in `--json` |
| `--json` | Machine-readable; without `--verbose` there is no `imports` key |

Score is 100 minus 10 per heavy dependency, 5 per dev-only package in production,
3 per bad import pattern, and 10 if no Next.js config is found. Verified: a
project with `import * as _ from 'lodash'`, `import moment from 'moment'`, and a
7-icon `react-icons` import in `src/` reports all three under `--verbose`.

**Duplicate warnings were fixed in this version.** Dev-only detection now matches
the package's own name (with scoped prefix support) rather than by raw substring,
so `vitest` is flagged once instead of twice, and names like `flawless-ui`,
`address-parser`, and `jester` are no longer false positives.

---

## Modes / frameworks

Each named approach is credited to the source member it came from
(`senior-frontend`'s reference docs).

### Mode A — Scaffold-first (source: `senior-frontend`, scaffolder script)

Start a greenfield project from a template rather than an empty directory, then
generate components into it. Use when the project does not exist yet, or when an
existing project lacks the standard config (no `tsconfig.json`, no Tailwind, no
ESLint/Prettier).

### Mode B — Component-first (source: `senior-frontend`, component generator)

Add individual files to an existing project. Use when the project already has its
config and you just need a new component, hook, test, or story. Prefer `--flat`
only for flat-structured projects; the default (subdirectory + `index.ts`) matches
the scaffold's barrel-export convention.

### Mode C — Audit (source: `senior-frontend`, bundle analyzer)

Run before a performance review or release. Use on an existing project with a
`package.json`. Pair with `--verbose` when import hygiene is the concern. Re-run
after each fix to watch the score climb.

### Mode D — Server-first rendering (source: `senior-frontend`,
`nextjs_optimization_guide.md`)

Default to Server Components; add `'use client'` only for event handlers, state,
effects, or browser APIs. Push client code to the leaves of the tree (a server
page wrapping a small client button, not the reverse). Fetch in parallel with
`Promise.all`; stream slow regions in `<Suspense>` so they do not block the page.

### Mode E — Composition patterns (source: `senior-frontend`, `react_patterns.md`)

- **Compound components** for multi-part reusable UI (`<Tabs>`, `<Select>`) —
  implicit state via context, explicit API at the call site.
- **Render props** for sharing behaviour with flexible rendering.
- **HOCs** for cross-cutting concerns — but in Next.js prefer route-level guards;
  see the conflict rule below.
- **Custom hooks** (`useAsync`, `useDebounce`, `useLocalStorage`, `useMediaQuery`,
  `usePrevious`) to extract reusable logic.

### Mode F — State management: Context+Reducer vs Zustand (source:
`senior-frontend`, `react_patterns.md`)

Two genuinely different solutions to the same job. Both are kept; see the
decision rule below.

### Mode G — Testing pyramid (source: `senior-frontend`,
`frontend_best_practices.md`)

Component tests (Testing Library + `userEvent`) as the backbone, hook tests via
`renderHook`/`act`, integration tests with mocked boundaries, and Playwright for
E2E flows. Write tests that assert on accessible roles
(`getByRole('button', { name: ... })`) rather than on implementation detail.

---

## Conflict resolutions (explicit decision rules)

These are the resolutions reached when the member's own guidance collided with
itself or with its shipped tooling.

### 1. Vitest vs Jest — resolved in favour of Vitest for new projects

`SKILL.md` showed `vi.fn()` while `frontend_best_practices.md` showed
`jest.fn()` and `jest.mock()`, and the scaffolder's `testing` feature installs
Vitest with no Jest anywhere.

**Rule:** Use **Vitest** (`vi`) for any project this skill scaffolds or any
project without an existing runner. Use **Jest** only when the project already
has a Jest config. `describe`/`it`/`expect` are identical; only the mock globals
differ. Never configure both in one project. A mapping table is in
`references/frontend_best_practices.md`.

### 2. Context+useReducer vs Zustand — both kept, choose by shape

**Rule:** Use **Context + `useReducer`** when the state is simple, updates are
low-frequency, and you want zero extra dependencies — but keep consumers narrow,
because every context value change re-renders every consumer. Use **Zustand** when
many components each need one slice of a larger store, when the store changes
frequently, or when you want persistence (`persist` middleware) without writing
it yourself. Do not add a second state library to a project that already has one —
the analyzer warns on multiple state libs for this reason.

### 3. HOC auth guard vs Next.js route guard — resolved by framework

The `withAuth` HOC returned `<Navigate to="/login" />`, a react-router primitive
that does not exist in the App Router this skill scaffolds by default.

**Rule:** In **Next.js**, guard with `middleware.ts` or `redirect()` from
`next/navigation` in a Server Component layout — never wrap a Server Component in
a client HOC. In **React + Vite + React Router**, the `withAuth` HOC is correct.
Both examples are in `references/react_patterns.md`.

### 4. Generator's `<div>` skeleton vs the accessibility rules

The component generator emits a `<div className={cn('', className)}>` wrapper,
which would violate the a11y guidance if shipped as an interactive element.

**Rule:** The generated wrapper is a placeholder. Replace it with the semantically
correct element before the component is used for anything interactive. Do not add
`onClick` to a `div` — use a `<button>`, or `role` plus a keyboard handler if a
custom widget is genuinely required.

### 5. `unstable_cache` vs `"use cache"` — resolved by Next.js version

**Rule:** On Next.js 14, `unstable_cache` is correct. On Next.js 15+, treat its
deprecation output as the migration list and move to the `"use cache"` directive
with `cacheLife`/`cacheTag`. Confirm the exact import names and whether a config
flag is still needed against the version installed in the target project — these
moved across 15.x. Full side-by-side example in
`references/nextjs_optimization_guide.md`.

### 6. FID vs INP

**Rule:** Target **INP**, not FID — INP replaced FID as a Core Web Vital in 2024,
and Next 15's `useReportWebVitals` no longer emits `FID`. The `FID` branch in the
reference monitor is dead code on Next 15+.

### 7. `useDebounce` signature — standardised

The docs disagreed on whether `delay` had a default.

**Rule:** `useDebounce<T>(value: T, delay = 500)`. Default 500ms, matching the
scaffolded `hooks/use-debounce.ts` and the example usages (300ms is passed
explicitly where a snappier search is wanted).

---

## Step-by-step procedure

1. **Classify the task.** New project -> Mode A. Existing project, new file ->
   Mode B. Performance/quality review -> Mode C. Framework or pattern question ->
   Modes D-G and the reference docs.
2. **For a new project:** confirm the target directory is empty (the scaffolder
   refuses to overwrite). Choose `nextjs` or `react`. Select features. Run with
   `--dry-run` first if the user wants to preview the tree. Then scaffold, `cd`
   in, `npm install`, `npm run dev`.
3. **For a new component:** pick the type (`client` / `server` / `hook`). Ask
   whether tests and stories are wanted — default to `--with-test` for anything
   non-trivial. Generate into the directory that matches the project's layout.
   Then replace the placeholder `<div>` with the right element.
4. **For an audit:** run `scripts/bundle_analyzer.py <dir> --verbose`. Read the
   score, then work the report top to bottom: heavy dependencies first (largest
   score impact), then dev-only packages in production, then import patterns,
   then Next.js config suggestions. Re-run after each fix.
5. **For performance work:** establish which Core Web Vital is failing before
   changing anything. LCP -> images (`priority`, correct `sizes`, explicit
   dimensions), fonts (`display: swap`), and preloads. CLS -> explicit dimensions
   or `aspect-*`, plus skeletons. INP -> move heavy JS off the main thread
   (dynamic imports, `next/script` strategies, web workers).
6. **For accessibility:** work the checklist in order — semantic HTML first
   (largest win, least code), then keyboard navigation and focus, then ARIA only
   where HTML cannot express the widget, then contrast, then visible focus
   indicators. Verify with a role-based test, not just a manual look.
7. **Verify the change.** Re-run the analyzer for bundle work; run the generated
   tests (`npm test`) for component work; build (`npm run build`) before claiming
   a Next.js optimization shipped.

---

## Output format

- **Scaffolding:** the printed summary (template, location, file count, next
  steps). Follow with the generated tree if the user asks what was created. Use
  `--json` when feeding the result into another tool.
- **Component generation:** the printed summary plus the import/usage snippet.
  Show the user the generated file so they can replace the placeholder element.
- **Audit:** the full report — score and grade first, then issues by category.
  When recommending a dependency swap, give the alternative and the reason, and
  state the expected score change.
- **Code changes:** always show the diff or the new file. Prefer complete,
  copy-pasteable snippets over partial fragments.
- **Performance findings:** name the metric, the current value if known, the
  change, and the expected direction — not just "this is slow".

---

## Confidence & unverified claims

**High confidence:**
- All three CLI tools work exactly as documented here — every flag was executed.
- The three defects fixed (dev-dep routing, hook double-prefix, duplicate/false
  warnings) were reproduced before being fixed, and the fixed scripts were
  re-run end-to-end. The scaffolded Next.js project now scores 90/A on the
  analyzer.
- The React patterns, TypeScript patterns, Tailwind/CVA usage, accessibility
  checklist, and anti-patterns in the reference docs are standard, current
  practice.
- The `useDebounce`, testing-runner, HOC-vs-middleware, and `<div>`-skeleton
  resolutions are internally coherent and not contradicted by sibling guidance.

**Medium confidence:**
- The Next.js version-specific claims (that `"use cache"` supersedes
  `unstable_cache`, that `useReportWebVitals` no longer emits `FID`, that
  `cacheLife`/`cacheTag` import names moved across 15.x) reflect the direction
  the APIs were taking through Next.js 15. **The web search performed for this
  consolidation returned no citable sources**, and API names in this area moved
  between minor releases. Verify against the installed Next.js version's own
  build output and docs before writing either caching form.
- The scaffolder pins `next@^14` / `react@^18.2`. These were current for the
  Next.js 14 era the skill targets and remain functional, but they are not the
  newest majors. If a project needs the newest React/Next, bump the versions in
  the generated `package.json` after scaffolding and run `npm install`.

**Low confidence / unverified:**
- The bundle sizes in `HEAVY_PACKAGES` (moment 290KB, lodash 71KB, three 600KB,
  etc.) are approximate figures carried over from the source member, not
  measurements taken against current published packages. Treat them as
  relative rankings, and confirm with a real build before quoting them to a
  user. The analyzer's score is a heuristic over this table, not a measured
  bundle size — for measured sizes use `@next/bundle-analyzer` or
  `ANALYZE=true npm run build`.
- The analyzer's dev-only package list is a heuristic. It correctly classifies
  the common offenders, and the false positives it used to produce are gone, but
  an unusual package name can still be misclassified. Read the warning, then
  confirm the package is genuinely dev-only before moving it.

---

## References

Deeper material, all self-contained in this skill directory:

- React composition, hooks, state management, performance, error boundaries,
  anti-patterns: `references/react_patterns.md`
- Next.js rendering, images, code splitting, data fetching, caching, Core Web
  Vitals: `references/nextjs_optimization_guide.md`
- Accessibility, testing strategies, TypeScript patterns, Tailwind/CVA, project
  structure, security (XSS, Zod validation, secrets): `references/frontend_best_practices.md`
- The three tools: `scripts/frontend_scaffolder.py`,
  `scripts/component_generator.py`, `scripts/bundle_analyzer.py`
