---
name: agent-eval-ranking
description: >-
  Evaluate and rank AgentHub agent results by metric or LLM judge. Use when:
  parallel agents have finished and their work must be ranked; a benchmark or test
  command should decide the winner; an LLM judge should compare diffs when there is
  no numeric metric; or a hybrid (metric-then-judge-for-ties) ranking is needed.
  Ranks correctness, simplicity, and quality, then points to the merge step.
version: 1.1.0
metadata:
  source: eval
  domain: devtools
  updated: 2026-09-17
---

# Agent Evaluation & Ranking

Rank all agent results for an AgentHub session. Supports metric-based evaluation
(run a command and parse a number), LLM-judge evaluation (compare diffs), or a
hybrid that uses the judge only to break close ties.

## When to Use

- Parallel agents have returned and you need to pick a winner.
- There is an objective metric (latency, test pass rate, file size, response time).
- There is no metric and a qualitative judgement is required (code quality,
  readability, narrative strength, architecture).
- The top agents are within a hair of each other on the metric and you need a
  tiebreak.

**Prerequisite:** an AgentHub session in `running` → `evaluating` state, with agent
branches of the form `hub/{session-id}/agent-{N}/...` and result posts on the board.
The ranker reads `.agenthub/sessions/{session-id}/config.yaml`, so the session must
exist.

## Modes / Frameworks

| Mode | Trigger | How the winner is decided |
|------|---------|--------------------------|
| **Metric mode** | Eval command configured (and no `--judge`) | Run the eval command in each agent's worktree, parse the metric, rank by value in the chosen direction |
| **LLM judge mode** | No eval command, or `--judge` flag | Read each agent's diff and result post; rank by correctness, simplicity, quality |
| **Hybrid mode** | Metric configured + top agents close | Metric first; LLM judge only to break ties within 10% |

All modes are backed by `scripts/result_ranker.py`; session state transitions are
handled by `scripts/session_manager.py`.

## Usage

```bash
# Eval the latest session using configured criteria
python3 scripts/result_ranker.py --session <session-id> \
  --eval-cmd "<eval_cmd>" --metric <metric> --direction <lower|higher>

# Force LLM judge mode (ignore metric config)
python3 scripts/result_ranker.py --session <session-id> --diff-summary

# Diff summary only (no eval command)
python3 scripts/result_ranker.py --session <session-id> --diff-summary

# Explicit baseline instead of the captured one
python3 scripts/result_ranker.py --session <session-id> --eval-cmd "..." \
  --metric p50_ms --direction lower --baseline 180.0

python3 scripts/result_ranker.py --demo     # example output without a live session
```

Metric-mode output:

```text
RANK  AGENT       METRIC      DELTA      FILES
1     agent-2     142ms       -38ms      2
2     agent-1     165ms       -15ms      3
3     agent-3     190ms       +10ms      1

Winner: agent-2 (142ms)
```

## Procedure

### Metric mode

1. Resolve the session — latest session if none is given, else the stated id.
2. Read the session config for the eval command, metric name, and direction
   (`lower` or `higher`).
3. For each agent, check out its final branch and run the eval command in that
   worktree directory; parse the metric from stdout.
4. Rank agents by metric in the configured direction and compute each delta against
   the baseline.
5. Present the ranked table with the winner highlighted.

### LLM judge mode

For each agent:

1. Get the diff: `git diff {base_branch}...{agent_branch}`.
2. Read the agent's result post at
   `.agenthub/board/results/agent-{i}-result.md`.
3. Compare all diffs and rank by:
   - **Correctness** — does it solve the task?
   - **Simplicity** — fewer lines changed is better, when correctness is equal.
   - **Quality** — clean execution, good structure, no regressions.

Present the rankings with justification.

Example LLM-judge output for a content task:

```text
RANK  AGENT    VERDICT                               WORD COUNT
1     agent-1  Strong narrative, clear CTA            1480
2     agent-3  Good data points, weak intro           1520
3     agent-2  Generic tone, no differentiation       1350

Winner: agent-1 (strongest narrative arc and call-to-action)
```

### Hybrid mode

1. Run the metric evaluation first.
2. If the top agents are within **10%** of each other, use the LLM judge to break
   the tie.
3. Present both the metric and the qualitative rankings, and say which one decided
   the winner.

### After eval

1. Update the session state:

   ```bash
   python3 scripts/session_manager.py --update <session-id> --state evaluating
   ```

   Valid states: `init`, `running`, `evaluating`, `merged`, `archived`. Legal
   transitions: `init → running`, `running → evaluating`,
   `evaluating → merged | archived`. `merged` and `archived` are terminal.

2. Tell the user:
   - The ranked results with the winner highlighted.
   - Next step: merge the winner (`/hub:merge`), or
     `/hub:merge <session-id> --agent <winner>` to be explicit.

## Output Format

```text
Session: <session-id>
Mode: metric | LLM judge | hybrid
Metric: <name> (<direction>) — or "none (LLM judge)"
Baseline: <value>

RANK  AGENT    METRIC    DELTA    FILES
1     ...      ...       ...      ...

Winner: <agent> (<value or verdict>)
Tiebreak: <applied / not needed>   (hybrid only)
Next: /hub:merge <session-id> --agent <winner>
```

Always state which mode decided the winner and why, so the user can override with
`--judge` or an explicit `--agent` at merge time.

## Conflict Resolutions & Decision Rules

| Question | Decision rule |
|----------|---------------|
| Metric or judge when both are available? | **Metric by default** — it is reproducible and bias-free. Use `--judge` only when the metric is uninformative (e.g. all agents tie) or the task is inherently qualitative (copy, docs, design). |
| Metric says agent-2, judge says agent-1 — which wins? | **Metric wins unless the top agents are within 10%**, in which case the judge breaks the tie. Never let the judge override a large metric gap — that swaps a reproducible signal for a preference. |
| No eval command was configured. | **Judge mode automatically** — no metric means no metric; do not invent a proxy metric on the fly. |
| Agent produced no diff / empty result. | Rank last and note it; an empty result is a failed attempt, not a tie. If **all** agents failed or none beat the baseline, transition the session to `archived` rather than `merged`. |
| Simplicity as a tiebreak vs correctness first. | **Correctness is always the first criterion.** "Fewer lines changed is better" applies only *when correctness is equal* — never trade a correct solution for a smaller diff. |

## Confidence & Unverified Claims

- **High confidence:** the three-mode evaluation design and the correctness →
  simplicity → quality judging order are internally coherent and operationally
  executable. The state machine (`init → running → evaluating → merged |
  archived`) is well-defined with terminal states.
- **Medium confidence — the 10% tiebreak threshold** is a fixed constant from the
  source skill, not a tunable or a validated figure. It is a reasonable default;
  adjust per task if the metric's noise floor is known (noisy metrics need a wider
  band, stable metrics a narrower one).
- **Provenance note (medium):** the source `eval` skill referenced its scripts as
  `{skill_path}/scripts/result_ranker.py` and `.../session_manager.py`, but the eval
  directory shipped no scripts — both live in the parent `agenthub` plugin. They
  have been copied into this skill's `scripts/` directory so the skill is
  self-contained. When running inside AgentHub, prefer the plugin's copies.
- **Unverified — metric parsing.** The ranker "parses the metric from stdout" of an
  arbitrary eval command. The exact parsing convention (JSON key vs regex vs plain
  number) is not documented in the skill; confirm it against the eval command's real
  output format before relying on a ranking. A parse miss silently mis-ranks.
- **Unverified — judge objectivity.** LLM-judge rankings are a preference signal,
  not a measurement. Rankings of subjective qualities (narrative, tone) are not
  reproducible across runs; treat them as advisory and always surface the
  justification so the user can override.
- **Coupling:** this skill depends on the AgentHub session layout and branch naming
  (`hub/{session-id}/agent-{N}/...`) plus the results channel on the board. It is
  not usable standalone without an initialized session.
