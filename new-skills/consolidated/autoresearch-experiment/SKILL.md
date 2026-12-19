---
name: autoresearch-experiment
description: >-
  The lifecycle half of the self-improving research loop: CREATE a measurable
  optimization experiment, and RESUME one after a pause, a context limit, or a
  new session. Use when setting up an autoresearch-style experiment (picking a
  target file, an evaluation command, a metric and its direction, an evaluator,
  and a scope), when listing existing experiments, or when picking an
  interrupted experiment back up and reconstructing what worked, what failed,
  and what to try next. Triggers: "set up an experiment", "start an
  autoresearch experiment", "resume the experiment", "where did I leave off",
  "continue optimizing", "list my experiments", "what experiments do I have",
  "optimize [file] for [metric]", "get [metric] from X to Y". Owns experiment
  bootstrapping and state rehydration ONLY — the iteration loop, the evaluators,
  and the cron scheduling live in autonomous-optimization-loop.
version: 1.0.0
license: MIT
metadata:
  category: agents / research
  domain: autonomous experimentation
  merged_from:
    - ar-setup
    - ar-resume
  source_skill: autoresearch-agent
  original_author: Alireza Rezvani
  inspiration: "Karpathy's autoresearch (attributed by the source skill)"
  harness_skill: autonomous-optimization-loop
  updated: 2026-09-20
---

# Autoresearch Experiment — Setup & Resume

> Two moments decide whether an autonomous optimization loop ever produces
> anything: the moment you define it, and the moment you pick it back up.
> Every interrupted experiment dies at the second moment unless its state is
> fully reconstructable from disk.

This skill owns the **lifecycle endpoints** of a self-improving research loop:

1. **Setup** — turn a vague "make this better" into a measured experiment with a
   named target file, a fixed evaluation command, a metric, a direction, and a
   strategy document.
2. **Resume** — rebuild complete working context for a paused experiment from
   nothing but files on disk, then hand off to the loop.

It does **not** run iterations. That is
[`autonomous-optimization-loop`](../autonomous-optimization-loop/SKILL.md).

---

## When to use

- The user wants to **start** an optimization experiment — "set up an experiment
  to speed up the API", "optimize my headlines with autoresearch", "I want to
  get bundle size from 900KB to 400KB".
- The user wants to **resume** one — "resume the experiment", "continue where I
  left off", "pick the api-speed experiment back up".
- The user wants to **see what exists** — "list my experiments", "what
  experiments do I have running".
- A loop hit a context limit, a session boundary, or was paused, and the next
  session needs to reconstruct state before iterating again.

**Do not use for:**

- Running an autonomous cron loop or scheduling — that is
  [`autonomous-optimization-loop`](../autonomous-optimization-loop/SKILL.md),
  which owns the `/ar:run` `/ar:loop` `/ar:status` commands and the
  `experiment-runner` agent. The scripts those commands need are bundled here
  too (so this skill is self-contained), but the *procedure* for iterating and
  scheduling belongs to that skill.
- Designing or interpreting an A/B test with a control arm, hypotheses, sample
  size, or significance testing — use
  [`experiment-design`](../experiment-design/SKILL.md) and
  [`experiment-analysis`](../experiment-analysis/SKILL.md). See
  [Sibling boundary](#sibling-boundary-statistics-vs-loop) below.
- Open-ended research with no measurable metric. Nothing here works without one.

**The two-part precondition.** Nothing in this skill is meaningful unless the
user can name **a target file** and **a way to measure success**. If either is
missing, ask for it during setup rather than guessing.

---

## The model

The loop is a git-backed hill climb, and the whole design rests on one
separation of concerns:

> **The agent edits. The scripts measure and roll back. The evaluator is ground
> truth and must never be modified by the optimizing agent.**

Setup writes five things to disk; resume reads them back. Nothing about an
experiment lives in memory — which is exactly why an interrupted experiment can
always be resumed.

```
.autoresearch/
├── config.yaml                        ← Global settings
├── .gitignore                         ← Ignores results.tsv, *.log
└── {domain}/{experiment-name}/
    ├── program.md                     ← Objectives, constraints, strategy
    ├── config.cfg                     ← Target, eval cmd, metric, direction
    ├── results.tsv                    ← Experiment log (gitignored)
    ├── evaluate.py                    ← Evaluation script (if --evaluator used)
    └── loop.json                      ← Active-loop metadata (created by /ar:loop)
```

**`results.tsv` is the source of truth for resume.** Columns:

| Column | Meaning |
|--------|---------|
| `commit` | Short git hash of the evaluated state |
| `metric` | Float value, or `N/A` for crashes |
| `status` | `keep` \| `discard` \| `crash` |
| `description` | What changed, or why it crashed |

Because every `keep` corresponds to a surviving commit on the experiment branch
and every `discard`/`crash` was rolled back, the branch tip **is** the best-known
state. Resume never has to rebuild anything — it only has to read.

---

## Modes

The two members solve different problems at different points in the same
lifecycle. Both are kept.

### Mode A — Guided Setup (source: `ar-setup`)

Interactive eight-step intake. Use when the user says "set up an experiment"
without parameters, or when the metric, direction, or evaluator is not obvious.

Collect each parameter one at a time, verifying as you go:

1. **Domain** — engineering, marketing, content, prompts, custom
2. **Name** — a slug, e.g. `api-speed`, `medium-ctr`
3. **Target file** — which file to optimize. **Verify it exists before moving on.**
4. **Eval command** — how to measure it, e.g. `pytest bench.py`, `python evaluate.py`
5. **Metric** — the name the eval prints, e.g. `p50_ms`, `ctr_score`
6. **Direction** — is lower or higher better? Must be known before starting.
7. **Evaluator** (optional) — use a built-in evaluator, or your own?
8. **Scope** — project (`.autoresearch/`, git-tracked config, gitignored results)
   or user (`~/.autoresearch/`, fully personal)

Then run the setup script with the collected parameters.

### Mode B — One-shot Setup (source: `ar-setup`)

Same operation, all parameters supplied up front. Use when the user already
knows exactly what they want, or when re-creating a known experiment.

```bash
python scripts/setup_experiment.py \
  --domain engineering \
  --name api-speed \
  --target src/api/search.py \
  --eval "pytest bench.py --tb=no -q" \
  --metric p50_ms \
  --direction lower \
  --evaluator benchmark_speed \
  --scope project
```

Full flag reference:

| Flag | Purpose |
|------|---------|
| `--domain` | One of `engineering marketing content prompts custom` |
| `--name` | Experiment slug |
| `--target` | File to optimize (must exist) |
| `--eval` | Evaluation command |
| `--metric` | Must appear in eval output as `name: value` |
| `--direction` | `lower` or `higher` (default `lower`) |
| `--evaluator` | Built-in evaluator to copy in as `evaluate.py` |
| `--scope` | `project` (default) or `user` |
| `--time-budget` | Minutes per evaluation (default 5) |
| `--constraints` | Extra constraints, written into `program.md` |
| `--skip-branch` | Don't create the experiment branch |
| `--list` | Show all experiments |
| `--list-evaluators` | Show available evaluators |

### Mode C — Resume & Rehydrate (source: `ar-resume`)

Rebuild full context for a paused experiment, report its state, then hand off.
Use after a context limit, a session break, a pause, or any interruption.

```
/ar:resume                                  # List experiments, let user pick
/ar:resume engineering/api-speed            # Resume specific experiment
```

---

## Step-by-step procedure

### Setup path (Modes A and B)

**S1. Verify the preconditions.**

- Is this a git repo? If not: `git init && git add . && git commit -m 'initial'`
  first. The whole keep/discard mechanism depends on commits.
- Does the target file exist? The script checks and exits if not.
- Can the user name a target file **and** a metric? If not, ask.

**S2. Run `setup_experiment.py`.**

In interactive mode (Mode A) you assemble the flags from the eight answers and
invoke once. In one-shot mode (Mode B) the user's arguments pass straight
through.

**S3. Confirm the eval actually works — this is the single most important step.**

The script tests the eval command automatically and reports the baseline. Read
the output carefully, because there are two distinct failure modes:

- **Eval command failed (exit N)** — the loop will crash on every single run.
  Fix the eval command before doing anything else.
- **Eval ran but `{metric}:` not found in output** — worse, because it looks
  like success. Every run will log `metric_parse_failed` as a crash. Confirm
  the metric name matches exactly, including case.

**S4. Record the baseline explicitly.**

`program.md` is generated with "First run: establish baseline. Do not change
anything." Follow it: run the evaluator once with **no change committed** so the
first `keep` row in `results.tsv` is a clean baseline. See
[Decision rule 3](#decision-rules-for-resolved-conflicts) for why this is safe.

**S5. Report to the user.**

- Experiment path and branch name (`autoresearch/{domain}/{name}`)
- Whether the eval worked, and the baseline metric value
- Next step: point at
  [`autonomous-optimization-loop`](../autonomous-optimization-loop/SKILL.md) —
  `/ar:run {domain}/{name}` for one iteration, `/ar:loop {domain}/{name}` for
  autonomous mode.

### Resume path (Mode C)

**R1. List experiments if none was named.**

Use **two different commands for two different jobs** — this is a corrected
error from the source skill, see [Decision rule 1](#decision-rules-for-resolved-conflicts):

```bash
# Inventory: what experiments exist, what they target, how many runs
python scripts/setup_experiment.py --list

# Status: which are active / paused / done, with best metric and % change
python scripts/log_results.py --dashboard
```

**R2. Load full context.** Do not summarize from memory — read every file.

```bash
git checkout autoresearch/{domain}/{name}
cat .autoresearch/{domain}/{name}/config.cfg
cat .autoresearch/{domain}/{name}/program.md
cat .autoresearch/{domain}/{name}/results.tsv
git log --oneline -20
cat .autoresearch/{domain}/{name}/loop.json 2>/dev/null   # active loop, if any
```

If `git checkout` fails, the experiment was set up with `--skip-branch` or the
branch was deleted. See [Known limitations](#known-limitations).

**R3. Report current state.** Group the history by change-family, not by row:

```
Resuming: engineering/api-speed
  Target: src/api/search.py
  Metric: p50_ms (lower is better)
  Experiments: 23 total — 8 kept, 12 discarded, 3 crashed
  Best: 185ms (-42% from baseline of 320ms)
  Last experiment: "added response caching" → KEEP (185ms)

  Recent patterns:
  - Caching changes: 3 kept, 1 discarded (consistently helpful)
  - Algorithm changes: 2 discarded, 1 crashed (high risk, low reward so far)
  - I/O optimization: 2 kept (promising direction)
```

The pattern readout is the actual value of resume — it is what lets the next
iteration avoid re-paying for the same discarded ideas. Derive it by
re-clustering `results.tsv` descriptions into families.

**R4. Ask the next action.**

```
How would you like to continue?
  1. Single iteration (/ar:run)  — I'll make one change and evaluate
  2. Start a loop (/ar:loop)     — Autonomous with scheduled interval
  3. Just show me the results    — I'll review and decide
```

Then hand off to `autonomous-optimization-loop` with the experiment
pre-selected. Do not re-implement iteration here.

---

## Built-in evaluators

Copied into the experiment directory during setup with `--evaluator`, becoming
the frozen `evaluate.py`. All eight are bundled in this skill's `evaluators/`
directory and are listed here so the setup intake can present them.

| Evaluator | Metric | Cost | Use case |
|-----------|--------|------|----------|
| `benchmark_speed` | `p50_ms` (lower) | Free | Function/API execution time |
| `benchmark_size` | `size_bytes` (lower) | Free | File, bundle, Docker image size |
| `test_pass_rate` | `pass_rate` (higher) | Free | Test suite pass percentage |
| `build_speed` | `build_seconds` (lower) | Free | Build/compile/Docker build time |
| `memory_usage` | `peak_mb` (lower) | Free | Peak memory during execution |
| `llm_judge_content` | `ctr_score` 0-10 (higher) | Subscription | Headlines, titles, descriptions |
| `llm_judge_prompt` | `quality_score` 0-100 (higher) | Subscription | System prompts, agent instructions |
| `llm_judge_copy` | `engagement_score` 0-10 (higher) | Subscription | Social posts, ad copy, emails |

The LLM judges invoke the CLI tool the user already runs (Claude, Codex,
Gemini). The judging prompt is locked inside the generated `evaluate.py` so the
optimizing agent cannot game its own scorer.

Evaluators ship as **templates requiring configuration** — `benchmark_speed`
needs `COMMAND`, `benchmark_size` needs a target, `llm_judge_*` need
`TARGET_FILE` and `CLI_TOOL`, `llm_judge_prompt` needs a `tests/cases.json`.
After setup, edit `evaluate.py` to fill those in, **then** start the loop.

Custom evaluator, if none fits — the only requirement is that it prints
`metric_name: value` to stdout:

```python
#!/usr/bin/env python3
# My custom evaluator — DO NOT MODIFY after experiment starts
import subprocess
result = subprocess.run(["my-benchmark", "--json"], capture_output=True, text=True)
print(f"my_metric: {parse_score(result.stdout)}")
```

### Domains

| Domain | Use cases |
|--------|-----------|
| `engineering` | Code speed, memory, bundle size, test pass rate, build time |
| `marketing` | Headlines, social copy, email subjects, ad copy, engagement |
| `content` | Article structure, SEO descriptions, readability, CTR |
| `prompts` | System prompts, chatbot tone, agent instructions |
| `custom` | Anything else with a measurable metric |

Worked examples for every domain are in
[`references/experiment-domains.md`](references/experiment-domains.md), and
ready-made `program.md` texts for ML training, prompt engineering, code
performance, and skill optimization are in
[`references/program-template.md`](references/program-template.md).

---

## Decision rules for resolved conflicts

Each rule below resolves a contradiction found between the two members, or
between a member and the actual script behavior (verified by execution).

### Rule 1 — `--list` shows inventory, `--dashboard` shows status

`ar-resume` claimed that `setup_experiment.py --list` shows `active / paused /
done` status per experiment. **It does not.** Verified by running it: `--list`
prints `DOMAIN | EXPERIMENT | TARGET | METRIC | RUNS` and nothing else. The
status column, best metric, and percent change come from `log_results.py
--dashboard`, which derives status from `results.tsv` mtime (`active` < 1h,
`paused` < 24h, `done` otherwise).

> **Use `--list` when** the user asks "what experiments do I have?"
> **Use `--dashboard` when** the user asks "which are still running?" or wants
> best-metric and progress. In resume, run `--dashboard` first for the status
> overview, then `--list` if the inventory is needed.

### Rule 2 — Ship the guarded runner, never the raw one

The source `run_experiment.py` calls `git reset --hard HEAD~1` on every discard
**without checking what HEAD is**. If the agent edits the target but forgets to
commit first, HEAD points at unrelated real work and the discard destroys it.
This is not hypothetical — reproduced during verification: an unrelated
`feat: add readme` commit was annihilated by a single discarded run.

The harness skill already fixes this with a `safe_discard_commit` guard that
only resets when the HEAD commit subject starts with `experiment:`.

> **The guarded runner is the only runner bundled here** — `scripts/run_experiment.py`
> is the fixed variant, copied from `autonomous-optimization-loop`. Never
> substitute the unguarded upstream version. If you copy this runner anywhere
> else, copy this one.

### Rule 3 — The baseline run is measurement-only, and that is safe

The generated `program.md` says "First run: establish baseline. Do not change
anything," while the iteration protocol says commit-one-change-then-evaluate.
These seem to conflict. They do not, because of a specific code property:
`is_improvement(value, None)` returns `True`, so with no prior `keep` rows the
first run is **always** kept, whatever it measures.

> **Run the evaluator once immediately after setup with no change committed.**
> It logs the first `keep` row as a clean baseline. Only then start making
> changes. Never commit an empty or no-op change to "satisfy" the protocol.

### Rule 4 — Project scope and user scope are not interchangeable at run time

`run_experiment.py` resolves the root by checking for `.autoresearch/` in the
current project directory **first**, and only falling back to `~/.autoresearch/`.
Verified: with a project `.autoresearch/` present, a user-scope experiment is
invisible from that directory — the runner reports "Experiment not found" and
never checks the home directory.

> **Prefer `--scope project`** (the default). If you must use `--scope user`,
> run the loop from a directory that has no project-level `.autoresearch/`, or
> pass `--path` explicitly. A user-scope experiment created from inside a
> project that already has its own `.autoresearch/` is effectively orphaned.

### Rule 5 — The 5-consecutive-crash guard is agent-enforced, not script-enforced

Three source files state this rule in three slightly different wordings
("pause and alert", "stop", "delete the cron job and alert"). None of the
scripts implement it — there is no crash-streak counter anywhere in the code.
It is an agent-side obligation.

> **Unified rule:** after each run, scan the tail of `results.tsv`. Five
> consecutive `crash` rows → stop iterating, alert the user, and if a cron loop
> is active, delete it (`CronDelete` using the id in `loop.json`). The scripts
> will happily keep crashing forever; only the agent stops.

### Rule 6 — An explicit `Stop When` overrides the open-ended default

The generated `program.md` says "You don't stop. The human will interrupt you."
The domain templates in `references/program-template.md` each carry an explicit
`## Stop When` clause (`p50_ms < 50ms`, `pass_rate >= 0.90`, `val_bpb < 0.95`,
100 experiments).

> **An explicit `## Stop When` in `program.md` wins.** During setup, always
> write one — a metric threshold, a run budget, or a plateau condition. The
> open-ended default applies only when the user deliberately wants an unbounded
> overnight run.

### Rule 7 — Verify the metric name before trusting a "successful" setup

The setup smoke-test uses a fixed 60-second timeout regardless of the configured
per-run budget. A legitimately slow eval (say, a 3-minute benchmark with a
10-minute budget) can time out during the test and emit a false warning.

> Treat the smoke-test result as a **necessary, not sufficient**, signal. Two
> checks must both pass: exit code zero **and** the literal string `{metric}:`
> present in the output. If the eval is slow, raise the budget or run it
> manually once to confirm before concluding the setup is broken.

---

## Sibling boundary: statistics vs loop

This family is frequently confused with two statistical siblings. The split is
load-bearing, because the loop has **no statistics at all**.

| | `autoresearch-experiment` (this skill) | `experiment-design` / `experiment-analysis` |
|---|---|---|
| Structure | Single arm, no control | Control vs variant(s) |
| Decision rule | Keep anything that beats the running best | Significance + effect size + power |
| Noise model | Assumes the metric is near-deterministic | Explicitly models it |
| Question answered | "Is this edit better than what I have?" | "Is this difference *real*?" |
| Output | A better file, on a git branch | A ship / iterate / reject decision |

**The vulnerability this exposes:** greedy keep-on-any-improvement is a
single-arm hill climb with no confidence intervals. For a **noisy** metric —
latency with variance, an LLM judge's score, real-world CTR — a measured
improvement can be pure noise, and the loop will keep it, then spend the next
twenty iterations chasing a phantom direction. Expect genuine backward drift on
high-variance metrics.

> **Decision rule:** this skill is correct for **deterministic or low-variance**
> metrics (file size, build time, test pass count, bundle bytes). For noisy
> metrics, reduce variance first rather than hoping the loop is lucky — the
> built-in evaluators already do some of this (`benchmark_speed` takes a median
> over 5 runs with 1 warmup; `llm_judge_prompt` averages across multiple test
> cases). If you need to know whether an observed difference is real, that is
> [`experiment-analysis`](../experiment-analysis/SKILL.md) — and if you
> need a properly powered test with a control arm, that is
> [`experiment-design`](../experiment-design/SKILL.md). Neither belongs inside
> the loop.

---

## Rules that hold across both modes

Carried verbatim in spirit from both members; they are the load-bearing
constraints of the whole design.

- **One change per experiment.** Changing five things at once means you never
  learn which one mattered.
- **Never modify the evaluator.** `evaluate.py` is ground truth. Modifying it
  invalidates every comparison before and after. If you catch yourself doing
  this, stop immediately.
- **Simplicity criterion.** A small improvement that adds ugly complexity is not
  worth it. Equal performance with simpler code is a win. Removing code that gets
  the same results is the best outcome.
- **No new dependencies.** Only use what is already available in the project.
- **Correctness is non-negotiable** where applicable — if the target is code, a
  change that breaks tests is a crash, not an improvement.
- **Never push to remote.** All experiment work stays local on the experiment
  branch.

---

## Strategy escalation

Written into `program.md` at setup time and read back at resume; both members
rely on it. The run count comes from `results.tsv` line count.

| Runs | Strategy | Risk |
|------|----------|------|
| 1-5 | Low-hanging fruit — obvious improvements, simple optimizations | Low |
| 6-15 | Systematic exploration — vary one parameter at a time | Medium |
| 16-30 | Structural changes — algorithm swaps, architecture shifts | High |
| 30+ | Radical experiments — completely different approaches | Very High |

If nothing has improved in 20+ consecutive runs, the Strategy section of
`program.md` needs a rewrite, not another iteration in the same direction.

---

## Self-improvement cadence

After every 10th experiment, the loop updates the Strategy section of
`program.md` from `results.tsv` patterns: which approaches consistently work
(double down), which consistently fail (stop trying), and what the data suggests
next. This is what makes resume's pattern readout in step R3 meaningful — by the
time you resume, the accumulated strategy is often worth more than the metric
gain.

---

## Output format

**After setup** — report path, branch, eval status, and baseline, then point at
the harness:

```
Experiment created: engineering/api-speed
  Target:  src/api/search.py
  Metric:  p50_ms (lower is better)
  Baseline: 320ms (eval verified)
  Branch:  autoresearch/engineering/api-speed
  Budget:  5 min/experiment

Next: /ar:run engineering/api-speed for one iteration,
      /ar:loop engineering/api-speed for autonomous mode.
```

**After resume** — the state summary plus pattern readout from step R3, ending
with the three-way next-action choice. Both formats are illustrated in the
step-by-step section above.

Results can also be exported for reporting:

```bash
python scripts/log_results.py --experiment engineering/api-speed
python scripts/log_results.py --dashboard
python scripts/log_results.py --dashboard --format markdown --output dashboard.md
python scripts/log_results.py --dashboard --format csv --output results.csv
```

---

## Known limitations

Verified or read directly from the source. None are fixed here — fixing them
means editing the harness scripts in `autonomous-optimization-loop`.

1. **`--skip-branch` breaks resume.** `git checkout autoresearch/{domain}/{name}`
   in step R2 fails if setup ran with `--skip-branch`. During resume, detect this
   and tell the user the branch was never created.
2. **User-scope shadowing** — see [Decision rule 4](#rule-4--project-scope-and-user-scope-are-not-interchangeable-at-run-time).
3. **The setup smoke-test timeout is fixed at 60s** regardless of the configured
   budget — see [Decision rule 7](#rule-7--verify-the-metric-name-before-trusting-a-successful-setup).
4. **`config.cfg` is colon-delimited**, not YAML. A value containing a colon
   (notably a Windows drive letter in `--target`) will corrupt the config. Linux
   and macOS paths are unaffected.
5. **No cross-experiment lock.** Multiple experiments can loop concurrently only
   because each gets its own git branch. Two loops on the *same* experiment will
   fight over the same branch.
6. **Cron loops auto-expire.** The source skill documents a 3-day expiry for
   scheduled loops; the actual lifetime is a property of the scheduler, not this
   skill, so treat 3 days as the source's claim rather than a verified constant.
   Either way, results persist, so re-running `/ar:loop` picks up where it left
   off. Resume reads `loop.json` to tell the user whether a loop is still live.
7. **Version drift in the source.** The upstream skill declares `2.0.0` in its
   `SKILL.md` frontmatter but `2.1.2` in `settings.json` and `plugin.json`. This
   merge uses its own `version: 1.0.0` and ignores both.
8. **Duplicated scripts.** `setup_experiment.py`, `log_results.py`, all eight
   evaluators, and the guarded `run_experiment.py` exist here **and** in
   `autonomous-optimization-loop`. This duplication is deliberate — setup must
   work standalone — but it means a bug fix applied to one copy does not reach
   the other. If you fix a script here, fix it there too. The canonical copy is
   in `autonomous-optimization-loop`; treat this one as a fork kept in sync.

---

## Confidence & unverified claims

**High confidence** — verified by executing the code during this merge:

- `setup_experiment.py` creates the documented directory layout, config, initial
  `results.tsv`, copies the chosen evaluator, creates the branch, tests the eval,
  and prints the baseline. Run end-to-end against a real git repo.
- The KEEP / DISCARD / CRASH paths in the runner behave as documented; the
  `is_improvement(x, None) → True` property that makes the baseline run safe was
  confirmed by execution, not just read.
- The destructive `git reset --hard HEAD~1` bug and its `safe_discard_commit` fix
  were both reproduced empirically — data loss with the source runner, data
  preserved with the guarded one.
- The `--list` vs `--dashboard` status discrepancy (Decision rule 1) was
  confirmed against actual program output.
- User-scope shadowing (Decision rule 4) was confirmed by constructing a
  user-scope experiment and observing the runner fail to find it.
- All 8 evaluators and all 3 scripts pass `python3 -m py_compile`.

**Medium confidence:**

- The Karpathy `autoresearch` attribution is carried as stated by the source
  skill. The upstream repository was not visited, so it is treated as
  source-attributed inspiration rather than a verified fact.
- The `benchmark_speed` variance reduction (median of 5 runs, 1 warmup) is real
  and read from the code, but its *sufficiency* for any particular noisy metric
  is not established — that is a property of the user's workload, not the skill.

**Low confidence / explicitly unverified:**

- **The three LLM-judge evaluators were never executed.** They require a live
   `claude -p` (or `codex` / `gemini`) invocation, which would consume API
   budget. They were read in full, are syntactically valid, and their metric
   contracts match the documented ones — but their judge prompts' calibration
   ("most content is mediocre, 4-6 range") is an unvalidated opinion encoded in a
   prompt, and whether a given CLI tool honors `-p` the way the evaluator assumes
   is untested. Verify with one real run before relying on them.
- **Throughput estimates** in `references/experiment-domains.md` ("~5
  min/experiment, ~100 overnight", "~12/hour") are illustrative figures from the
  source, not measurements. Treat as rough order-of-magnitude.
- **Status thresholds** in `--dashboard` (`active` < 1h, `paused` < 24h, `done`
  after) are read from `compute_stats` and are a heuristic on file mtime, not a
  record of actual loop liveness. An experiment whose `results.tsv` was touched
  by an export will appear falsely "active".
