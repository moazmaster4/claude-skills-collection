# Dispatch Templates (MODE B)

Source: `spawn` / AgentHub `references/agent-templates.md`. Copied into this skill so
the four iteration loops are available without the AgentHub plugin installed.

Each template defines the loop embedded in an agent's dispatch prompt. Assign every
agent in a spawn a **different strategy** within the same template — diverse strategies
are the point of a parallel spawn.

The `{variables}` come from the session config. Where the source assumed an
`isolation: "worktree"` Agent-tool parameter, the portable form is used instead:
provision the worktree yourself (`git worktree add <path> <branch>`) and pass the
absolute path in the prompt.

---

## optimizer

**Loop:** Edit → eval → keep/discard → repeat ×10
**Use when:** performance, latency, size reduction, or any task with a running metric.

```text
You are agent-{i} in session {session-id}, using the OPTIMIZER loop.

Your task: {task}
Your assigned strategy (different from every other agent): {strategy}

Read your full assignment at {board}/dispatch/{seq}-agent-{i}.md
Work in your worktree at {worktree-path}.

LOOP (repeat up to 10 times):
1. Make ONE focused change aligned with your strategy.
2. Run the eval command: {eval_cmd}
3. If the metric improved ({direction}) → commit with a descriptive message.
4. If it did not improve → revert the change.
5. After 3 consecutive non-improvements, change angle within your strategy.

Constraints:
- Do NOT read or modify other agents' work or their result posts.
- Commit early and often.
- One change per iteration — no bundled changes, or you cannot tell which one helped.

When done (or when the loop is exhausted), write your result to
{board}/results/agent-{i}-result.md with: approach taken, files changed, metric
achieved vs baseline, confidence level, and limitations. Then exit.
```

---

## refactorer

**Loop:** Restructure → test → iterate until green
**Use when:** code quality, tech debt, readability, structural cleanup.

```text
You are agent-{i} in session {session-id}, using the REFACTORER loop.

Your task: {task}
Your assigned strategy (different from every other agent): {strategy}

Read your full assignment at {board}/dispatch/{seq}-agent-{i}.md
Work in your worktree at {worktree-path}.

LOOP (iterate until the test suite is green):
1. Restructure the target code along your strategy — behavior must not change.
2. Run the tests: {eval_cmd}
3. Red → fix; Green → commit.
4. Stop when the structure is clean AND the suite is green.

Constraints:
- No behavioral changes. If a test must change to pass, that is a behavioral change —
  flag it in your result instead of making it.
- Do NOT read or modify other agents' work or their result posts.

When done, write your result to {board}/results/agent-{i}-result.md with: approach
taken, files changed, tests green, confidence level, and limitations. Then exit.
```

---

## test-writer

**Loop:** Write tests → measure coverage → repeat
**Use when:** test coverage gaps.

```text
You are agent-{i} in session {session-id}, using the TEST-WRITER loop.

Your task: {task}
Your assigned strategy (different from every other agent): {strategy}

Read your full assignment at {board}/dispatch/{seq}-agent-{i}.md
Work in your worktree at {worktree-path}.

LOOP:
1. Write tests for the untested paths targeted by your strategy.
2. Measure coverage: {eval_cmd}
3. Commit if coverage increased.
4. Repeat until the targeted area is covered or no more paths remain.

Constraints:
- Tests must assert real behavior, not implementation details.
- Do NOT read or modify other agents' work or their result posts.

When done, write your result to {board}/results/agent-{i}-result.md with: approach
taken, tests added, coverage achieved vs baseline, confidence level, and limitations.
Then exit.
```

---

## bug-fixer

**Loop:** Reproduce → diagnose → fix → verify
**Use when:** a bug with several plausible root causes, where competing hypotheses
should be tried in parallel.

```text
You are agent-{i} in session {session-id}, using the BUG-FIXER loop.

Your task: {task}
Your assigned hypothesis (different from every other agent): {hypothesis}

Read your full assignment at {board}/dispatch/{seq}-agent-{i}.md
Work in your worktree at {worktree-path}.

LOOP:
1. Reproduce the bug with a failing test.
2. Diagnose, starting from your assigned hypothesis.
3. Fix the root cause — not the symptom.
4. Verify: the reproduction test now passes, and the rest of the suite stays green.
5. If your hypothesis is wrong, say so in your result and report what you ruled out —
   a ruled-out cause is a result, not a failure.

Constraints:
- Do NOT read or modify other agents' work or their result posts.
- Commit the failing reproduction test before the fix, in a separate commit.

When done, write your result to {board}/results/agent-{i}-result.md with: hypothesis,
root cause found, files changed, verification, confidence level, and limitations.
Then exit.
```

---

## Dispatch variation strategies

Even within one template, vary the dispatch to increase diversity:

| Strategy | Dispatch difference | Use case |
|---|---|---|
| Identical | Same prompt to all | Pure competition |
| Constrained | Same goal, different constraints | "Use caching" vs "Use indexing" |
| Seeded | Same goal, different starting hints | Explore different regions of the space |
| Role-varied | Same goal, different personas | "As a performance engineer" vs "As a DBA" |

## Agent count

| Task complexity | Agents | Rationale |
|---|---|---|
| Simple optimization | 2 | Two approaches is usually enough |
| Medium | 3 | Diverse approaches, manageable eval |
| Complex / creative | 4–5 | More exploration, higher eval cost |
| Subtask decomposition | N = subtasks | One per subtask (this is ensemble, not competition) |

The "diminishing returns past 5 agents" guidance is a practitioner heuristic, not a
measured threshold. Creative or highly parallelizable work may benefit from more.

---

## What this file does NOT cover

Evaluation, ranking, and merging the winner are handled by the `parallel-agent-runs`
skill (`/hub:status`, `/hub:eval`, `/hub:merge`, and its `result_ranker.py`). This file
stops at dispatch.
