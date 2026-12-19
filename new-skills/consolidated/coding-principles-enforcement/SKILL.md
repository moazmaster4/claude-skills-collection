---
name: coding-principles-enforcement
description: "Enforce Karpathy's 4 LLM-coding principles on any code you write, review, or commit — surface assumptions before coding, keep it simple, make surgical changes, define verifiable goals. Ships four stdlib-only Python detectors (complexity_checker, diff_surgeon, assumption_linter, goal_verifier), a review agent, a /karpathy-check command, and a pre-commit hook. Use when writing or reviewing code, before committing, on any diff, or whenever you suspect the LLM overcoded something. Triggers on: review my diff, karpathy check, am I overcomplicating this, check complexity, is this over-engineered, before I commit, surgical changes, diff noise, hidden assumptions, verifiable goals, success criteria."
version: 3.0.0
license: MIT
context: fork
compatible_tools: [claude-code, codex-cli, cursor, antigravity, opencode, gemini-cli]
tags: [code-quality, discipline, karpathy, simplicity, surgical-changes, anti-patterns, review, assumptions, verification]
metadata:
  author: Alireza Rezvani (merged & corrected)
  category: engineering
  domain: engineering
  updated: 2026-09-17
  source_members:
    - karpathy-coder (v2.3.0)
  corrections:
    - "diff_surgeon.py: multi-line quote-style swaps were silently missed (additions and deletions were sorted independently then zipped, so mismatched sort order broke pairing). Now paired greedily on normalized text; each deletion consumed at most once. Verified against 1-swap and 2-swap fixtures."
    - "diff_surgeon.py: removed dead QUOTE_CHANGE regex and unused local noise_ratio."
    - "assumption_linter.py: removed dead NO_VERIFICATION pattern list (never referenced)."
    - "expected_outputs/: all four fixtures regenerated from real tool runs — the previous complexity_checker.json claimed 210 lines/6 imports/avg 3.4 for a file that is actually 317 lines/7 imports/avg 4.6, and diff_surgeon.json was internally impossible (noise_lines 4 with empty file_results, which the code cannot produce)."
    - "Reference docs: the 60/85/95/99 enforcement-effectiveness percentages are now labelled as rough author heuristics, not measurements."
    - "Claim '10+ before/after examples across Python, TypeScript, and shell' corrected to 8 examples (Python + diff; no shell example exists)."
---

# Coding Principles Enforcement — Karpathy's 4 Principles, Actively Enforced

Derived from [Andrej Karpathy's observations](https://x.com/karpathy/status/2015883857489522876) on
LLM coding pitfalls. Not just guidelines — it ships Python tools that **detect** violations, a review
agent, a slash command, and a pre-commit hook.

> "The models make wrong assumptions on your behalf and just run along with them without checking.
> They don't manage their confusion, don't seek clarifications, don't surface inconsistencies,
> don't present tradeoffs, don't push back when they should."
>
> "They really like to overcomplicate code and APIs, bloat abstractions, don't clean up dead
> code... implement a bloated construction over 1000 lines when 100 would do."
>
> "LLMs are exceptionally good at looping until they meet specific goals... Don't tell it what to
> do, give it success criteria and watch it go."
>
> — Andrej Karpathy

## When to Use

- Before **committing** — run the review so noise and overcomplication are caught pre-commit.
- After completing a **feature** — sanity check before a PR.
- When you **suspect the LLM overcoded** something (a 300-line response to a 3-line request).
- When a requirement is **ambiguous** and you are about to pick an interpretation silently.
- When writing a **multi-step plan** — verify each step has a verification check before you start.

**Skip it** for trivial tasks (typo fixes, obvious one-liners, renames with obvious correctness).
The principles bias toward caution over speed; applying full rigor to a one-line fix is itself a
violation of Principle #2. The thresholds that make a task non-trivial:

- More than ~20 lines changed
- Code you don't fully understand
- Multi-step tasks with unclear requirements
- Anything that will be reviewed by humans

## The Four Principles

### 1. Think Before Coding — *surface assumptions, don't hide confusion*

- State assumptions explicitly. If uncertain, ask.
- If 2+ valid interpretations exist, **present them** — don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what is confusing. Ask.

**Detector:** `assumption_linter.py` — flags minimizing language ("just", "obviously", "should
work"), vague action verbs, unscoped user references, and plan blocks with no verification step.

### 2. Simplicity First — *minimum code that solves the problem, nothing speculative*

- No features beyond what was asked.
- No abstractions for single-use code. If it has one caller, it shouldn't be a class.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

**The test:** Would a senior engineer say this is overcomplicated? If yes, simplify.

**Detector:** `complexity_checker.py` — cyclomatic complexity, class density, nesting depth,
function length, import coupling, and premature ABC/Protocol usage in small files. Three threshold
levels: `strict` (new code), `medium` (default), `relaxed` (legacy).

### 3. Surgical Changes — *touch only what you must, clean up only your own mess*

- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, **mention it — don't delete it**.
- Remove imports/variables/functions that **your** changes made unused.
- Don't remove pre-existing dead code unless asked.

**The test:** Every changed line should trace directly to the user's request.

**Detector:** `diff_surgeon.py` — flags comment-only changes, whitespace noise, docstring additions
to unchanged functions, and quote-style swaps. Reports a noise ratio and a verdict
(`CLEAN` / `NOISY` / `VERY_NOISY`), and exits 1 when noise is found.

### 4. Goal-Driven Execution — *define success criteria, then loop until verified*

| Instead of... | Transform to... |
|---|---|
| "Add validation" | "Write tests for invalid inputs, then make them pass" |
| "Fix the bug" | "Write a test that reproduces it, then make it pass" |
| "Refactor X" | "Ensure tests pass before and after" |

For multi-step tasks, state a brief plan with a verification per step:

```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

**Detector:** `goal_verifier.py` — scores each plan step 0–3 (concrete / reasonable / vague / none),
checks for a final end-to-end verification step, and returns `STRONG` / `WEAK` / `MISSING`.

## Modes / Frameworks

This family has a single member, so there is one mode — but it runs at **four enforcement levels**,
and the level is the real choice you make. Credited to `karpathy-coder`.

| Level | What | When to choose it |
|---|---|---|
| **1. Passive** | Skill loads as context into every session | Default starting point; a solo dev who hasn't bought in yet |
| **2. Active review** | Run `/karpathy-check` before committing | Individual habit; you remember to run it |
| **3. Automated gate** | `hooks/karpathy-gate.sh` as pre-commit / PostToolUse hook | Team that has agreed the principles are useful |
| **4. CI gate** | Tools as PR checks (GitHub Actions) | Multi-contributor or LLM-heavy repos |

Adoption order matters: going straight to Level 4 without team buy-in is the documented
anti-pattern — the principles are opinionated, so teams should experience them before they are
enforced. See `references/enforcement-patterns.md` for exact wiring (Husky, Claude Code
settings.json, `pre-commit` framework, GitHub Actions).

## Conflict Resolutions — Explicit Decision Rules

The four principles contradict each other in specific situations. These are the resolutions; apply
them rather than improvising.

**C1 — Simplicity (#2) vs. Surgical Changes (#3): the drive-by cleanup urge.**
You see ugly, over-abstracted code next to your fix. Simplifying it satisfies #2 and violates #3.
→ **#3 wins inside the diff.** Ship the surgical change; record the simplification opportunity as a
one-line mention to the user, not as a change. Rationale: a drive-by refactor silently expands the
diff under review, and the "improvement" is untested by the task at hand. The mention preserves the
#2 finding without paying that cost. Escalation: if the user says "refactor this file" or "clean up
this module," #3 is explicitly relaxed and broader changes are in scope.

**C2 — Think Before Coding (#1) vs. "don't block, just do it" autonomy.**
Principle #1 says ask when ambiguous; an autonomous workflow says proceed without permission.
→ **Surface, don't stall.** State the interpretation you are adopting as an explicit default
("Assuming JSON to a paginated admin endpoint — say the word and I'll switch"), do the work, and
leave the alternative interpretations visible. Ask an actual question only when the interpretations
diverge in *outcome*, not in style. Never silently pick among interpretations that change behavior,
security scope, or data exposure (e.g. "export user data" — scope must be confirmed).

**C3 — Goal-Driven Execution (#4) vs. finite time.**
Looping "until verified" can burn a session on a trivial task.
→ **Verification must be proportional to the change.** A 3-line fix needs one concrete check (a
test, a command, a stated observation). A 200-line feature needs per-step verification plus a final
end-to-end check. If you cannot state a check that would fail if the work were wrong, you do not yet
understand the task — go back to #1.

**C4 — "Match existing style" (#3) vs. ugly existing style.**
→ **Match it anyway.** Consistency beats your taste in a diff that someone else has to review. If
the style is genuinely broken (e.g. a bug the style causes), that is a new finding to mention, not a
silent fix.

**C5 — Simplicity (#2) relaxed.** When the user *explicitly* asks for an abstraction, configuration,
or extensibility, build it — "no premature abstraction" does not mean "no abstraction ever." The
word "explicitly" is load-bearing: inferred future needs do not count.

**C6 — When to relax all four.** Unambiguous, self-contained one-liners ("add a `return` on line
42", "rename this variable"). Apply judgment; full rigor on a typo fix is itself over-engineering.

## Step-by-Step Procedure

### Before you write code

1. Write down the request in your own words. Note anything you had to infer.
2. List assumptions explicitly. Where 2+ interpretations diverge in outcome, present them (C2).
3. Run `assumption_linter.py` on your plan if the request was vague or the plan is long:
   `python3 scripts/assumption_linter.py plan.md`
4. Score the plan: `python3 scripts/goal_verifier.py plan.md` — every step should reach
   `reasonable` (2/3) or better, and the plan must end in a final verification step.

### While you write

5. Write the minimum that solves the stated problem. Defer abstraction until a second caller exists.
6. Touch only lines that trace to the request. Fight the urge to improve adjacent code (C1).

### Before you commit

7. `git add` the change.
8. Simplicity check on changed files:
   `python3 scripts/complexity_checker.py <changed-files> --threshold strict` (use `medium` on
   legacy, `relaxed` on code you must not rewrite).
9. Diff noise check: `python3 scripts/diff_surgeon.py`
10. Read the diff yourself and apply the four manual questions:
    - #1 Were any interpretations picked silently?
    - #2 Are there abstractions with one caller? Classes that could be functions?
    - #3 Does every changed line trace to the request?
    - #4 Is there evidence the work was verified — a test, a command, an observation?
11. Fix the findings, re-run, then commit.

Or let the agent do steps 8–10: dispatch `karpathy-reviewer`, or run `/karpathy-check`.

## Output Format

The review agent and `/karpathy-check` both produce this report. Use the same shape when reviewing
manually so results are comparable across runs:

```markdown
## Karpathy Review — <date>

### Tool Results
- Complexity: <score>/100 (<N> findings, threshold: <strict|medium|relaxed>)
- Diff Noise: <ratio>% (<CLEAN|NOISY|VERY_NOISY>)
- Assumptions: <N> findings (<CLEAN|REVIEW|CLARIFY>)
- Goal verification: <score>/<max> (<percentage>%, <STRONG|WEAK|MISSING>)

### Principle-by-Principle
#### #1 Think Before Coding
- [PASS/WARN] <specific observation or "no hidden assumptions detected">
#### #2 Simplicity First
- [PASS/WARN] <specific observation>
#### #3 Surgical Changes
- [PASS/WARN] <specific lines cited>
#### #4 Goal-Driven Execution
- [PASS/WARN] <verification evidence>

### Verdict: <PASS / PASS WITH WARNINGS / NEEDS WORK>

### Specific fixes (if any)
1. <file:line — what to change and why>
```

Review rules that make the report useful: **cite specific lines** ("line 42: comment changed in an
untouched function", not "the diff has noise"); **don't re-run the user's task** — you review, you
do not implement; **be proportional** — a typo fix does not need the rigor of a 200-line feature;
**run the tools**, don't skip them — manual judgment supplements them, it does not replace them.

## The 80/20 of Enforcement

If you adopt only ONE principle, adopt **#3 Surgical Changes** — it is the most measurable (diff
analysis), the most commonly violated (LLMs love to "improve" things), and the easiest to check
(does the diff contain lines unrelated to the task?).

If you adopt TWO, add **#2 Simplicity First** — overcomplexity is the second-most-common failure
and the most expensive to fix, because you ship the abstraction debt and then maintain it forever.

## Anti-Pattern Quick-Reference

| Situation | Principle | Action |
|---|---|---|
| Ambiguous requirement | #1 Think | List interpretations, ask |
| "I need a class for this" | #2 Simplicity | Can it be a function? |
| "While I'm here, I'll fix this too" | #3 Surgical | Mention it, don't fix it |
| "This should work" | #4 Goals | What test proves it? |
| User explicitly asked for abstraction | #2 relaxed | Build the abstraction |
| User said "refactor this file" | #3 relaxed | Broader changes are OK |
| One-liner fix, obvious correctness | all relaxed | Use judgment |

Eight before/after examples (scope and interpretation assumptions, over-abstraction, speculative
features, drive-by refactoring, style drift, vague vs. concrete plans, missing final verification)
are in `references/anti-patterns.md`. Use them to calibrate your reviews.

## Scripts

All four are Python stdlib-only (no dependencies beyond the interpreter). Run with `--help`, or
`--json` for machine-readable output.

| Script | Principle | What it detects | Example |
|---|---|---|---|
| `scripts/complexity_checker.py` | #2 | Over-engineering: high cyclomatic complexity, class density, deep nesting, long functions, import coupling, premature ABC/Protocol | `python3 scripts/complexity_checker.py src/ --threshold strict --json` |
| `scripts/diff_surgeon.py` | #3 | Diff noise: comment-only changes, whitespace, docstrings on unchanged functions, quote-style swaps | `python3 scripts/diff_surgeon.py --diff HEAD~1..HEAD` |
| `scripts/assumption_linter.py` | #1 | Hidden assumptions in a plan: "just", "obviously", "should work", vague verbs, unscoped users, plan blocks with no verification | `echo "I'll just export all user data" \| python3 scripts/assumption_linter.py -` |
| `scripts/goal_verifier.py` | #4 | Weak success criteria: plans with no per-step verification, no final end-to-end check | `python3 scripts/goal_verifier.py plan.md --json` |

Known fixture outputs for all four are in `expected_outputs/` — regenerated from real runs, so you
can diff against them to spot regressions in the tools themselves.

**Heuristic limits, stated honestly:** these are pattern matchers, not proof engines. False
positives are expected and are the point — the tools exist to trigger a conversation about the
code, not to render a verdict. `complexity_checker.py` measures indentation as a nesting proxy and
splits functions by indentation heuristics, so decorated or unusual layouts can miscount.
`diff_surgeon.py` has no notion of intent, so an intentional comment rewrite is flagged the same as
a drive-by one. `assumption_linter.py` will flag the word "just" in prose that genuinely is simple.
Read findings as questions, not as defects.

## Sub-Agent, Command, and Hook

- **`karpathy-reviewer`** (`agents/karpathy-reviewer.md`) — runs the tools and applies the four
  manual judgments to a diff, producing the report above. Dispatch it before committing, on
  "karpathy check", "review my diff", or via the command.
- **`/karpathy-check`** (`commands/karpathy-check.md`) — one-command review of staged changes, or
  `--last-commit` for the most recent commit. Dispatches the agent.
- **`hooks/karpathy-gate.sh`** — non-blocking pre-commit / PostToolUse gate: runs
  `complexity_checker.py` (medium) and `diff_surgeon.py` over staged files and prints warnings. It
  exits 0 always — awareness, not enforcement. Wire via Husky, `.claude/settings.json`, or the
  `pre-commit` framework as shown in `references/enforcement-patterns.md`.

## References

- `references/karpathy-principles.md` — the source quotes, deeper context, and when to relax each
  principle. Includes the local verification that the post ID dates the source to January 2026.
- `references/anti-patterns.md` — 8 before/after examples plus the decision table above.
- `references/enforcement-patterns.md` — the four enforcement levels with exact wiring for Husky,
  Claude Code hooks, `pre-commit`, and GitHub Actions, plus team-adoption guidance.

## Cross-Tool Compatibility

Installs as a plugin for Claude Code. For other tools, the principles are tool-agnostic and the
scripts are pure stdlib — copy the principles into the tool's schema file and point it at
`scripts/`:

| Tool | Schema file |
|---|---|
| Claude Code | `CLAUDE.md` (auto-loaded by plugin) |
| Codex CLI | `AGENTS.md` |
| Cursor | `AGENTS.md` or `.cursorrules` |
| Antigravity / OpenCode / Gemini CLI | `AGENTS.md` |

## Confidence & Unverified Claims

**High confidence.** All four scripts were executed against live fixtures during consolidation and
produce the outputs recorded in `expected_outputs/`. The tools behave as documented. The four
principles and the quotes are attributed to a specific public post whose ID decodes to
2026-01-26, consistent with the January 2026 attribution in the source skill. The enforcement
levels are a coherent, ordered ladder with concrete wiring for each.

**Medium confidence.** The conflict resolutions C1–C6 are reasoned, not measured: they are
internally consistent and match what a senior reviewer would enforce, but no data shows they
improve outcomes over the alternatives. The `strict` / `medium` / `relaxed` thresholds in
`complexity_checker.py` are tuned-by-convention numbers, not calibrated against a defect corpus —
expect to adjust them per codebase. The "~20 lines changed" non-triviality cutoff is a heuristic.

**Low confidence / explicitly not verified.** The enforcement-effectiveness percentages
(~60% / ~85% / ~95% / ~99%) in `references/enforcement-patterns.md` are author heuristics with no
telemetry behind them; they have been labelled as such and should be read as an ordering
(each level catches strictly more than the one before), not as SLAs. The "LLMs overcomplicate
because training data contains enterprise patterns applied at inappropriate scale" explanation in
`references/karpathy-principles.md` is a plausible mechanism, not an established finding. No web
search was performed for this consolidation — the post-date claim was verified by decoding the
snowflake ID locally, which is strong evidence but not a live fetch of the post.

## Related Skills (chains via `context: fork`)

- **`code-reviewer`** — broader code review. This skill focuses specifically on the four
  LLM-coding pitfalls; use it for the general case, use this one when the question is "did the LLM
  overcode / wander / assume."
- **`self-eval`** — honest quality scoring after completing work; pairs naturally with Principle #4.
