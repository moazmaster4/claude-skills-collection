---
# .claude/rules/<scope>.md — a scoped rule promoted out of auto-memory.
# Loads only when Claude opens a file matching one of these globs.
# Zero context overhead otherwise; that is the whole point of scoping.
paths:
  - "src/api/**/*.ts"
  - "tests/api/**/*"
---

# <Scope> Rules

- One rule per bullet, imperative voice, no rationale paragraph.
- Rules here are INSTRUCTIONS, not notes — write "Use X", never "We use X".
- Keep the file under ~40 lines; split into a second scoped rule if it grows.

## Promoted from auto-memory

<!-- Traceability: paste the MEMORY.md entry this rule graduated from. -->
<!-- Source: <MEMORY.md entry title> — promoted <YYYY-MM-DD> -->
