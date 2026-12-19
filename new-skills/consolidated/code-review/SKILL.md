---
name: code-review
description: "Use when reviewing code, pull requests, merge requests, or diffs — adversarial code review, automated quality-metric review, and PR blast-radius/security review. Invoke when the user asks to review a PR/MR, check code quality, catch bugs in a diff, assess blast radius, scan a diff for security issues, or decide whether to approve/merge changes."
version: 1.0.0
category: engineering
source_skills:
  - adversarial-reviewer
  - code-reviewer
  - pr-review-expert
---

# Code Review

Comprehensive code review for diffs, pull requests, merge requests, and standalone
source files. Three independent review modes, each inherited from a distinct
methodology. They disagree in vocabulary and emphasis; this skill reconciles them
explicitly rather than blending them into mush.

---

## When to use

- Before merging any PR/MR that touches shared libraries, APIs, or DB schema.
- A PR is large (>200 lines changed) and needs structured review.
- A change is security-sensitive (auth, payments, PII handling, prompt-handling
  paths, agent tool calls).
- The user asks "is this code any good?" about a file, module, or branch.
- Onboarding a contributor whose PR needs thorough feedback.
- After an incident — proactively review similar PRs.
- CI gate: a repeatable, scriptable quality bar for every incoming change.

**Do not use this for style-only feedback.** Formatting, import ordering, and
naming convention belong to the linter/formatter (see *Conflict C* below).

---

## Modes / frameworks

Three modes. **Pick one per review; do not run all three on the same diff unless
the user asks.** Each is credited to its source skill.

### Mode A — Adversarial Persona Review
*Source: `adversarial-reviewer`*

Review by cycling distinct hostile personas over the same diff. The point is to
break the self-review trap: the author's own mental model is the thing being
attacked, so each persona is given a *different* blind spot to exploit.

Personas:
- **The Saboteur** — "How do I make this fail in production without anyone
  noticing until it's too late?" Looks for silent failure paths, swallowed
  errors, retry storms, partial writes, cache invalidation gaps.
- **The New Hire** — "I have been here two weeks and I do not understand this."
  Looks for missing context, implicit assumptions, misleading names, comments
  that explain *what* instead of *why*.
- **The Security Auditor** — "What is the exploit?" Looks for injection,
  auth bypass, secret exposure, unsafe deserialization, trust-boundary crossings.

Hard rule of this mode: **every persona must find at least one issue.** A persona
that reports "looks fine" has not finished. If a persona genuinely cannot find a
defect, it must name the single assumption it was *closest* to breaking and say
what evidence would confirm it holds.

Severity levels:
| Level | Meaning |
|---|---|
| CRITICAL | Exploitable, data-losing, or breaks a contract other code depends on |
| WARNING | Likely bug or maintainability hazard under realistic conditions |
| NOTE | Minor; correctness-neutral |

**Promotion rule:** a finding flagged by **2+ personas is promoted one level**.
(NOTE→WARNING, WARNING→CRITICAL.) This is the mode's core signal — independent
convergence from different blind spots is stronger evidence than any single hit.

Verdicts:
- **BLOCK** — 1+ CRITICAL finding
- **CONCERNS** — no CRITICAL, but 2+ WARNING
- **CLEAN** — only NOTE-level findings

Self-review trap breakers (use when the reviewer is also the author):
1. Read the diff bottom-to-top. Unfamiliar order defeats pattern-completion.
2. State the intended contract of each function *before* reading its body.
3. Assume every variable can be null, NaN, empty, or an adversarial value.
4. Assume every external call can fail, hang, or return a wrong shape.
5. Ask: *If I deleted this change entirely, what would break?* (Answers reveal
   whether the change is load-bearing or decorative.)

Anti-patterns of this mode (avoid): LGTM verdicts, cosmetic-only findings,
pulling punches, restating the diff back, ignoring test gaps, reviewing only the
changed lines without their callers.

### Mode B — Metric-Script Review
*Source: `code-reviewer`*

Objective, scriptable, repeatable. Runs static analysis and complexity scoring,
then issues a verdict driven by numbers rather than narrative. Use when the
review must be uniform across many PRs (CI gate, team scaling, onboarding bar).

Scripts (in `scripts/`, self-contained copies):
- `scripts/pr_analyzer.py` — parse a diff, list changed files, hunk stats, and
  per-file churn.
- `scripts/code_quality_checker.py` — complexity and structure metrics against
  the thresholds below.
- `scripts/review_report_generator.py` — assemble the findings into the report
  format in *Output*.

Thresholds (the skill's configured bar — tune per repo, see *Confidence*):
| Metric | Threshold |
|---|---|
| Function length | > 50 lines = flag |
| File length | > 500 lines = flag |
| Class method count | > 20 methods = "god class" |
| Parameter count | > 5 = flag |
| Nesting depth | > 4 levels = flag |
| Cyclomatic complexity | > 10 branches = flag |

Complexity score 0–100 (higher = better). Verdict by score:
| Score | Condition | Verdict |
|---|---|---|
| ≥ 90 | no high-severity findings | Approve |
| 75–89 | ≤ 2 high-severity findings | Approve with suggestions |
| 50–74 | — | Request changes |
| < 50 | or any critical finding | Block |

References: `references/code_review_checklist.md` (pre-review, correctness,
security, performance, maintainability, testing, documentation, and
language-specific checks, plus a "When to Block" list),
`references/coding_standards.md`, `references/common_antipatterns.md`.

### Mode C — PR Blast-Radius Review
*Source: `pr-review-expert`*

Review that starts from *who else breaks*, not from *what changed*. Best for
shared libraries, service boundaries, and schema-touching changes in a real
codebase with a git remote.

Diff acquisition:
```bash
PR=123
gh pr view $PR --json title,body,labels,milestone,assignees | jq .
gh pr diff $PR --name-only
gh pr diff $PR > /tmp/pr-$PR.diff
# GitLab: glab mr view $MR --output json ; glab mr diff $MR > /tmp/mr-$MR.diff
```

Blast radius severity:
| Rating | Applies to |
|---|---|
| CRITICAL | Shared library, DB model, auth middleware, API contract |
| HIGH | Service used by >3 others; shared config; env vars |
| MEDIUM | Single-service internal change; utility function |
| LOW | UI component, test file, docs |

Blast-radius tracing:
```bash
# Who imports the changed module?
grep -r "from ['\"].*changed-module['\"]" src/ --include="*.ts" -l
grep -r "require(['\"].*changed-module" src/ --include="*.js" -l
grep -r "from changed_module import\|import changed_module" . --include="*.py" -l
# Does the change span services?
gh pr diff $PR --name-only | cut -d/ -f1-2 | sort -u
# Shared contracts?
gh pr diff $PR --name-only | grep -E "types/|interfaces/|schemas/|models/"
```

Security scan (against the diff file):
```bash
DIFF=/tmp/pr-$PR.diff
grep -n "query\|execute\|raw(" $DIFF | grep -E '\$\{|f"|%s|format\('          # SQL interpolation
grep -nE "(password|secret|api_key|token|private_key)\s*=\s*['\"][^'\"]{8,}" $DIFF
grep -nE "AKIA[0-9A-Z]{16}" $DIFF                                            # AWS key
grep -nE "jwt\.sign\(.*['\"][^'\"]{20,}['\"]" $DIFF
grep -n "dangerouslySetInnerHTML\|innerHTML\s*=" $DIFF                       # XSS
grep -n "bypass\|skip.*auth\|noauth\|TODO.*auth" $DIFF
grep -nE "md5\(|sha1\(|createHash\(['\"]md5|createHash\(['\"]sha1" $DIFF
grep -nE "\beval\(|\bexec\(|\bsubprocess\.call\(" $DIFF
grep -n "__proto__\|constructor\[" $DIFF
grep -nE "path\.join\(.*req\.|readFile\(.*req\." $DIFF                       # traversal
```

Breaking-change detection:
```bash
grep "^-" $DIFF | grep -E "router\.(get|post|put|delete|patch)\("            # removed routes
grep "^-" $DIFF | grep -E "^-\s*(export\s+)?(interface|type) "               # removed types
grep -E "DROP TABLE|DROP COLUMN|ALTER.*NOT NULL|TRUNCATE" $DIFF
grep "DROP INDEX\|remove_index" $DIFF
grep "^+" $DIFF | grep -oE "process\.env\.[A-Z_]+" | sort -u                 # new env vars
grep "^-" $DIFF | grep -oE "process\.env\.[A-Z_]+" | sort -u                 # removed env vars
```

Coverage delta:
```bash
CHANGED_SRC=$(gh pr diff $PR --name-only | grep -vE "\.test\.|\.spec\.|__tests__")
CHANGED_TESTS=$(gh pr diff $PR --name-only | grep -E "\.test\.|\.spec\.|__tests__")
LOGIC_LINES=$(grep "^+" $DIFF | grep -v "^+++" | wc -l)
```

Coverage-delta rules: new public function without tests → flag. Deleted tests
without deleted code → flag. Auth/payments paths → demand high coverage (see
*Conflict D*). Migrations must be reversible (have a down/rollback).

Performance scan:
```bash
grep -n "\.find\|\.findOne\|\.query\|db\." $DIFF | grep "^+" | head -20      # then check for loops
grep -n "while (true\|while(true" $DIFF | grep "^+"
grep -n "await.*await" $DIFF | grep "^+" | head -10                          # sequential awaits
grep -n "new Array([0-9]\{4,\}\|Buffer\.alloc" $DIFF | grep "^+"
```

Full checklist: 30+ items in *Scope & Context / Blast Radius / Security / Testing
/ Breaking Changes / Performance / Code Quality*. See
`references/code_review_checklist.md`.

---

## Conflict resolutions (decision rules)

### Conflict A — Three incompatible verdict vocabularies
The three modes use different words for the decision: Mode A says
BLOCK/CONCERNS/CLEAN, Mode B says Approve/Approve-with-suggestions/Request
changes/Block, Mode C writes MUST FIX / SHOULD FIX / SUGGESTIONS / LOOKS GOOD.

**Resolution (high confidence).** All three are kept — they are different
instruments, not three spellings of one. Mode A is a *judgement about defects*,
Mode B is a *numeric gate*, Mode C is a *prioritized action list*. Report in the
mode's native vocabulary, then append this crosswalk so a human reader can map:

| Mode A (persona) | Mode B (metric) | Mode C (blast radius) |
|---|---|---|
| CRITICAL | Block (<50 or critical) | MUST FIX |
| WARNING | Request changes (50–74) | SHOULD FIX |
| NOTE | Suggestion (75–89) | SUGGESTIONS |
| CLEAN | Approve (≥90) | LOOKS GOOD |

**Decision rule:** use Mode A when you can read the code and judgement matters.
Use Mode B when uniformity across many PRs matters. Use Mode C when the change
touches a shared library, service boundary, or schema. When two modes disagree,
the *more severe* verdict wins and the disagreement is reported explicitly —
reviewer optimism is the known failure direction.

### Conflict B — "Every persona must find at least one issue"
Mode A mandates a finding per persona. Vulnerability-hunted: the rule's purpose
is to prevent the reviewer from coasting to an LGTM, and it works. Its failure
mode is *padding* — a persona that invents a NOTE-level complaint to satisfy the
quota, which trains readers to ignore NOTEs and dilutes the promotion rule.

**Resolution (medium confidence).** Keep the mandate, keep its documented escape
hatch, and add a guard:
- If a persona finds nothing, it must name the **single most fragile assumption**
  in the change and the evidence that would confirm or break it. That is a
  legitimate finding and is counted as one.
- A persona may **not** report a finding it cannot express as a concrete failure
  scenario. "This could be cleaner" is not a finding.
- If two or more consecutive personas produce only restated-diff observations,
  stop and say so: the diff may genuinely be low-risk, and the review should say
  that plainly rather than manufacture noise.

### Conflict C — Should the review cover style?
Mode B flags structural metrics (function length, nesting, god classes) while its
own anti-pattern list warns against cosmetic-only review. Surface-level this
reads as a contradiction.

**Resolution (high confidence).** Both are conditionally true, and the line is
*behavioral consequence*:
- **Structural and maintainability metrics are in scope.** A 600-line function
  with 6 levels of nesting has a demonstrable bug-hiding and change-cost
  consequence. Flag it.
- **Cosmetic formatting is out of scope.** Indentation, quote style, import
  ordering, trailing commas — these are the linter/formatter's job, and
  restating them burns the reviewer's credibility on substance.
- **Decision rule:** ask "does this change what the code *does* or what the next
  engineer *must understand*?" If neither, defer to the linter.

### Conflict D — "Auth/payments paths require 100% coverage"
Mode C states this as a rule. It is defensible as an aspiration but is not
sourced to any standard, and 100% line coverage does not equal 100% path or
branch coverage.

**Resolution (medium confidence).** Keep the intent, drop the absolute. Report
coverage for auth/payment paths as a **gap analysis** ("these branches in the
auth flow have no test that reaches them"), which is actionable, rather than a
percentage demand, which is not. Treat the ">5% coverage drop → block" rule the
same way: a sharp unexplained drop is a *signal to investigate*, not an automatic
block.

---

## Step-by-step procedure

1. **Acquire the diff.** For a PR/MR, fetch with `gh`/`glab` (Mode C commands).
   For local work, `git diff` against the base branch. For a whole file, read it.
2. **Choose the mode** using Conflict A's decision rule. State the choice and why.
3. **Orient before judging.** Read the PR title/body for intent. Identify the
   change's stated purpose — a review without intent is a style audit.
4. **Blast-radius pass** (always, in every mode): what else imports or depends on
   the changed code? What contract does it carry?
5. **Execute the mode.** Personas in rotation (A); scripts + thresholds (B);
   grep batteries + checklist (C).
6. **Cross-check the tests.** Do the tests actually assert the new behavior, or
   do they just call the code? Are error paths covered, not just the happy path?
7. **Deduplicate and rank.** Same finding from 2+ personas → promote (Mode A).
   Then sort MUST FIX → SHOULD FIX → SUGGESTIONS.
8. **Write the verdict** in the mode's native vocabulary plus the crosswalk.
9. **Note what you did not or could not verify.** Unrun tests, unreachable
   branches, environment you could not reproduce — list them explicitly. A review
   that hides its own blind spots is the failure mode this skill exists to break.

---

## Output format

```
## Code Review: [PR title / file] (#NUMBER or branch)

Mode: [A — Adversarial Persona | B — Metric-Script | C — PR Blast-Radius]
Blast Radius: [CRITICAL|HIGH|MEDIUM|LOW] — [one-line why]
Security: [N findings, severities]
Tests: [coverage delta / gap analysis]
Breaking Changes: [list or "None detected"]
Verdict: [mode-native verdict]  (crosswalk: [equivalent in other vocabularies])

--- MUST FIX (Blocking) ---
1. [File:line] [Title]
   [What breaks, concretely.]
   Fix: [specific remedy.]

--- SHOULD FIX (Non-blocking) ---
2. ...

--- SUGGESTIONS ---
3. ...

--- LOOKS GOOD ---
- [Specific praise. Not filler — name the technique that worked.]

--- NOT VERIFIED ---
- [What this review could not confirm and how to confirm it.]
```

---

## Confidence & unverified claims

- **Thresholds and weights are configured, not canonical.** The >50-line
  function, >500-line file, >20-method class, >5 params, >4 nesting, >10
  complexity, the 0–100 score banding, and the 75/50 cutoffs are the source
  skill's chosen bar. They are reasonable defaults, widely echoed, but no
  industry standard specifies them. Tune per repo and say so when you do.
- **The security grep patterns are signature-matching, not semantics.** They
  produce false positives (a string literal containing `AKIA...` in a test) and
  false negatives (novel injection shapes). Every hit needs a human read before
  it becomes a finding.
- **`gh`/`glab` commands assume an authenticated CLI with repo access.** In any
  environment without that, fall back to `git diff` and local analysis; do not
  present the fetch step as universally available.
- **Coverage-delta rules (100% for auth/payments, >5% drop → block) are the
  source skill's policy, not a standard.** See Conflict D — they are reported as
  signals, not absolute gates.
- **The promotion rule (2+ personas → promote one level) is a heuristic.** It
  can be gamed by personas sharing a blind spot; it is a tiebreaker, not proof.
- **Scripts are advisory.** They were copied unchanged from the source skills.
  Their complexity heuristics are approximate; treat their output as a triage
  list to read, not a verdict to obey. Verify a script exists and runs in the
  target repo before depending on its numbers.
