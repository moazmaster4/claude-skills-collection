# templates/rules-file.md
# claude-memory-rules — output templates (Rule D: probe before trusting the paths form)

# -----------------------------------------------------------------------------
# TEMPLATE 1 — scoped rule file:  .claude/rules/<topic>.md
# Use when the pattern applies only to specific file types or directories.
# NOTE: `paths` frontmatter support could not be verified for this install.
# Write the file, then confirm it is actually surfaced on matching paths.
# If it is not, use TEMPLATE 2 instead.
# -----------------------------------------------------------------------------
---
paths:
  - "src/api/**/*.ts"
  - "tests/api/**/*"
---

# {{Topic}} Rules

- All endpoints must validate input with Zod schemas
- Use the `ApiError` class for error responses, not raw `Error`
- Include OpenAPI JSDoc comments on handler functions
- Never log the raw request body

<!-- review: {{YYYY-MM-DD}} · retire if {{falsification criterion}} -->

# -----------------------------------------------------------------------------
# TEMPLATE 2 — CLAUDE.md section (always works; the safe fallback)
# Use when the pattern applies to the whole project, or when TEMPLATE 1
# turns out not to be loaded by this install. Name the paths explicitly so a
# scoped rule still reads as scoped.
# -----------------------------------------------------------------------------

## {{Topic}}

Applies to: `src/api/**/*.ts`, `tests/api/**/*`

- Validate all endpoint input with Zod schemas
- Use the `ApiError` class for error responses, not raw `Error`
- Include OpenAPI JSDoc comments on handler functions
- Never log the raw request body

<!-- review: {{YYYY-MM-DD}} · retire if {{falsification criterion}} -->

# -----------------------------------------------------------------------------
# TEMPLATE 3 — memory entry, post-promotion (Rule C: mark, don't delete)
# Append this in place of the original line in MEMORY.md.
# Delete only on explicit confirmation from the user.
# -----------------------------------------------------------------------------

- ~~{{original note, kept verbatim}}~~ → promoted to {{target file}}#{{section}} on {{YYYY-MM-DD}}
