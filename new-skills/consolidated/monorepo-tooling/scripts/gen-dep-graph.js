#!/usr/bin/env node
/**
 * Generate a Mermaid dependency-graph diagram for a pnpm/yarn/npm workspace.
 *
 * Two graph sources exist in this skill:
 *   - scripts/monorepo_analyzer.py  -> reads package.json files directly (stdlib only,
 *                                      robust, works without a package manager)
 *   - this file                     -> asks the package manager for the live workspace
 *                                      tree, so it reflects the *installed* resolution
 *
 * Prefer the analyzer for a first read. Prefer this script when you want the graph to
 * match exactly what the package manager resolved (e.g. after a lockfile change).
 *
 * CAUTION: `pnpm ls --json` output schema varies across pnpm versions and in some
 * releases omits the per-package dependency map. If this script writes an empty graph,
 * that is a schema mismatch, NOT an empty workspace — fall back to the analyzer.
 *
 * Usage:
 *   ORG=@myorg node scripts/gen-dep-graph.js            # writes docs/dep-graph.md
 *   ORG=@myorg OUT=docs/graph.md node scripts/gen-dep-graph.js
 */

const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const ORG = process.env.ORG || '@myorg';
const OUT = process.env.OUT || 'docs/dep-graph.md';
const PM = process.env.PM || 'pnpm'; // 'pnpm' | 'yarn' | 'npm'

const LIST_COMMANDS = {
  pnpm: 'pnpm ls --depth -1 -r --json',
  yarn: 'yarn workspaces list --json',
  npm: 'npm ls --workspaces --json',
};

function extractDeps(pkg, org) {
  // pnpm: name/version/path/{dependencies:{name:version}}
  if (pkg.dependencies && typeof pkg.dependencies === 'object') {
    return Object.keys(pkg.dependencies).filter((d) => d.startsWith(org + '/'));
  }
  // yarn workspaces list: {name, location, workspaceDependencies:[paths]}
  if (Array.isArray(pkg.workspaceDependencies)) {
    return pkg.workspaceDependencies
      .map((loc) => path.basename(path.dirname(loc)))
      .filter(Boolean);
  }
  // npm: nested under .dependencies of the root object
  return [];
}

function main() {
  const cmd = LIST_COMMANDS[PM];
  if (!cmd) {
    console.error(`Unknown PM "${PM}" — use pnpm | yarn | npm`);
    process.exit(2);
  }

  const raw = execSync(cmd).toString();
  const packages = JSON.parse(raw);
  const flat = Array.isArray(packages) ? packages : [packages];

  let edges = 0;
  let mermaid = 'graph TD\n';
  flat.forEach((pkg) => {
    const fromName = pkg.name || path.basename(pkg.location || pkg.path || '');
    if (!fromName) return;
    const from = fromName.replace(ORG + '/', '');
    extractDeps(pkg, ORG).forEach((dep) => {
      const to = String(dep).replace(ORG + '/', '').replace(/^packages\//, '');
      mermaid += `  ${from} --> ${to}\n`;
      edges++;
    });
  });

  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, '```mermaid\n' + mermaid + '```\n');
  console.log(`Written ${edges} edge(s) to ${OUT}`);

  if (edges === 0) {
    console.warn(
      `\nWARNING: zero edges. This is often a "${PM} ls --json" schema mismatch, not an\n` +
        'empty workspace. Verify with: python3 scripts/monorepo_analyzer.py . --json'
    );
  }
}

main();
