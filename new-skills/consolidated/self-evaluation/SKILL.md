---
name: self-evaluation
description: >-
  Score the quality of work just completed in THIS session with a calibrated,
  defensible self-assessment instead of a default 4/5. Use when: you finished a
  task, feature, bug fix, refactor, or work session and want an honest rating;
  someone says "how well did I do", "rate my work", "was that good work",
  "evaluate the work we just did", "score this session", "self-eval", "did I do
  a good job", "be honest about how that went", or "how would you grade that".
  Separates task ambition from execution quality, locks the composite in a
  lookup matrix the model cannot override, forces a devil's advocate pass, and
  persists scores across sessions to detect inflation and drift.
version: 1.0.0
license: MIT
metadata:
  category: Engineering / Quality
  domain: agents / claude-code
  source: self-eval
  merged_from:
    - self-eval
  source_tier: STANDARD
  dependencies: none (prompt-only; optional stdlib script for history)
  sibling_boundaries:
    - agent-eval-ranking (ranks MULTIPLE parallel agents' results by metric or
      LLM judge to pick a winner; this skill rates ONE session's own work)
    - autoresearch-experiment / autonomous-optimization-loop (metric-driven
      optimization experiments against a target file; this skill scores work
      qualitatively and runs no iteration loop)
    - cli-eval (omniroute CLI benchmark suites for model comparison; this skill
      is not a benchmark harness and emits no cross-model scorecard)
  updated: 2026-09-20
---

# Self-Evaluation: Calibrated Work Scoring

**Reasoning effort: maximum** — rate axes deliberately; do not blurt a number.

Produce an honest, defensible rating of work just completed in this session.
Replaces the default tendency to rate everything 4/5 with a two-axis model, a
mandatory devil's advocate pass, and cross-session anti-inflation detection.

The core insight, stated as motivation and **not** as a measured finding: a
single-axis score conflates *how hard the task was* with *how well it was done*,
which collapses toward a flattering middle. Separating the two axes and reading
the composite from a fixed matrix removes the room to negotiate the number.

## When to Use

- Work was completed in this session (feature, bug fix, refactor, migration,
  investigation, document, plan) and you want a real quality rating.
- The user asks for a judgment on how the work went, explicitly or implicitly
  ("was that any good?", "be honest").
- You suspect a session is being graded generously and want a calibrated
  second look before reporting success to the user.
- Before a handoff, commit, or "done" claim where an honest quality read
  should precede the announcement.

**When NOT to use** — these belong to sibling skills, do not duplicate:
- Ranking several agents' outputs against each other → `agent-eval-ranking`.
- Running a numeric eval command / benchmark to pick a winner → `agent-eval-ranking` or `cli-eval`.
- Setting up or resuming a metric-optimization experiment → `autoresearch-experiment`.
- Adversarial review of a *plan's assumptions* before execution → `assumption-stress-test` / `plan-premortem`.

## Modes

| Mode | Purpose | Emits a number? | Uses history? |
|---|---|---|---|
| `score` (default) | Full two-axis evaluation of this session's work | yes, matrix-locked | yes (read + write) |
| `trend` | Review accumulated score history for inflation, deflation, drift | no | yes (read only) |
| `redteam` | Adversarial-only critique of a deliverable, when a score is not wanted or would be misused | no | no |

Choose `score` unless the user explicitly asks for a critique without a grade,
or asks about history/trends. All three modes share the devil's advocate
discipline; only `score` runs the matrix and persists a record.

---

## Framework A — Two-Axis Model (modes `score`)

Score on two **independent** axes, then combine through the matrix. Never pick
a number first and rationalize backward: rate each axis separately, then read
the matrix.

### Axis 1 — Task Ambition (what was attempted)

Rate the difficulty and risk of what was worked on. **Not** how well it went.

- **Low (1)** — Safe, familiar, routine. No real risk of failure. Minor config
  changes, simple refactors, copy-paste with small modifications, tasks you
  were confident you'd complete before starting.
- **Medium (2)** — Meaningful work with novelty or challenge. Partial failure
  was possible. New feature implementation, integrating an unfamiliar API,
  architectural changes, debugging a tricky issue.
- **High (3)** — Ambitious, unfamiliar, or high-stakes. Real risk of complete
  failure. Building from scratch in an unfamiliar domain, complex system
  redesign, performance-critical optimization, shipping to production under
  pressure.

### Axis 2 — Execution Quality (how well it was done)

Rate the quality of the actual output, independent of how ambitious the task was.

- **Poor (1)** — Major failures, incomplete, wrong output, or abandoned
  mid-task. The deliverable doesn't meet its own stated criteria.
- **Adequate (2)** — Completed but with gaps, shortcuts, or missing rigor. Did
  the thing, left obvious improvements on the table.
- **Strong (3)** — Well-executed, thorough, quality output. No obvious
  improvements left undone given the scope.

### Composite Score Matrix

|                         | Poor Exec (1) | Adequate Exec (2) | Strong Exec (3) |
|-------------------------|:---:|:---:|:---:|
| **Low Ambition (1)**    |  1  |  2  |  2  |
| **Medium Ambition (2)** |  2  |  3  |  4  |
| **High Ambition (3)**   |  2  |  4  |  5  |

**Read the matrix, don't override it.** The composite is your score.

Properties (verified by full enumeration of the 9 cells — all five scores are
reachable, none contradictory):
- Low ambition **caps at 2**. Safe work done perfectly is still safe work.
- A **5 requires both** high ambition and strong execution. It should be rare.
- High ambition + poor execution = **2**. Bold failure hurts.
- The modal honest score for solid professional work is **3** (medium
  ambition, adequate execution).

## Framework B — Devil's Advocate (all modes, MANDATORY)

Before any final judgment, write **all three** of these:

1. **Case for LOWER** — Why might this deserve less? What was easy, what was
   avoided, what was less ambitious than it appears? Would a skeptical reviewer
   agree with the axis ratings?
2. **Case for HIGHER** — Why might this deserve more? What was genuinely
   challenging, surprising, or exceeded the original plan?
3. **Resolution** — If either case shows a mis-rated axis, re-rate the axis and
   recompute. Then state the final judgment in 1-2 sentences that address at
   least one point from each case.

If the devil's advocate is under three sentences total, you are not engaging
with it. Try harder.

## Framework C — Anti-Inflation & Persistence (modes `score`, `trend`)

History file: `.self-eval-scores.jsonl` in the working directory. One JSON
object per line, exact format:

```json
{"date":"YYYY-MM-DD","score":N,"ambition":"Low|Medium|High","execution":"Poor|Adequate|Strong","task":"1-sentence summary"}
```

Read the last 5 scores before finalizing. With 5 or more records, classify a
run of 4+ identical scores by the value repeated:

| Repeated value | Signature | Meaning |
|---|---|---|
| 4 or 5 | **INFLATION** | Anchoring high. Demand concrete justification for both axis ratings. |
| 3 | **BASELINE** | Expected for solid routine work — **not** an inflation signal. Instead check whether ambition ratings are drifting downward to keep the composite at 3. |
| 1 or 2 | **DEFLATION** | Anchoring low. Check whether ambition is under-rated relative to the risk actually taken. |

With fewer than 5 records, clustering cannot be tested — say so explicitly and
fall back to the **outsider check**: *would an outside observer rate this work
the same way I am about to?* Do not silently skip the check.

A second signal, **drift**: if 2+ of the last 5 records are High ambition and
all score 3 or below, execution is not keeping pace with ambition — or ambition
is being over-rated to protect the number.

---

## Conflict Resolutions (binding decision rules)

These are the ambiguities inside the source skill, resolved explicitly. Apply
them as written; do not re-litigate mid-scoring.

**CR-1 — Is ambition objective or subjective?** The axis text says rate the
difficulty of the work; the self-check says high confidence caps ambition.
*Resolution:* ambition is **ex-ante risk of failure for a competent
practitioner in this context** — an objective property of the task, not of your
mood. The confidence self-check is a **one-way cap**: prior confidence rules
out High, but prior *un*confidence alone does not establish High (an unfamiliar
task can still be objectively easy). When the two disagree, rate by objective
difficulty and name the disagreement in the ambition justification.

**CR-2 — "The matrix cannot be overridden" vs "the devil's advocate can change
the score."** *Resolution:* there is no contradiction once the order is fixed.
The pipeline is **axes → devil's advocate (may revise axes, with stated
reasons) → matrix (locked) → score**. The only legitimate route to a different
score is re-rating an axis with a reason. You may never edit the composite
directly, and never after reading the matrix.

**CR-3 — "The most common honest score is 3" vs "4-of-5 identical scores is a
warning."** The raw rule flags honest 3s, which the model itself calls the modal
honest score — a built-in false positive. *Resolution:* classify by the
repeated value per the table above. Repeated 3s raise a *baseline* note, never
an inflation warning. Only 4-5 clustering is an inflation signature.

**CR-4 — Where does the history file live?** The source says "current working
directory", which inside a repo means an untracked file appears in `git status`.
*Resolution:* default to `.self-eval-scores.jsonl` in the cwd, because the
anti-inflation check is keyed to that exact path and redirecting would break
cross-session continuity. If the cwd is not yours to pollute, set
`SELF_EVAL_SCORES` to an absolute path (or use `~/.claude/self-eval-scores.jsonl`)
and keep it stable — a moved file is a lost history. Do not add the default
filename to a repo's `.gitignore` silently; if the user cares, tell them.

**CR-5 — How harsh should the model be on itself?** The skill's own examples
drop execution for narrow fixes. *Resolution:* rate execution against the
deliverable's **stated scope**, not against an idealized reimplementation. "A
more thorough fix would address the pattern, not the instance" is a legitimate
Adequate rating — but if the scope *included* the general class of bug, it is
Poor, not Adequate.

**CR-6 — No arguments at all.** *Resolution:* review the full conversation
history, identify what was accomplished, summarize it in one sentence, then
score that. If nothing was accomplished, ambition is whatever the attempt
warranted and execution is Poor — do not inflate a null session to 3.

---

## Step-by-Step Procedure

**Mode `score`**

1. **Scope.** Read `$ARGUMENTS`. If absent, review the conversation and write a
   one-sentence summary of what was attempted. If multiple distinct pieces of
   work happened, either evaluate the largest one and name the others, or
   evaluate the session as a whole — say which you chose.
2. **History read.** Check `.self-eval-scores.jsonl` (or `$SELF_EVAL_SCORES`).
   If present, read the last 5 scores and run the CR-3 classification now, so
   the clustering result can inform your axis ratings rather than just
   decorate the end. Optional: `python3 scripts/score_history.py report --file <path>`.
3. **Rate ambition.** Objective ex-ante risk (CR-1). Write the label plus a
   one-sentence justification naming the concrete difficulty or its absence.
4. **Rate execution.** Against stated scope (CR-5). Label plus one-sentence
   justification.
5. **Devil's advocate.** All three parts (Framework B), at least three
   sentences. Revise axes if a case lands (CR-2).
6. **Matrix.** Read the composite from the matrix. Do not round, do not hedge,
   do not "call it a 3.5".
7. **Write the record.** Append the JSONL line to the history file. Optional:
   `python3 scripts/score_history.py append --score N --ambition X --execution Y --task "..."`.
8. **Present.** Use the output format below. If the signature was INFLATION or
   DEFLATION, the warning line appears in the output.

**Mode `trend`** — read the history, run the CR-3 classification and the drift
check, and report the trajectory (last N scores, signature, drift, and one
sentence on whether recent work is getting more ambitious, better executed, or
neither). Emit no score. If the file is missing or has under 5 records, say so
and stop.

**Mode `redteam`** — skip the axes and the matrix. Run Framework B against the
deliverable as a skeptical external reviewer, then list the concrete changes a
demanding reviewer would require before calling it Strong. Explicitly do not
produce a number and say why ("no score by request").

---

## Output Format

### Mode `score`

```markdown
## Self-Evaluation

**Task:** [1-sentence summary of what was attempted]
**Ambition:** [Low/Medium/High] — [1-sentence justification]
**Execution:** [Poor/Adequate/Strong] — [1-sentence justification]

**Devil's Advocate:**
- Lower: [why it might deserve less]
- Higher: [why it might deserve more]
- Resolution: [final reasoning, addressing at least one point from each case]

**Score: [1-5]** — [1-sentence final justification]

**History:** [clustering signature and note, or "no prior history — outsider check applied"]
```

Worked example, consistent with the matrix (Medium/Adequate → 3):

```markdown
## Self-Evaluation

**Task:** Fixed a race condition in the checkout flow causing duplicate orders
**Ambition:** Medium — Required debugging across 3 services to find the root cause
**Execution:** Adequate — Fix works, but the test covers only the reported scenario,
not the general class of race conditions

**Devil's Advocate:**
- Lower: The fix was a single line (adding a mutex). Once found, it was trivial.
- Higher: Finding the root cause across 3 services took real investigation, and mutex
placement required understanding the full flow.
- Resolution: Medium ambition holds for the investigation; execution stays Adequate
because a thorough fix would address the pattern, not just the instance.

**Score: 3** — Good debugging work, but the fix is narrow.

**History:** no prior history — outsider check applied
```

### Mode `trend`

```markdown
## Self-Evaluation Trend

**Records:** [count] at [path]
**Last 5:** [scores]
**Signature:** [INFLATION | BASELINE | DEFLATION | NONE | INSUFFICIENT] — [note]
**Drift:** [high-ambition work consistently <= 3, or "none"]
**Read:** [1-2 sentences on trajectory of ambition and execution]
```

### Mode `redteam`

```markdown
## Adversarial Review (no score)

**Case for LOWER:** ...
**Case for HIGHER:** ...
**Resolution:** ...
**Required for Strong:** [bulleted concrete changes]
```

---

## Bundled Files

- `scripts/score_history.py` — stdlib-only helper. `append` writes one JSONL
  record (validates axes/score range, creates the file); `report` reads the
  history and implements the CR-3 classification and the drift check exactly as
  specified above. Honours `--file` or the `SELF_EVAL_SCORES` env var. Both
  subcommands are optional conveniences — the procedure works prompt-only by
  reading and appending the JSONL directly.

---

## Confidence & Unverified Claims

**High confidence.** The two-axis model, the 9-cell matrix, and the devil's
advocate sequence are internally coherent and directly executable with no
external dependencies. The matrix was enumerated in full: every stated property
holds (Low caps at 2; 5 needs High+Strong; High+Poor = 2; Medium+Adequate = 3)
and all five scores are reachable, so the scale is not secretly a 3-point
scale. The JSONL format is round-trippable with the bundled script. No
component contradicts a sibling skill: this rates one session's own work;
`agent-eval-ranking` ranks several agents; `autoresearch-experiment` drives
metric optimization; `cli-eval` runs benchmark suites.

**Low confidence / explicitly unverified.**

- The original description promised an *"unbiased assessment"*. That claim is
  **dropped** here. This is a structured self-report, and a self-report cannot
  be unbiased by construction — the same model produced the work and the
  rating. What the framework offers is *calibration* (a locked matrix removes
  the negotiation) and *auditability* (a persisted record with an adversarial
  pass). It is a defensible rating, not an objective one.
- The claim that AI self-assessment "converges to 4/5" and that single-axis
  scoring "conflates difficulty with quality" are stated here as **motivation**,
  not as measured findings. No run of this skill has been validated against
  independent human reviewer scores, so no calibration curve exists.
- The "4+ of the last 5 identical" heuristic is a **rule of thumb**, not a
  statistic. No false-positive rate was measured; the CR-3 refinement exists
  precisely because the raw rule provably conflicts with the skill's own claim
  that 3 is the modal honest score.
- No evidence that two-axis ambition/execution ratings track any external
  quality metric. Treat the persisted scores as a consistency and drift
  instrument, not as a performance measure comparable across people or
  projects.

**Ethical note.** Do not present a `self-evaluation` score to a user as an
independent quality audit, and do not use it to justify omitting a review when
the stakes are high. It is one opinion, structurally softened — not a
substitute for `code-review`, `security-review`, or human sign-off.
