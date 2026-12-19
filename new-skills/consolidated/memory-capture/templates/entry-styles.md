# Entry styles — what a captured memory line should look like

Auto-memory is notes, not database records. Every entry is one markdown bullet
under a `# Memory Index` heading. No IDs, no timestamps, no required metadata —
the extra structure costs load budget and is never read back.

## Style 1 — one-line fact (default)

```markdown
- [User Language Preference](user-language-preference.md) — العربية دائماً في كل التفاعلات
```

A short title, a link to a topic file when the idea needs more room, and a
one-clause statement. This is what auto-capture produces; match it.

## Style 2 — concrete value, not the concept

- ✅ `Build with `pnpm build`, tests with `pnpm test:e2e``
- ❌ `The project uses pnpm for building and testing`

The command or the value is the payload. A paraphrase of the concept costs a
line and teaches nothing.

## Style 3 — decision with its rejection (the gap auto-capture misses)

```markdown
- [Node Version](node-version.md) — project requires Node 20 LTS; v22 breaks the
  build. Evaluated v22 and bun, rejected both. IMPORTANT: do not upgrade without
  a CI run.
```

Use this when the knowledge is a *choice*, not an observation. Observations are
what auto-capture is good at ("this project uses pnpm"); the rejected
alternatives and the rationale are invisible to observation and are the part
worth capturing deliberately.

`IMPORTANT:` is the only marker that earns its keep: it marks high-stakes entries
that must survive pruning, and the curation sibling treats it as a do-not-archive
flag.

## Style 4 — time-bounded fact

```markdown
- As of 2026-09 the search API still returns v1 payloads (v2 behind a flag)
```

Dates are not metadata here — they are part of the claim, because the claim
becomes false on its own. Most entries are not time-bounded; do not add a date
out of habit.

## Style 5 — cross-project knowledge

```markdown
- #global Reza prefers explicit error handling over try-catch-all patterns
```

`#global` says "this is true everywhere, not just this project". It does not move
the entry — auto-memory is scoped to one project. It is a flag for the curation
sibling to graduate into a global target, and for you to say so in the
confirmation.

## What never goes in

- Credentials, tokens, keys, connection strings (the script blocks these).
- Absolute home paths (`/Users/you/...`) — they break for every other contributor.
- Session-only context ("we are currently debugging the login bug").
- Anything already enforced in `CLAUDE.md` — that is a duplicate of an
  instruction, and the two will drift apart.
