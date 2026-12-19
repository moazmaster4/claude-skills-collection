---
name: community-extension-onboarding
description: >-
  Add or update a community extension in the Spec Kit catalog from a GitHub issue
  submission. Use when: an "[Extension]" submission issue needs triaging, a community
  extension entry must be added or updated in extensions/catalog.community.json and
  docs/community/extensions.md, or a catalog entry needs validation before publish.
  Do NOT use for: authoring a new first-party extension from scratch.
version: 1.1.0
metadata:
  source: add-community-extension
  domain: devtools
  updated: 2026-09-17
---

# Community Extension Onboarding

Process an `[Extension]` submission issue and add or update the extension in the
Spec Kit community catalog. Covers fetching, validating, writing both catalog
artifacts, and opening the PR.

## When to Use

- A new `[Extension]` submission issue is filed.
- An existing extension submits an update issue (new version, changed metadata).
- You need to add or update a community extension in
  `extensions/catalog.community.json` and `docs/community/extensions.md`.
- You are validating a catalog entry and need the publishing-rule checklist.

## Modes / Frameworks

| Mode | Source | When to use |
|------|--------|-------------|
| **Add mode** | `add-community-extension` | Extension ID is not present in the catalog — insert a new entry. |
| **Update mode** | `add-community-extension` | Extension ID already exists — replace the entry in place, preserving metrics. |

Both modes share one validation pipeline; they diverge only at the write step
(step 4/5) and in branch naming (`add-` vs `update-`).

## Procedure

### 1. Fetch the submission issue

Read the GitHub issue and extract all metadata:

- Extension ID, name, version, description, author
- Repository URL, download URL, homepage, documentation, changelog
- License, required spec-kit version, optional tool dependencies
- Number of commands and hooks
- Tags

### 2. Validate against publishing rules

Check **all** of the following (per `extensions/EXTENSION-PUBLISHING-GUIDE.md`):

| Check | How |
|-------|-----|
| Repository exists and is public | Fetch the repository URL |
| `extension.yml` manifest present | Confirm in repo file listing |
| README.md present | Confirm in repo file listing |
| LICENSE file present | Confirm in repo file listing |
| GitHub release exists matching version | Check releases on the repo page |
| Download URL is accessible | Verify it follows `archive/refs/tags/vX.Y.Z.zip` and the release exists |
| Extension ID is lowercase-with-hyphens only | Regex: `^[a-z][a-z0-9-]*$` |
| Version follows semver | Format: `X.Y.Z` |
| Submission checklists are all checked | Confirm in issue body |

> **Verify, don't trust.** The issue may include a proposed JSON block, but every
> field value must be validated against the actual repository state before writing.

If any check fails, report the failure back on the issue and stop — do not write
to the catalog.

### 3. Determine add vs update

Search `extensions/catalog.community.json` for the extension ID.

- **Not found** → **Add mode**. Go to step 4.
- **Found** → **Update mode**. Go to step 4 but replace the existing entry in place.

### 4. Add or update `extensions/catalog.community.json`

**Add mode:** insert the entry in **alphabetical order** by extension ID.
**Update mode:** replace the entry in place; update only fields that changed
(typically `version`, `download_url`, `description`, `provides`, `requires`,
`tags`, `updated_at`). **Preserve** `created_at`, `downloads`, and `stars`.

Required fields:

```json
{
  "<id>": {
    "name": "<name>",
    "id": "<id>",
    "description": "<description>",
    "author": "<author>",
    "version": "<version>",
    "download_url": "<download_url>",
    "repository": "<repository>",
    "homepage": "<homepage>",
    "documentation": "<documentation>",
    "changelog": "<changelog>",
    "license": "<license>",
    "category": "<category>",
    "effect": "<effect>",
    "requires": {
      "speckit_version": "<speckit_version>"
    },
    "provides": {
      "commands": <N>,
      "hooks": <N>
    },
    "tags": ["<tag1>", "<tag2>"],
    "verified": false,
    "downloads": 0,
    "stars": 0,
    "created_at": "<today>T00:00:00Z",
    "updated_at": "<today>T00:00:00Z"
  }
}
```

- **Category** — free-form string; common values: `docs`, `code`, `process`,
  `integration`, `visibility`.
- **Effect** — one of `read-only`, `read-write`.
- Optional tool dependencies go in a `"tools"` array inside `"requires"`:
  `"tools": [{ "name": "<tool>", "required": false }]`.
- Always refresh the top-level catalog `"updated_at"` timestamp.

Validate the JSON after editing:

```bash
python3 -c "import json; json.load(open('extensions/catalog.community.json')); print('Valid JSON')"
```

### 5. Add or update `docs/community/extensions.md`

**Add mode:** insert a new row into the `# Community Extensions` table in
**alphabetical order by extension name**.
**Update mode:** find the existing row and update changed fields in place.

Row format:

```
| <Name> | <Description> | `<category>` | <Effect> | [<repo-name>](<repository-url>) |
```

Write canonical values `read-only` / `read-write` in `extension.yml` and
`catalog.community.json`; use `Read-only` / `Read+Write` **only** in the docs
table display.

### 6. Commit, push, and open PR

```bash
# Add mode
git checkout -b add-<extension-id>-extension
# Update mode
git checkout -b update-<extension-id>-extension

git add extensions/catalog.community.json docs/community/extensions.md
```

Add-mode commit message:

```text
Add <Name> extension to community catalog

Add <id> extension submitted by @<issue-author> to:
- extensions/catalog.community.json (alphabetical order)
- docs/community/extensions.md community extensions table

Closes #<issue-number>
```

Update-mode commit message:

```text
Update <Name> extension to v<version>

Update <id> extension submitted by @<issue-author>:
- extensions/catalog.community.json (version, download_url, etc.)
- docs/community/extensions.md community extensions table

Closes #<issue-number>
```

```bash
git push origin <branch-name>
```

Then create a PR to `upstream` (`github/spec-kit`) with:

- **Title:** `Add <Name> extension to community catalog`
  (or `Update <Name> extension to v<version>`)
- **Body:** validation summary, `Closes #<issue-number>`, and `cc @<issue-author>`
- **Head:** `<fork-owner>:<branch-name>`
- **Base:** `main`

## Output Format

Report the outcome as a short summary:

```text
Extension: <name> (<id>) v<version>
Mode: add | update
Validation: 9/9 checks passed (or list failures)
Catalog: extensions/catalog.community.json — updated
Docs: docs/community/extensions.md — row added/updated
Branch: <branch-name>
PR: <pr-url> (Closes #<issue-number>)
```

## Conflict Resolutions & Decision Rules

| Question | Decision rule |
|----------|---------------|
| Trust the issue's proposed JSON block? | **No.** Always re-validate every field against the live repository. The issue is a claim; the repo is the source of truth. |
| Sorting key differs between files? | JSON is sorted by extension **ID**; the docs table is sorted by **Name**. Both are alphabetical, on different keys — this is intentional, not a bug. |
| `created_at` on an update? | Preserve the original value; only `updated_at` changes. |
| `downloads` / `stars` on an update? | Preserve — these are usage metrics and must never be reset. |
| Keyword for closing the issue? | `Closes #N` (not `Fixes #N`). |

## Common Pitfalls

- **Alphabetical order matters** — entries must be sorted by ID in the JSON and by
  name in the docs table.
- **Don't forget the catalog `updated_at`** — the top-level timestamp in
  `catalog.community.json` must be refreshed.
- **Validate JSON after editing** — a trailing comma or missing brace breaks the
  catalog for every downstream consumer.
- **Preserve `created_at`, `downloads`, `stars`** on updates.

## Confidence & Unverified Claims

- **High confidence:** the procedure is internally coherent and operationally
  executable: two-artifact catalog edit, deterministic sorting, validation gate,
  PR conventions.
- **Unverified — repo layout:** the exact paths `extensions/catalog.community.json`,
  `docs/community/extensions.md`, and `extensions/EXTENSION-PUBLISHING-GUIDE.md`
  reflect the skill's assumed Spec Kit layout. Confirm them against the actual
  repository before editing; a upstream restructure would invalidate steps 4–6.
- **Unverified — field schema:** the JSON field list (`provides.commands/hooks`,
  `requires.speckit_version`, the `tools` array, `verified`) is reproduced from the
  source skill and was not cross-checked against a live catalog entry or the
  publishing guide.
- **Unverified — validation thresholds:** the nine publishing checks and the
  `archive/refs/tags/vX.Y.Z.zip` URL pattern are asserted by the source skill.
  Treat them as a checklist to confirm, not ground truth.
