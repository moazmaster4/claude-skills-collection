---
name: prompt-engineering
description: "When the user wants to improve, evaluate, version, or productionize prompts and LLM features. Use when the user says 'optimize prompts', 'improve my prompts', 'prompt engineering', 'prompt patterns', 'few-shot', 'chain-of-thought', 'role prompting', 'structured output', 'evaluate LLM outputs', 'A/B test prompts', 'compare prompts', 'build agentic systems', 'implement RAG', 'design AI workflows', 'agent architecture', 'ReAct', 'token usage', 'prompt templates', or 'prompt versioning'. Covers two complementary methods: analytical prompt analysis and empirical behavioural evaluation, plus versioning, RAG evaluation, and agent design."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated
  category: engineering
  source_members:
    - prompt-engineer-toolkit (evaluation and versioning method)
    - senior-prompt-engineer (analysis and system-design method)
  updated: 2026-09-17
---

# Prompt Engineering

Two complementary disciplines in one skill, because they answer different questions:

- **Analytical** — *what is wrong with this prompt's structure?* Static analysis: token waste, ambiguous instructions, missing output format, absent constraints. Fast, cheap, and never sufficient on its own.
- **Empirical** — *which prompt actually performs better?* Behavioural evaluation against a test suite, then statistical A/B in production with guardrails. Slower, and the only valid basis for promotion.

The single most common failure in prompt work is treating the first as a substitute for the second. A prompt can score well on every structural heuristic and still produce worse outputs.

## When to use

Use this skill whenever the user is engineering prompts or LLM systems rather than merely using them: launching an LLM feature that needs reliable outputs, diagnosing prompt quality degradation after a model or instruction change, managing prompts edited by multiple people, choosing between prompt variants with evidence, building agents or tool-calling systems, implementing or tuning RAG, designing structured-output schemas, or establishing prompt governance across environments.

---

## The two methods and when each applies

| Question you are answering | Method | Tool |
|---|---|---|
| Where is this prompt wasting tokens or missing structure? | Analytical | `prompt_optimizer.py --analyze` |
| Which of these two prompts performs better on real cases? | Empirical (offline) | `prompt_tester.py` |
| Did the change break anything we already fixed? | Empirical (regression) | `prompt_tester.py` + `prompt_versioner.py` |
| How do retrieval and generation quality look? | Empirical (RAG) | `rag_evaluator.py` |
| Is this agent config sound, and what does it cost? | Analytical (system) | `agent_orchestrator.py` |
| Which prompt wins in production, with confidence? | Empirical (online) | the A/B framework in `references/llm_evaluation_frameworks.md` |

**Decision rule (mandatory):** use analytical tools to *locate defects and cut cost*; use behavioural evaluation to *decide promotion*. Never promote a prompt on a heuristic clarity score alone. The static clarity score is computed from structure and wording — it has no access to what the model actually does, so it can be improved while behaviour degrades.

---

## Scripts

All five scripts are present and every command documented below has been executed successfully. Use `python3` (not `python`) for portable invocation.

### 1. Prompt analysis and optimization — `scripts/prompt_optimizer.py`

Static analysis: token estimation, structure analysis, clarity scoring, few-shot example extraction, and optimization suggestions.

```bash
python3 scripts/prompt_optimizer.py prompt.txt --analyze                       # full analysis report
python3 scripts/prompt_optimizer.py prompt.txt --tokens --model gpt-4          # token count + cost estimate
python3 scripts/prompt_optimizer.py prompt.txt --optimize --output optimized.txt
python3 scripts/prompt_optimizer.py prompt.txt --extract-examples --output examples.json
python3 scripts/prompt_optimizer.py optimized.txt --analyze --compare baseline.json
```

`--analyze`, `--tokens`, `--optimize`, `--extract-examples`, `--model`, `--output`, `--json`, and `--compare` are the complete interface; there is no `--help` output beyond these.

**Two capabilities this script does NOT have** (documented here so they are not assumed): there is no `--validate-examples` flag and no `--validate-schema` flag. Example *extraction* exists (`--extract-examples`), but automated judgement of whether those examples are consistent or well-chosen does not — that review is manual, in Workflow B. Likewise, no schema validator ships with this skill; validating a model's output against a JSON schema requires an external tool (`jsonschema` is the standard Python choice, but it is not bundled here). Use `--analyze --compare baseline.json` to diff two *prompts* structurally — that compares prompt analyses, not an output against a schema.

**Critical constraint on `--optimize`:** its output is a *candidate*, never a promotion. Heuristic optimization can improve structural metrics while harming edge-case behaviour — exactly the failure the regression loop exists to catch. Every `--optimize` output must go through the A/B and regression gate before it is used.

### 2. Prompt A/B evaluation — `scripts/prompt_tester.py`

Scores two prompt variants against a structured test suite.

```bash
python3 scripts/prompt_tester.py \
  --prompt-a-file prompts/a.txt \
  --prompt-b-file prompts/b.txt \
  --cases-file testcases.json \
  --runner-cmd 'my-llm-cli --prompt {prompt} --input {input}' \
  --format text
```

Input can also come from stdin or a `--input` JSON payload.

**Understand the two modes — this is the most misunderstood part of the tool:**

- **Without `--runner-cmd`: the tool runs in STATIC mode.** It scores the *prompt text itself* using structural heuristics. It never calls a model, it never sees an output. In static mode, "prompt A scored 100" means "prompt A is well-formed," not "prompt A produces good outputs." A user who reads a static score as an output-quality verdict is being misled, and static mode gives both variants near-identical high scores on simple prompts, which looks like a tie but is not evidence of anything behavioural.
- **With `--runner-cmd`: the tool actually invokes the model** via your command, captures real outputs, and grades them per case. This is the mode that answers "which prompt performs better."

If the goal is to compare *behaviour*, `--runner-cmd` is required. Say so explicitly when explaining a result rather than letting the user assume a static score is a performance verdict.

**Test-case design — each case defines:**

```json
{
  "input": "realistic production-like input",
  "expected_contains": ["required markers or content"],
  "forbidden_contains": ["disallowed phrases or unsafe content"],
  "expected_regex": "^\\{.*\\}$"
}
```

This enables deterministic grading across prompt variants: expected content coverage (+), forbidden content violations (−), regex/format compliance (+), output length sanity (±).

**Offline acceptance gates** (from `references/evaluation-rubric.md`):

- Average score ≥ 85
- No case below 70
- Zero critical forbidden-content hits

A prompt that clears these gates is a promotion *candidate*, not a winner — see the two-stage gate below.

### 3. Prompt versioning — `scripts/prompt_versioner.py`

Local JSONL history store with immutable versions.

```bash
python3 scripts/prompt_versioner.py add --name support_classifier --prompt-file prompts/support_v3.txt --author alice
python3 scripts/prompt_versioner.py list --name support_classifier
python3 scripts/prompt_versioner.py diff --name support_classifier --from-version 2 --to-version 3
python3 scripts/prompt_versioner.py changelog --name support_classifier
```

Never overwrite historical versions. Diff before promoting any new version to production.

### 4. RAG evaluation — `scripts/rag_evaluator.py`

```bash
python3 scripts/rag_evaluator.py --contexts retrieved.json --questions eval_set.json
python3 scripts/rag_evaluator.py --contexts ctx.json --questions q.json --metrics relevance,faithfulness,coverage
python3 scripts/rag_evaluator.py --contexts ctx.json --questions q.json --output report.json --verbose
python3 scripts/rag_evaluator.py --contexts ctx.json --questions q.json --compare baseline
```

Reports retrieval metrics (context relevance, Precision@K, Recall@K, MRR, coverage) and generation metrics (answer faithfulness, groundedness), plus issue findings and recommendations.

Note: relevance and faithfulness here are computed by **lexical overlap**, not by an LLM judge or embeddings. That is a deliberate, cheap, reproducible choice — and it means the scores understate semantic equivalence. A correctly-paraphrased answer scores lower than a near-copy. Interpret the numbers comparatively against your own baseline, not as absolute quality.

### 5. Agent orchestration — `scripts/agent_orchestrator.py`

```bash
python3 scripts/agent_orchestrator.py agent.yaml --validate
python3 scripts/agent_orchestrator.py agent.yaml --visualize
python3 scripts/agent_orchestrator.py agent.yaml --visualize --format mermaid
python3 scripts/agent_orchestrator.py agent.yaml --estimate-cost
```

Parses agent definitions (YAML or JSON), validates tool registrations, visualizes execution flows (ASCII or Mermaid), estimates token usage per run, and detects issues such as potential infinite loops or missing tool configuration.

---

## Reference documentation

| File | Contains | Load when the user asks about |
|---|---|---|
| `references/prompt_engineering_patterns.md` | 10 prompt patterns with input/output examples: zero-shot, few-shot, chain-of-thought, role prompting, structured output, self-consistency, ReAct, tree of thoughts, RAG, meta-prompting | "which pattern?", "few-shot", "chain-of-thought", "role prompting" |
| `references/llm_evaluation_frameworks.md` | Evaluation metrics, scoring methods, statistical A/B testing with sample-size math, benchmark datasets, evaluation pipeline design | "how to evaluate?", "measure quality", "compare prompts statistically" |
| `references/agentic_system_design.md` | Agent architectures: ReAct, Plan-and-Execute, tool use / function calling, multi-agent collaboration, memory and state management | "build agent", "tool calling", "multi-agent" |
| `references/prompt-templates.md` | 10 reusable templates: structured extractor, classifier, summarizer, rewrite with constraints, QA pair generator, issue triage, code review summary, persona rewrite, policy compliance check, prompt critique | "prompt template", "give me a starting point" |
| `references/technique-guide.md` | Pattern selection rules, prompt construction checklist, failure-pattern checklist | "which technique?", "what am I missing?" |
| `references/evaluation-rubric.md` | The 0-100 weighted per-case rubric and acceptance gates | "what's the bar?" |

### Pattern selection quick reference

| Pattern | When to use | Example |
|---|---|---|
| Zero-shot | Simple, well-defined tasks where the model has sufficient training knowledge | "Classify this email as spam or not spam" |
| Few-shot | Formatting ambiguity or label edge cases; consistent format needed (3-5 examples) | Provide 3-5 input/output pairs before the task |
| Chain-of-thought | Reasoning, math, multi-step logic | "Think step by step, then give the answer" |
| Role prompting | Specific expertise or perspective needed | "You are an expert tax accountant…" |
| Structured output | Downstream parsing or integration required | Include the schema plus explicit format enforcement |

Selection rule of thumb: zero-shot for deterministic simple tasks; few-shot when formatting or label boundaries are ambiguous; chain-of-thought for multi-step reasoning; structured output the moment another system parses the response; meta-prompting for prompt-improvement loops.

---

## Conflict resolution — the two-stage evaluation gate

The two source skills each define a way to decide between prompt variants, and they are **not interchangeable**:

- The toolkit's rubric is a **deterministic offline grading scheme**: per-case scores on 0-100, aggregated, with gates at avg ≥ 85 / no case < 70 / zero critical forbidden hits.
- The system-design skill's framework is a **statistical online A/B test**: null hypothesis, minimum detectable effect, sample-size calculation, significance testing, and production guardrails (error rate < 1%, latency P95 < 2s, toxicity < 0.1%, cost within budget).

These are two different layers answering two different questions, not two competing answers to one question.

**Resolution — the two-stage gate:**

1. **Stage 1 (offline, cheap):** build an edge-case-rich test suite, grade both prompts with `prompt_tester.py`, and require the offline gates (avg ≥ 85, no case < 70, zero critical forbidden violations). A prompt failing stage 1 does not proceed. A prompt passing stage 1 is a *candidate*.
2. **Stage 2 (online, with confidence):** run the candidate against the incumbent in production as a proper statistical A/B test — pre-declared hypothesis, minimum detectable effect, adequate sample size, and guardrail metrics monitored. Ship only if significance AND effect size AND guardrails all pass.

**Why both stages:** stage 1 alone cannot detect that a prompt improved the benchmark while degrading real usage. Stage 2 alone is too slow and too expensive to use as a filter for obviously broken prompts, and without stage 1 you will ship structurally broken prompts to production just to discover it there. The guardrails matter because a prompt that improves accuracy while tripling latency or cost is not an improvement.

**Confidence: high.** This is the natural composition of the two source skills' own methods, and each is internally coherent; combining them removes neither.

---

## Workflows

### Workflow A — Prompt optimization (improve performance or cut token cost)

1. **Baseline the current prompt:** `prompt_optimizer.py current_prompt.txt --analyze --output baseline.json`
2. **Identify issues** from the report:
   - Token waste (redundant instructions, verbose examples)
   - Ambiguous instructions (unclear output format, vague verbs)
   - Missing constraints (no length limits, no format specification)
3. **Apply the matching pattern:**

   | Issue | Pattern to apply |
   |---|---|
   | Ambiguous output | Explicit format specification |
   | Too verbose | Extract to few-shot examples |
   | Inconsistent results | Role or persona framing |
   | Missing edge cases | Constraint boundaries |

4. **Generate the candidate:** `prompt_optimizer.py current_prompt.txt --optimize --output optimized.txt`
5. **Compare analytically:** `prompt_optimizer.py optimized.txt --analyze --compare baseline.json` — shows token reduction, clarity delta, issues resolved.
6. **Then** run Workflow C. Step 5 alone does not license a promotion.

### Workflow B — Few-shot example design

1. **Define the task clearly:** task, input, output schema.
2. **Select 3-5 diverse examples:**

   | Example type | Purpose |
   |---|---|
   | Simple case | Shows the basic pattern |
   | Edge case | Handles ambiguity |
   | Complex case | Multiple entities / more difficult |
   | Negative case | What NOT to produce |

3. **Format consistently** across all examples — same input shape, same output shape, no variation in style between examples.
4. **Extract and review the examples you wrote:** `prompt_optimizer.py prompt_with_examples.txt --extract-examples --output examples.json`. This pulls the few-shot block out of the prompt so you can inspect it in isolation. There is no automated consistency check in this skill — read the extracted set yourself against the four criteria in step 2 (does each example type appear, is the output shape identical across all of them, do any two examples contradict each other, does the negative case show what to avoid rather than merely being easy).
5. **Test with held-out cases** to confirm the model generalizes beyond your examples rather than memorizing them.

### Workflow C — A/B test and promote (the regression loop)

1. **Store the baseline version:** `prompt_versioner.py add --name <feature> --prompt-file prompts/current.txt --author <name>`
2. **Prepare an edge-case-rich test suite.** Single-case or happy-path-only suites are the leading cause of false confidence. Include the awkward inputs: empty, malformed, adversarial, out-of-scope.
3. **Run the A/B test** with `prompt_tester.py` and a real `--runner-cmd` (not static mode).
4. **Promote only if:** score improves, AND violation count stays at zero, AND the offline gates are met.
5. **Then run stage 2** — the online statistical A/B with guardrails — before any production rollout that matters.
6. **Track post-release feedback** and feed new failure cases back into the test suite. The suite is a living artifact; a suite that never grows is a suite that stopped matching production.

### Workflow D — Structured output design

1. **Define the schema** explicitly, with types, enums, and bounds.
2. **Include the schema in the prompt** in prose the model can follow, not only as a JSON blob.
3. **Add format enforcement:** state that the response must be valid JSON only, no markdown, no explanation, starting with `{` and ending with `}`.
4. **Validate outputs against the schema.** No schema validator ships with this skill, so do this with an external tool — `jsonschema` (Python) or the JSON Schema implementation in your runtime. Validate the *model's actual output*, not the prompt. To confirm your schema is reachable from the prompt text, extract and review it with `prompt_optimizer.py structured_prompt.txt --extract-examples`. This step is the one most often skipped and the one that catches the most breakage: a schema the model cannot satisfy from the prompt alone will be satisfied by hallucination.

---

## Pitfalls

These are the recurring ways this work fails. Every one of them is cheap to avoid and expensive to discover late:

1. **Picking prompts from single-case outputs.** Always use a realistic, edge-case-rich test suite.
2. **Changing the prompt and the model simultaneously.** You cannot attribute the result to either. Isolate variables.
3. **Missing `forbidden_contains` checks.** Without explicit forbidden-content checks, a prompt that drifts into unsafe or off-brand output looks fine on the coverage metric.
4. **Editing prompts without version metadata, author, or change rationale.** Every revision gets an immutable version with a note.
5. **Skipping semantic diffs before deploying.** Diff before promoting, every time.
6. **Optimizing one benchmark while harming edge cases.** Track the full suite, not the headline average.
7. **Model swap without rerunning the baseline A/B suite.** A model change invalidates every prior prompt comparison.
8. **Reading a static-mode score as an output-quality verdict.** See the `prompt_tester.py` mode warning above.
9. **Promoting on a heuristic clarity score.** See the two-stage gate.

---

## Pre-promotion checklist

- [ ] Task intent is explicit and unambiguous
- [ ] Output schema or format is explicit
- [ ] Safety and exclusion constraints are explicit
- [ ] No contradictory instructions
- [ ] No unnecessary verbosity tokens
- [ ] Offline A/B score improves and violation count stays at zero
- [ ] Offline gates met (avg ≥ 85, no case < 70, zero critical violations)
- [ ] Version recorded with author and change rationale
- [ ] Diff reviewed against the previous version
- [ ] Guardrails defined if this goes to production (error rate, latency, cost, safety)

---

## Versioning and rollout policy

- Use semantic prompt identifiers per feature (`support_classifier`, `ad_copy_shortform`), not generic names.
- Record author and change note for every revision.
- Never overwrite historical versions.
- Diff before promoting a new prompt to production.
- Rollout: baseline version → candidate prompt → A/B suite on identical cases → promote only if the winner improves the average with zero violations → track post-release feedback and feed failures back into the suite.

---

## Confidence and unverified claims

| Item | Status |
|---|---|
| The 10 prompt patterns and their selection guidance | Standard, well-established prompt engineering technique. Safe. |
| Offline acceptance gates (avg ≥ 85, no case < 70, zero critical forbidden hits) | A **designed rubric**, not a calibrated standard. The thresholds are defensible defaults; they are not derived from a benchmark. Tune them to your own task's difficulty rather than treating 85 as universal. |
| Online A/B guardrails (error < 1%, latency P95 < 2s, toxicity < 0.1%) | Also a designed default set. Reasonable starting thresholds; the right values are product-specific. A 2-second P95 target is wildly wrong for a batch job and dangerously loose for a real-time assistant. |
| Sample-size math (z-scores, MDE tables) | Standard frequentist statistics. Correct as written. The tables assume a 50% baseline and 80% power — different baselines change the required n substantially. |
| Token estimation ratios in `prompt_optimizer.py` | A **chars-per-token approximation** per model family, not a real tokenizer. Use it for relative comparison and cost magnitude, never for exact budgeting or billing. |
| Clarity and structure scores in `prompt_optimizer.py` | **Heuristic only.** Computed from structural and lexical features. Explicitly not a behavioural measure — this is the basis of the "never promote on a clarity score" rule. |
| `rag_evaluator.py` relevance and faithfulness metrics | Computed by **lexical overlap**, not embeddings or an LLM judge. Cheap and reproducible; biased against correct paraphrase. Interpret comparatively against your own baseline only. |
| Cost estimates from `--tokens` and `agent_orchestrator.py --estimate-cost` | Order-of-magnitude estimates from token approximations. Pricing changes; do not use for budget commitments. |
| Agent architectures (ReAct, Plan-and-Execute, multi-agent) | Well-established literature. Safe. |
| The `prompt_tester.py` static-mode behaviour | **Verified by inspection and by running it.** Confirmed: without `--runner-cmd`, no model is invoked and both variants receive heuristic scores. This is documented explicitly in this skill because it is the easiest way to misread the tool's output. |
| Example validation and schema validation | **Confirmed absent.** `prompt_optimizer.py` exposes no `--validate-examples` and no `--validate-schema`; both error with `unrecognized arguments`. Extraction (`--extract-examples`) is the supported substitute for examples, and schema checking needs an external tool. Documented in the Scripts section and in Workflows B and D. |

**Operational caveats:**

- `agent_orchestrator.py` parses a *subset* of YAML with a built-in parser (`parse_yaml_simple`) — it does not use PyYAML, so there is no dependency to install. The subset covers the indented key-value and list forms shown in this skill's examples. It does not handle block scalars (`|`, `>`), flow-style collections at depth, anchors and aliases, or multi-document files, and deeply nested lists-of-lists may parse flat. If a config uses any of those, JSON input is the safe path — `.json` files are parsed by the standard library. `rag_evaluator.py` reads `--contexts` and `--questions` as JSON only, with no YAML path at all.
- Nothing in this skill calls an LLM on its own. `prompt_tester.py` needs a `--runner-cmd` you supply, and `prompt_optimizer.py --optimize` transforms prompt text locally. If the user expects the skill to call their model, that expectation needs correcting up front.

---

## Related skills

- **code-reviewer** — when the prompt ships inside code and the surrounding implementation needs review; this skill covers the prompt, not the harness.
- **eval** — for broader model or agent evaluation beyond prompt variants.
- **marketing-context** — when prompts generate marketing copy, the context document supplies the voice and customer-language constraints the prompt should encode.
