---
name: pm-toolkit
description: Product management toolkit — prioritize a feature backlog with RICE, extract insights from customer interview transcripts, and write PRDs. Use when the user asks to prioritize features or a backlog, score or compare items with RICE/ICE/MoSCoW/Kano, analyze interview transcripts or user research for pain points, jobs-to-be-done, themes and quotes, write a PRD / one-page PRD / feature brief / epic, turn a backlog into a capacity-based roadmap, define success or North Star metrics, run product discovery, or choose between prioritization frameworks.
version: 2.0.0
metadata:
  family: pm-toolkit
  domain: product
  merged_from:
    - name: pm-skills
      role: breadth — catalog of 65 specialized PM skills across 8 installable plugins, used here as the escalation path for domains this toolkit covers lightly
      origin: github.com/phuryn/pm-skills (curated by Paweł Huryn, The Product Compass)
    - name: product-manager-toolkit
      role: depth — three script-backed workflows (RICE prioritizer, interview analyzer, PRD templates) plus the framework reference
  assets:
    - scripts/rice_prioritizer.py
    - scripts/customer_interview_analyzer.py
    - references/frameworks.md
    - references/prd_templates.md
    - references/input-output-examples.md
    - assets/prd_template.md
    - assets/rice_input_template.csv
---

# PM Toolkit

Self-contained product management toolkit: prioritize backlogs, synthesize customer research, and specify what to build. Everything below works offline with the scripts and templates bundled in this skill.

---

## When to use

Trigger this skill when the user needs any of:

- **Prioritize** — "rank these features", "what should we build next quarter", "score this backlog", "RICE / ICE / MoSCoW / Kano", "is this a quick win or a big bet", "fit these into our capacity".
- **Research synthesis** — "what did users say in these interviews", "extract the pain points from this transcript", "find the jobs to be done", "summarize this feedback", "what are the common themes".
- **Specification** — "write a PRD", "one-page PRD", "feature brief", "break this into an epic with user stories", "define success metrics and guardrails".
- **Discovery** — "what are the riskiest assumptions", "how do I test this idea", "build an opportunity solution tree".
- **Framework choice** — "which prioritization framework should I use", "RICE vs ICE vs MoSCoW".

Do **not** use for: pure strategy/canvas work (Product Strategy Canvas, Lean/Business Model Canvas), pricing, competitive battlecards, growth loops, SQL/A-B-test analysis, or PM career utilities — see [Deeper specialization](#deeper-specialization-pm-skills-catalog) for where those live.

---

## Modes

Three modes, chosen by what the user has in front of them. They are complementary, not competing.

### Mode A — Execution toolkit (script-backed)

Use when the user has actual data: a backlog to score, or a transcript to digest. This is the only mode that runs code.

| Workflow | Script | Input → Output |
|----------|--------|----------------|
| **Prioritize** | `scripts/rice_prioritizer.py` | CSV of features → RICE scores, portfolio balance, capacity-based quarterly roadmap |
| **Research** | `scripts/customer_interview_analyzer.py` | Interview transcript → pain points, feature requests, JTBD, sentiment, themes, quotes |
| **Specify** | `assets/prd_template.md` + `references/prd_templates.md` | Problem statement → reviewable PRD |

Paths are relative to this skill's directory.

### Mode B — Framework reference (paper frameworks)

Use when the user is *deciding how to decide*, or needs a framework explained or applied by reasoning rather than script. Full detail in `references/frameworks.md`. Covers: RICE, Value-vs-Effort matrix, MoSCoW, ICE, Kano, customer interview guide, hypothesis template, Opportunity Solution Tree, Jobs to Be Done, North Star Metric, HEART, funnel analysis, feature success metrics, product vision, competitive analysis, GTM checklist.

### Mode C — Deeper specialization (pm-skills catalog)

Use when the user's need exceeds this toolkit's coverage. See [below](#deeper-specialization-pm-skills-catalog).

---

## Conflict resolutions (explicit decision rules)

The two source skills overlap on domain but were written for different purposes — one is a marketplace *catalog* of 65 installable skills, the other is a self-contained *working* toolkit. Where they appear to disagree, these are the rules.

### Rule 1 — Which prioritization method to use

Both sources carry RICE, and both carry several frameworks. They do not contradict each other; they answer different questions. Use this table:

| If the user has… | Use | Why |
|-------------------|-----|-----|
| A real backlog with (estimable) reach and effort, ≥5 items | **RICE via the script** | Produces comparable scores, portfolio balance, and a capacity-fitted roadmap — things reasoning alone cannot do consistently |
| A sprint or release to scope | **MoSCoW** | RICE ranks; MoSCoW commits. Its 60/20/10/0 allocation forces the "won't have" conversation RICE avoids |
| Early-stage, rough estimates, needs a number in 5 minutes | **ICE** | No reach/effort rigor required; 1-10 gut scores |
| A question about *satisfaction* or table-stakes vs delighter | **Kano** | RICE cannot express "absent = furious, present = neutral" |
| A portfolio balance conversation with stakeholders | **Value-vs-Effort 2×2** | Visual, low-math, lands in a meeting |
| Strategic alignment and risk matter more than reach math | pm-skills' `prioritize-features` (impact × effort × risk × strategic alignment) | RICE has no risk or alignment axis — this is a genuine gap, not a duplicate |

**RICE bands are a trap.** `references/frameworks.md` offers absolute bands (1000+ = high priority). Those thresholds are scale-dependent: with reach in the millions every item clears 1000, with reach in the hundreds nothing does. Trust the *relative ranking* the script produces, and re-run the sensitivity check in Step 5 below before finalizing. Confidence: **medium** — the bands are a documented heuristic from the source, but the scale-dependence objection is sound.

### Rule 2 — How to synthesize interviews

Two methods exist and both are conditionally correct:

- **Use the script when:** you need a deterministic, repeatable baseline across many transcripts; you want JSON you can aggregate; you want the extraction auditable rather than invented.
- **Use LLM synthesis (your own reasoning, or pm-skills' `summarize-interview`) when:** you need cross-interview inference, nuance, or JTBD the customer did not phrase in a template sentence.
- **Best: layer them.** Run the script over every transcript for a consistent baseline, then reason over the *aggregated* output to find cross-interview patterns and to write JTBD in the customer's own voice.

The script is heuristic, not intelligent. Known limits — respect them rather than working around them silently:

- **Sentence splitting is punctuation-based** (`[.!?]+`). Raw multi-speaker transcripts with hard-wrapped lines and few periods produce bad sentence boundaries. Clean the transcript first.
- **JTBD patterns are first-person only** (`when I … I want to … so that …`). Third-person narrative yields zero jobs. Convert quotes to the customer's first person, or infer JTBD yourself.
- **Severity/theming is keyword counting.** "Very/extremely/really" → high; word frequency with a stoplist → themes. A transcript can come back with empty themes.
- **Competitor extraction produces false positives** (it captured the word "using" from "tried using Google Docs" in testing). Treat the competitor list as leads, never as fact.
- **English-only.**

Confidence: **high** — these limits were verified by running the script, not assumed.

### Rule 3 — Which PRD template to use

The sources offer templates of different weights. Pick by the work, not by habit:

| Template | When | Length of work |
|----------|------|----------------|
| **Feature Brief** (`references/prd_templates.md`) | Exploration phase, hypothesis not yet validated | ~1 week |
| **One-Page PRD** | Simple feature, single team, clear problem | 2-4 weeks |
| **`assets/prd_template.md`** (problem-first) | **Default for most real work** — cross-team or not | 6-8 weeks |
| **Standard PRD** (11 sections, `references/prd_templates.md`) | Large, multi-team, regulatory or infra-heavy | 8+ weeks |
| **Agile Epic** | Sprint-based ongoing delivery | Ongoing |

The bundled `assets/prd_template.md` is the recommended default: it forces evidence for the problem ("how do we know this is a problem"), a **guardrail metric** (what must not worsen), an explicit out-of-scope section, and a decision log. The 11-section Standard PRD is a superset for when architecture, API, and data-model sections will actually be read.

### Rule 4 — How many interviews

- **5-8 per segment** for a discrete study (source: Mode A workflow). This is a *sample size*.
- **Continuous discovery** — weekly customer contact as an ongoing practice (source: pm-skills / Teresa Torres). This is a *cadence*.

These are not in conflict; they answer different questions. A team doing continuous discovery still runs discrete studies with sample sizes. Confidence: **high**.

### Rule 5 — Pattern thresholds

"3+ mentions = a pattern" (Mode A synthesis step) is a heuristic, not a threshold with evidence behind it. Use it as a triage signal — three mentions of a low-severity irritation matters less than one mention of a job-stopping failure. Severity and frequency must be read together. Confidence: **low**.

---

## Step-by-step procedure

A full cycle, discovery to shipped-and-measured. Run the steps the user needs; do not invent upstream work they did not ask for.

### 1. Scope the ask

Determine which mode applies (see *When to use*). If the user wants a prioritized roadmap, you need a backlog. If they want a PRD, you need a problem with evidence. Say out loud what you are missing.

### 2. Gather inputs

- Feature sources: customer feedback and support tickets, sales/CRM blockers, technical debt from engineering, strategic initiatives from leadership.
- Research sources: transcripts, survey responses, NPS comments, churn interviews.

### 3. Score and prioritize (Mode A)

```bash
# Generate a starter backlog in the exact format the script expects
python scripts/rice_prioritizer.py sample

# Or start from the bundled template
cp assets/rice_input_template.csv features.csv

# Score, balance the portfolio, fit to capacity
python scripts/rice_prioritizer.py features.csv --capacity 15

# Machine-readable outputs for other tools
python scripts/rice_prioritizer.py features.csv --output json
python scripts/rice_prioritizer.py features.csv --output csv
```

**Required CSV format** (the script is strict about both column names and value vocabularies — a template with numeric impact or a `feature` column header silently produces wrong scores):

```csv
name,reach,impact,confidence,effort,description
Onboarding Flow,20000,massive,high,s,Improve new user onboarding
```

| Column | Values |
|--------|--------|
| `name` | free text |
| `reach` | number of users affected per quarter |
| `impact` | `massive` (3x), `high` (2x), `medium` (1x), `low` (0.5x), `minimal` (0.25x) |
| `confidence` | `high` (100%), `medium` (80%), `low` (50%) |
| `effort` | `xl` (13), `l` (8), `m` (5), `s` (3), `xs` (1 person-months) |

Read the portfolio section of the output for: quick wins vs big bets mix, effort concentration (an all-XL portfolio is a red flag), and strategic-alignment gaps. Ideal mix per the source: ~40% quick wins, 30% big bets, 20% fill-ins, 10% buffer.

### 4. Synthesize research (Mode A + Rule 2)

```bash
# Clean the transcript first: one speaker's content, real punctuation,
# customer's own first-person voice
python scripts/customer_interview_analyzer.py interview.txt
python scripts/customer_interview_analyzer.py interview.txt --json
```

Then group pain points across interviews, map recurring ones to opportunity areas (Opportunity Solution Tree, `references/frameworks.md`), and prioritize opportunities by frequency × severity. Write solution hypotheses in the template:

```
We believe that [building this feature]
For [target user segment]
Will [achieve this measurable outcome]
We'll know we're right when [metric moves by X%]
We'll know we're wrong when [falsification criteria]
```

### 5. Validate before committing

Do not finalize a roadmap or PRD without working through:

- [ ] Top priorities compared against strategic goals
- [ ] Sensitivity analysis — what if estimates are wrong by 2×?
- [ ] Dependency check between features (the script does **not** model dependencies; this is a known RICE limitation)
- [ ] Effort estimates validated with engineering
- [ ] Blind-spot review with key stakeholders
- [ ] 20% capacity reserved for maintenance/unplanned work

### 6. Specify (Mode A + Rule 3)

Copy the right template (Rule 3). Every PRD must lead with the problem, define success metrics up front, state out-of-scope explicitly, and record trade-off decisions. Review with engineering (feasibility), design (experience gaps), sales (market validation), and support (operational impact).

### 7. Measure after launch

Compare actual metrics against targets at week 1 (adoption, activation), week 4 (retention, depth), week 8 (satisfaction, business impact). Document what worked, update estimation-accuracy data, share learnings.

---

## Output format

Match the user's ask; do not dump everything.

- **Prioritization** → the script's ranked table, then a 3-5 line read of the portfolio (quick-win/big-bet balance, effort concentration, any alignment gap), then the capacity-fitted roadmap. Flag anything that needs a human decision.
- **Research synthesis** → pain points with severity and supporting quotes, feature requests with priority, JTBD statements in the customer's voice, themes, and 3-5 quotable lines. State what the tool's heuristics could not determine.
- **PRD** → the filled template, complete enough to hand to engineering, with placeholders only for facts the user must supply.
- **Framework question** → the framework, when it applies, when it does not, and a worked example.

Always cite which mode produced the answer.

---

## Deeper specialization (pm-skills catalog)

This toolkit covers prioritization, research synthesis, and specification well. For adjacent PM work, `phuryn/pm-skills` (source: `pm-skills`) packages 65 skills and 36 chained workflows across 8 plugins. When the user's need sits in one of these areas, say so and point at the plugin — do not improvise a shallow version.

| Domain | Plugin | Representative skills / commands |
|--------|--------|----------------------------------|
| Discovery, experiments, assumption testing, OSTs, interviews | `pm-product-discovery` | `brainstorm-ideas`, `identify-assumptions`, `prioritize-assumptions`, `brainstorm-experiments`, `opportunity-solution-tree`, `interview-script`; commands `/discover`, `/brainstorm`, `/triage-requests`, `/interview`, `/setup-metrics` |
| Vision, business models, pricing, macro environment | `pm-product-strategy` | `product-strategy`, `startup-canvas`, `value-proposition`, `lean-canvas`, `business-model`, `monetization-strategy`, `pricing-strategy`, `swot-analysis`, `pestle-analysis`, `porters-five-forces`, `ansoff-matrix`; commands `/strategy`, `/business-model`, `/market-scan`, `/pricing` |
| OKRs, roadmaps, sprints, retros, release notes, stakeholder management | `pm-execution` | `create-prd`, `brainstorm-okrs`, `outcome-roadmap`, `sprint-plan`, `retro`, `pre-mortem`, `stakeholder-map`, `user-stories`, `prioritization-frameworks`; commands `/write-prd`, `/plan-okrs`, `/sprint`, `/pre-mortem`, `/stakeholder-map` |
| Personas, segmentation, journey maps, market sizing, competitor analysis | `pm-market-research` | `user-personas`, `market-segments`, `customer-journey-map`, `market-sizing`, `competitor-analysis`, `sentiment-analysis`; commands `/research-users`, `/competitive-analysis`, `/analyze-feedback` |
| SQL generation, cohort analysis, A/B test analysis | `pm-data-analytics` | `sql-queries`, `cohort-analysis`, `ab-test-analysis`; commands `/write-query`, `/analyze-cohorts`, `/analyze-test` |
| Beachhead, ICP, messaging, growth loops, GTM motions, battlecards | `pm-go-to-market` | `gtm-strategy`, `beachhead-segment`, `ideal-customer-profile`, `growth-loops`, `gtm-motions`, `competitive-battlecard`; commands `/plan-launch`, `/growth-strategy`, `/battlecard` |
| Marketing ideas, positioning, value props, naming, North Star | `pm-marketing-growth` | `marketing-ideas`, `positioning-ideas`, `value-prop-statements`, `product-name`, `north-star-metric`; commands `/market-product`, `/north-star` |
| Resume review, NDAs, privacy policies, proofreading | `pm-toolkit` | `review-resume`, `draft-nda`, `privacy-policy`, `grammar-check` |

Installation (Claude Code):

```bash
claude plugin marketplace add phuryn/pm-skills
claude plugin install pm-product-discovery@pm-skills   # etc.
```

**Do not represent these as installed.** They are external and must be installed by the user. If a needed framework is absent and the user will not install, apply the framework from first principles and say that you are doing so.

---

## Common pitfalls to avoid

| Pitfall | Prevention |
|---------|------------|
| **Solution-first** — jumping to features before understanding problems | Start every PRD with the problem statement and the evidence for it |
| **Analysis paralysis** | Time-box research phases |
| **Feature factory** — shipping without measuring | Define success metrics before building; include a guardrail metric |
| **Ignoring tech debt** | Reserve 20% capacity for platform health |
| **Stakeholder surprise** | Weekly async updates, monthly demos |
| **Metric theater** | Tie metrics to user value delivered, not vanity counts |
| **Inflated RICE** | Sanity-check reach estimates; they are the most gameable input |
| **Everything is "Must Have"** | Document "Won't Have" explicitly; it is the output of MoSCoW |

---

## Confidence & unverified claims

| Claim | Confidence | Basis |
|-------|-----------|-------|
| RICE formula, value vocabularies, effort-to-person-month map | **High** | Verified by reading the script and reproducing its documented example |
| The three workflows produce the outputs claimed | **High** | Both scripts executed during merge; outputs captured in `references/input-output-examples.md` |
| Ideal portfolio mix ~40/30/20/10; MoSCoW 60/20/10/0; 20% capacity reserve; 5-8 interviews per segment | **Medium** | Internally consistent across both sources, repeated in multiple places — but these are practitioner rules of thumb, not measured results. Present as conventions, not facts |
| "3+ mentions = pattern" | **Low** | Heuristic with no stated evidence; use as a triage signal only (Rule 5) |
| Absolute RICE bands (1000+ = high priority) | **Low** | Scale-dependent; prefer relative ranking (Rule 1) |
| Funnel benchmarks (D1 40%, D7 20%, D30 10%; 2-5% free→paid) | **Low** | Plausible-sounding industry figures of unverified provenance; cite as rough orientation, never as a target |
| North Star examples by company (Spotify, Airbnb, Slack, Dropbox, Netflix) | **Medium** | Widely repeated; treat as illustrative, and companies change these metrics over time |
| pm-skills catalog contents and install commands | **Medium** | Taken from the source README as-is; not re-verified against the live repo, and the catalog will drift over time |

Claims that were **removed** rather than carried: the source's stale example output (numbers did not match the script's actual behavior — see merge notes below), the marketplace's installation instructions for non-Claude tools, and an unrelated Windows VM troubleshooting fix.

---

## Merge notes (what changed, and why)

Consolidating `pm-skills` (catalog) and `product-manager-toolkit` (working toolkit) required fixing defects found by running the scripts, not just reading them:

1. **`customer_interview_analyzer.py` JSON flag.** The source documented `python ... interview.txt json` (positional). The script accepts only `--json`; the documented form errors with `unrecognized arguments: json`. Documentation corrected to `--json`; the script is unchanged.
2. **`rice_prioritizer.py` CSV output was corrupt.** It joined fields with commas without quoting, so any description containing a comma split across columns and broke downstream parsing. Now uses `csv.DictWriter`. Verified with a round-trip.
3. **`assets/rice_input_template.csv` was incompatible with the script.** It used a `feature` column header (script expects `name`) and numeric impact/confidence/effort values (script expects `massive`/`high`/…, `high`/`medium`/`low`, `xl`/`l`/`m`/`s`/`xs`). Every row scored wrong and every name came back empty. Replaced with the script's own sample data in the correct format.
4. **`references/input-output-examples.md` output was stale.** The documented example numbers (Onboarding 16000, Search 4800, "Total Effort: 19", "Quick Wins: 2", Q1 11/15) did not match the script at all — actual is 20000, 6000, 21, 1, 13/15. Regenerated by running both scripts and capturing real output.
5. **Dropped from `pm-skills`:** install instructions for Gemini/Cursor/OpenCode/Codex/Kiro, the Windows Cowork VM scheduled-task fix, badges, license and contributing sections. These are marketplace logistics, not product management guidance, and the Windows fix is unrelated to the domain.
6. **`pm-skills` had no usable trigger description** ("See README.md in this directory for instructions."), which made the skill effectively undiscoverable. The merged skill carries explicit trigger phrases in frontmatter.
