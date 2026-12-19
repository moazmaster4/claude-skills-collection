---
name: autonomous-optimization-loop
description: "Autonomous experiment loop that optimizes any file by a measurable metric. The agent edits a target file, runs a fixed evaluation, keeps improvements (git commit), discards failures (git reset), and loops. Use when: user wants to optimize code speed, reduce bundle/image/Docker size, improve test pass rate, reduce memory, optimize prompts, improve content quality (headlines, copy), or run any measurable improvement loop. Triggers on: optimize, benchmark, improve, experiment loop, autoresearch, 'make this faster/smaller/better', 'get metric from X to Y', 'run experiments overnight'. Requires: a target file, an evaluation command that prints a metric, and a git repo."
version: 3.0.0
license: MIT
metadata:
  category: engineering
  merged_from:
    - autoresearch-agent
  original_author: Alireza Rezvani
  inspiration: "Karpathy's autoresearch (https://github.com/karpathy/autoresearch)"
---

# Autonomous Optimization Loop

> You sleep. The agent experiments. You wake up to results.

An autonomous experiment loop. The agent edits one file, runs a fixed evaluation, keeps
improvements, discards failures, and loops indefinitely. Not one guess — many measured
attempts, compounding.

**Core invariant:** the agent edits; the scripts measure and roll back. The evaluator is
ground truth and must never be modified by the optimizing agent.

---

## When to use

Recognize these patterns:

- "Make this faster / smaller / better"
- "Optimize [file] for [metric]"
- "Improve my [headlines / copy / prompts]"
- "Run experiments overnight"
- "I want to get [metric] from X to Y"
- Any request involving: optimize, benchmark, improve, experiment loop, autoresearch

If the user can name a **target file** + a **way to measure success** → this skill applies.
If either is missing, ask for it first. Nothing works without both.

**Do not use for:** one-shot fixes with an obvious answer (just make the change), or
open-ended exploration with no metric (use a research skill).

---

## Modes / evaluators

Evaluators are the different measurement strategies. Each is a distinct, complementary
way to score an edit — pick by what you are optimizing.

### Free evaluators (no API cost)

| Evaluator | Metric | Use case |
|-----------|--------|----------|
| `benchmark_speed` | `p50_ms` (lower) | Function/API execution time |
| `benchmark_size` | `size_bytes` (lower) | File, bundle, Docker image size |
| `test_pass_rate` | `pass_rate` (higher) | Test suite pass percentage |
| `build_speed` | `build_seconds` (lower) | Build/compile/Docker build time |
| `memory_usage` | `peak_mb` (lower) | Peak memory during execution |

### LLM-judge evaluators (use your CLI subscription)

| Evaluator | Metric | Use case |
|-----------|--------|----------|
| `llm_judge_content` | `ctr_score` 0-10 (higher) | Headlines, titles, descriptions |
| `llm_judge_prompt` | `quality_score` 0-100 (higher) | System prompts, agent instructions |
| `llm_judge_copy` | `engagement_score` 0-10 (higher) | Social posts, ad copy, emails |

The LLM judges invoke the CLI tool the user is already running (Claude, Codex, Gemini).
The judging prompt is locked inside the generated `evaluate.py` so the optimizing agent
cannot game its own scorer.

### Custom evaluators

If nothing built-in fits, the user writes `evaluate.py`. Only requirement: it must print
`metric_name: value` to stdout.

```python
#!/usr/bin/env python3
# My custom evaluator — DO NOT MODIFY after the experiment starts
import subprocess
result = subprocess.run(["my-benchmark", "--json"], capture_output=True, text=True)
print(f"my_metric: {parse_score(result.stdout)}")
```

### Domains

| Domain | Use cases |
|--------|-----------|
| `engineering` | Code speed, memory, bundle size, test pass rate, build time |
| `marketing` | Headlines, social copy, email subjects, ad copy |
| `content` | Article structure, SEO descriptions, readability |
| `prompts` | System prompts, chatbot tone, agent instructions |
| `custom` | Anything else with a measurable metric |

Worked examples for every domain are in **`references/experiment-domains.md`**; copy-ready
`program.md` templates (ML training, prompt engineering, code performance, skill
optimization) are in **`references/program-template.md`**.

---

## Step-by-step procedure

### 1. Set up the experiment

```bash
# Project-level (git-tracked definitions, gitignored results — shareable with a team)
python scripts/setup_experiment.py \
  --domain engineering \
  --name api-speed \
  --target src/api/search.py \
  --eval "pytest bench.py --tb=no -q" \
  --metric p50_ms \
  --direction lower \
  --scope project

# User-level (personal, lives in ~/.autoresearch/)
python scripts/setup_experiment.py \
  --domain marketing \
  --name medium-ctr \
  --target content/titles.md \
  --eval "python evaluate.py" \
  --metric ctr_score \
  --direction higher \
  --evaluator llm_judge_content \
  --scope user
```

Setup creates:

```
.autoresearch/
├── config.yaml                        ← global settings
├── .gitignore                         ← ignores results.tsv, *.log
└── {domain}/{experiment-name}/
    ├── program.md                     ← objectives, constraints, strategy
    ├── config.cfg                     ← target, eval cmd, metric, direction
    ├── results.tsv                    ← experiment log (gitignored)
    └── evaluate.py                    ← evaluation script (if --evaluator used)
```

`results.tsv` columns: `commit | metric | status | description`
(`status` is `keep`, `discard`, or `crash`; `metric` is a float or `N/A` for crashes.)

If the user already wrote a `program.md`, it overrides the template — read it and only
ask for what is missing.

### 2. Verify the eval command works before looping

Run the evaluation once by hand. This is the single highest-value preflight step: a broken
eval command turns every run into a crash and burns the whole budget.

### 3. Run the loop

**Direct script invocation (always available):**

```bash
# Dry run — confirm wiring before committing to a loop
python scripts/run_experiment.py --experiment engineering/api-speed --dry-run

# One iteration (the agent calls this repeatedly)
python scripts/run_experiment.py --experiment engineering/api-speed --single
```

**Per iteration, the agent:**
1. Reads `config.cfg`, `program.md`, and `results.tsv`.
2. Reviews history — what worked, what failed, what is untried.
3. Decides **one** change to the target file.
4. Commits: `git add {target} && git commit -m "experiment: {description}"`.
5. Evaluates via `run_experiment.py --single`, which prints `KEEP`, `DISCARD`, or `CRASH`.
6. Returns to step 1.

**What the script handles (the agent does not):** running eval with timeout, parsing the
metric, comparing to the previous best, reverting a failed experiment commit
(`git reset --hard HEAD~1`), and appending to `results.tsv`.

> **Safety guard (added here):** the revert only fires when the HEAD commit subject
> starts with `experiment:`. If you forget step 4 (the commit) and evaluate a dirty
> working tree, the script now warns and leaves your work alone instead of destroying
> the last legitimate commit. Commit *before* you evaluate, every time.

### 4. Escalate strategy by run count

| Runs | Strategy | Risk |
|------|----------|------|
| 1-5 | Low-hanging fruit — obvious improvements, simple optimizations | Low |
| 6-15 | Systematic exploration — vary one parameter at a time | Medium |
| 16-30 | Structural changes — algorithm swaps, architecture shifts | High |
| 30+ | Radical experiments — completely different approaches | Very High |

No improvement in 20+ runs → rewrite the Strategy section of `program.md` and change
approach fundamentally.

### 5. Self-improve every 10 runs

Review `results.tsv` for patterns and update `program.md`'s Strategy section: which
approaches consistently work (double down), which consistently fail (stop trying), new
hypotheses from the data.

### 6. View and export results

```bash
python scripts/log_results.py --experiment engineering/api-speed          # one experiment
python scripts/log_results.py --domain engineering                        # whole domain
python scripts/log_results.py --dashboard                                 # cross-experiment
python scripts/log_results.py --dashboard --format markdown -o dash.md    # export
python scripts/log_results.py --experiment engineering/api-speed --format csv -o r.csv
```

### 7. Stop conditions

Run until interrupted, context limit reached, or the goal in `program.md` is met. Before
stopping, ensure `results.tsv` is current. On context limit the next session resumes —
`results.tsv` and the git log persist.

---

## Output format

Each iteration reports one line of the form:

```
[HH:MM:SS] Experiment #N
  Best {metric}: {value}
  Running: {eval_cmd} (budget: {m}m)
  {metric}: {value} (delta {±d}) in {s}s
  KEEP — improvement          # or: DISCARD — no improvement / CRASH (exit N)
```

Persisted artifacts:

- **`results.tsv`** — one row per run: `commit | metric | status | description`.
  `status` ∈ `keep` (improvement, commit retained) / `discard` (reverted) /
  `crash` (eval failed or metric unparseable, reverted).
- **`run.log`** — full stdout/stderr of the last evaluation (gitignored).
- **git history** — kept commits carry the `experiment:` prefix; discarded ones are
  removed by the guarded reset.
- **Dashboard / exports** — `log_results.py --dashboard` prints
  `DOMAIN | EXPERIMENT | RUNS | KEPT | BEST | CHANGE | STATUS`, and exports to CSV or
  Markdown. Read `CHANGE` as *percent improvement in the desired direction* (positive
  is good, for either lower- or higher-is-better), not as a raw signed delta.

---

## Slash commands (plugin install only)

The `/ar:` commands in `commands/` are only active when this skill is installed as a
Claude Code plugin. In plain-skill form, use the script invocations above.

| Command | Plain-skill equivalent |
|---------|------------------------|
| `/ar:setup` | `python scripts/setup_experiment.py ...` (interactive if flags omitted) |
| `/ar:run` | read state → one edit → commit → `run_experiment.py --single` |
| `/ar:loop` | `CronCreate` a recurring job that performs the `/ar:run` steps |
| `/ar:status` | `python scripts/log_results.py --dashboard` |
| `/ar:resume` | read `results.tsv` + git log, then continue iterating |

The loop command schedules via cron with intervals 10m / 1h / daily / weekly / monthly;
`/ar:loop stop <experiment>` cancels it. The subagent prompt used per iteration lives at
`agents/experiment-runner.md`.

---

## Rules

- **One change per experiment.** Changing five things at once means you never learn which
  one mattered.
- **Never modify the evaluator.** `evaluate.py` is ground truth; editing it invalidates
  every past and future comparison. Hard stop if you catch yourself doing this.
- **Simplicity criterion.** A small improvement that adds ugly complexity is not worth it.
  Equal performance with simpler code is a win. Removing code that gets the same result
  is the best outcome.
- **No new dependencies.** Only use what is already available in the project.
- **Timeout.** If a run exceeds 2.5× the time budget, kill it and treat it as a crash.
- **Crash handling.** Typo or missing import → fix and re-run. Fundamentally broken idea →
  revert, log `crash`, move on. **5 consecutive crashes → pause and alert.**
- **Never push to remote.** All experiment work stays local.

---

## Proactive triggers

Flag these without being asked:

- **Eval command not verified** → test it once before starting the loop.
- **Target file not in git** → `git init && git add . && git commit -m 'initial'` first.
- **Metric direction unclear** → ask: lower or higher is better? Must be known up front.
- **Time budget shorter than the eval** → every run will crash.
- **Agent modifying `evaluate.py`** → hard stop.
- **5 consecutive crashes** → pause, alert, do not keep burning cycles.
- **No improvement in 20+ runs** → change strategy in `program.md`.

---

## Related skills (disambiguation)

- **self-improving-agent** — improves an agent's own memory/rules over time. *Not* for
  structured experiment loops; use this skill instead.
- **senior-ml-engineer** — ML architecture decisions. Complementary: design first, then
  optimize with this loop.
- **tdd-guide** — test-driven development. Complementary: tests can serve as the
  evaluation function (`test_pass_rate`).

---

## Confidence & unverified claims

| Claim | Status | Evidence |
|-------|--------|----------|
| Full loop works: setup → KEEP improvement → DISCARD regression with auto `git reset --hard HEAD~1` → `results.tsv` + dashboard | **High — independently re-verified here** | End-to-end test in a throwaway git repo: O(n²) baseline `11.88ms` → closed-form O(1) `0.19ms` **KEEP** (commit retained); a deliberate regression measured `11.14ms` → **DISCARD**, auto-reverted, HEAD stayed on the fast commit, `results.tsv` logged `keep/keep/discard`, file content confirmed as the retained fast version. Crash path also exercised: a mathematically wrong "optimization" failed the evaluator's assertion, was logged `crash`, and auto-reverted. |
| Data-loss guard on `git reset --hard HEAD~1` | **Added, then verified** | The upstream script reset `HEAD~1` unconditionally on every discard/crash/timeout. If the caller forgets to commit before evaluating, HEAD points at *legitimate unrelated work* — the reset destroys it. **Reproduced:** an uncommitted edit plus a DISCARD wiped a real `legit feature work` commit and reverted an unrelated file. Added `safe_discard_commit()` to `run_experiment.py`: it only resets when the HEAD subject starts with `experiment:` (the commit prefix the protocol already mandates), otherwise it warns and leaves the working tree alone. **Verified both directions:** a legitimate commit now survives, and a properly-committed `experiment:` commit is still reverted. |
| Dashboard `CHANGE` sign convention | **Documented discrepancy (low severity)** | The source skill's sample dashboard prints `-76.9%` for a *lower-is-better* speedup, but `log_results.py` computes `(baseline - best)/baseline` for `direction=lower`, which is **positive** for an improvement. The code is self-consistent (positive = metric moved the desired way); only the illustrative example in the source docs used the opposite sign. No code change — read `CHANGE` as "improvement in the desired direction", not as raw delta. |
| All documented script flags exist and match the help output | **High — verified** | `setup_experiment.py`, `run_experiment.py`, `log_results.py` all accept exactly the flags documented above. |
| Evaluator claim "Claude Code Max → unlimited Claude calls" | **Unverified** (carried from source) | Subscription quotas are plan- and time-dependent; treat as "covered by your existing subscription, rate limits still apply". Do not promise users unlimited evaluations. |
| Speed estimates ("~5 min/experiment, ~100 overnight", "~2 min, ~30/hour") | **Low** | Order-of-magnitude figures from the source; actual throughput is dominated by the user's eval command, not by the harness. |
| "LLM judges cannot be gamed because the prompt is locked in evaluate.py" | **Medium** | The file lock is a social/procedural control, not an enforcement mechanism — the agent has write access to the file. The rule "never modify the evaluator" is what actually holds it in place. |
| Strategy-escalation run bands (1-5 / 6-15 / 16-30 / 30+) | **Medium** | Preserved heuristic from the source; not empirically calibrated. Sound in shape (cheap-before-risky), not in exact thresholds. |
| Cosmetic quirk: `results.tsv` `description` column sometimes records a diff stat rather than the commit subject for kept runs | **Noted, not fixed** | Observed during the end-to-end test. Cosmetic only; `--description` can be passed explicitly to `run_experiment.py`. |

**Overall confidence: high.** This is the one family in the assignment whose central
mechanism was functionally validated rather than only read. The unverified items are
cost/speed/marketing claims, not correctness claims.
