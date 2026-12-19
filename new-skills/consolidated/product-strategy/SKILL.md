---
name: product-strategy
description: "Strategic product planning and OKR cascade skill for product leadership. Use when creating quarterly OKRs, cascading goals from company to product to team level, defining product goals/KPIs or a product scorecard, choosing a product strategy type (growth, retention, revenue, innovation, operational), building a product roadmap goal hierarchy, reviewing goal alignment across teams, or drafting a quarterly product strategy brief. Trigger phrases - \"quarterly OKRs\", \"cascade OKRs\", \"OKR cascade\", \"company to team goals\", \"product goals for next quarter\", \"product KPIs\", \"product scorecard\", \"alignment score\", \"which strategy type\", \"growth vs retention strategy\", \"product strategy brief\", \"goal hierarchy\", \"team OKRs don't link up\", \"one team owns everything\"."
version: 2.0.0
metadata:
  family: product-strategy
  domain: product / business
  source_skills:
    - product-strategist
  consolidated_from: /root/.claude/skills/product-strategist
  consolidated_date: 2026-09-18
  artifacts:
    - scripts/okr_cascade_generator.py
    - assets/okr_template.md
    - references/okr_framework.md
    - references/strategy_types.md
    - references/examples/sample_growth_okrs.json
---

# Product Strategy

Strategic planning toolkit for product leadership (Head of Product / CPO / senior PM): pick the
right strategy type for the quarter, translate it into a company → product → team OKR cascade,
score the cascade for alignment, and run the quarterly rhythm that keeps it honest.

Everything here is self-contained in this skill directory. Nothing is read from old member
directories.

---

## When to use

Use this skill when the task is any of:

- **Quarterly OKR planning** — "help me write Q3 OKRs", "cascade these company goals to the product org and teams".
- **Goal definition** — "what should product's goals be this quarter", "define product KPIs / a product scorecard".
- **Strategy selection** — "should we focus on growth or retention this quarter", "which strategy type fits our stage".
- **Alignment review** — "team OKRs don't link up", "one team owns everything", "are these goals aligned across teams".
- **Goal hierarchy / roadmap articulation** — "show how team work ladders to the annual goal".
- **Strategy brief** — a one-page quarterly product strategy document for stakeholders.

**When NOT to use** — use the sibling skill instead:

| Task | Better skill |
|------|--------------|
| Choosing a metric framework (AARRR, North Star, HEART), cohort/funnel analysis | `product-analytics` |
| Validating an opportunity before committing to it (interviews, assumption mapping, experiments) | `product-discovery` |
| Positioning, ICP, battlecards, competitive enablement, launch GTM | `product-marketing-gtm`, `product-launch-gtm` |
| Deep competitor feature teardown | `competitive-teardown`, `competitive-intel` |
| Communicating/presenting an existing roadmap to stakeholders | `roadmap-communication` |
| Backlog prioritization and sprint execution | `agile-product-owner`, `project-management` |

---

## Modes / frameworks

### Mode 1 — Strategy selection

Five strategy types, each with its own objectives, key results, team allocation, and metric set.
Pick with the decision matrix; the generator implements all five (`growth` | `retention` | `revenue`
| `innovation` | `operational`).

| If your priority is... | Primary | Secondary |
|---|---|---|
| Scaling user base | Growth | Retention |
| Reducing churn | Retention | Revenue |
| Increasing ARPU | Revenue | Retention |
| Market differentiation | Innovation | Growth |
| Improving efficiency | Operational | Revenue |
| New market entry | Growth | Innovation |

By company stage: Pre-PMF → Innovation; Early Growth → Growth; Growth → Growth + Retention;
Scale → Revenue + Retention; Mature → Operational + Revenue.

Multi-strategy quarters are normal — see "Balanced OKR set" in `references/strategy_types.md`
(e.g. Growth 60 / Retention 40). The generator emits one strategy per run; for a blended quarter,
generate the primary strategy, then hand-add the secondary objectives (keep 3-5 objectives per
level total, not 6-10).

**Selection checklist** (answer before choosing — from `strategy_types.md`):
1. What is the company's #1 priority this quarter?
2. What metrics is leadership being evaluated on?
3. Where are the biggest gaps vs competitors?
4. What does customer feedback emphasize?
5. What can we realistically move in 90 days?

### Mode 2 — OKR cascade generation (scripted)

`scripts/okr_cascade_generator.py` emits a full company → product → team cascade with alignment
scores. This is the fastest mode and the only one that computes alignment metrics.

### Mode 3 — Manual OKR planning (template)

`assets/okr_template.md` is a fill-in planning template (objectives → key results table with
Baseline / Target / Current / Status → initiatives → weekly check-in → end-of-quarter scoring).
Use it when you want human-written, curated OKRs rather than generated ones, or when tracking a
live quarter after generation.

### Mode 4 — Alignment audit

Score an existing cascade: vertical alignment (parent links), horizontal alignment (objectives
jointly owned by 2+ teams), coverage (company KRs with a product owner), balance (even load across
teams). The generator computes all four; see "Conflict resolution R3" for which ones actually
discriminate.

---

## Conflict resolution (explicit decision rules)

These are the resolutions reached when the source documents disagreed. Apply them as stated.

**R1 — Weekly vs bi-weekly check-ins.** `assets/okr_template.md` says weekly; the framework's
pitfalls and checklist say bi-weekly. Both are conditionally true:
- **Team-level KR check-in: weekly**, lightweight (confidence, progress, blockers, asks). This is
  the template's "Weekly check-in".
- **Product-level OKR review: bi-weekly**, cross-team, where forecasts and KR conflicts get resolved.
- **Formal mid-quarter review: week 6** of the quarterly rhythm, no exceptions.

**R2 — Generated vs hand-written OKRs.** The generator and the template are complementary modes,
not competing ones. **Use the generator when** you need a complete first draft fast, want alignment
scores, or are restructuring the org. **Use the template when** the quarter is already live, targets
must come from real baselines the script doesn't know, or the cascade needs bespoke objectives the
five strategy types don't cover. Never paste generated OKRs into a live quarter without editing
numbers to reality.

**R3 — Which alignment scores mean something.** The framework's older text set "vertical >90%,
coverage >80%" as quality targets. That advice is superseded: in a generated cascade vertical and
coverage are **structural by construction** (every child carries a parent link, every company KR
gets a product counterpart) so they read 100% on every fresh run. Treat them as a **checksum** —
they only drop below 100% after manual editing breaks a link. The scores that actually discriminate
between cascade designs are **horizontal alignment** (cross-team coordination; low = single-team
silos) and **balance** (even load; low = overloaded or idle teams). Benchmarks: horizontal >75%
(red flag <50%), balance >80% (red flag <60%), overall >80% (red flag <65%). Because the structural
dimensions are weighted 60%, a cascade with no shared objectives caps near 80% overall — that is
intentional, it makes siloed designs visible.

**R4 — Additive vs ratio metrics down the cascade.** Volume/flow metrics (MAU, segment users, ARR)
are **partitioned** by contribution share and reworded as explicit contributions
("Contribute 45,000 toward MAU (company target: 150,000)"). Ratio/score metrics (percentages, NPS,
coefficients, growth rates) are **shared** at every level — a 60 NPS target does not become 18 at
product level. Do not hand-"fix" a shared KR by dividing it.

**R5 — Contribution percentages.** Product → company defaults to 30% (`--contribution`, sensible
range 0.2–0.5). Team → product defaults to an **even split** (1 / number of teams). Because real
teams are unequal in size and strategic weight, the even split is a starting point: edit team
targets after generation rather than accepting them verbatim. `--contribution` must be >0 and ≤1.

**R6 — KR scoring expectations.** Sources differ slightly ("0.7 = success" vs "target 0.6–0.7
average"). Resolution: **0.7 is success for a stretch KR; a healthy quarter averages 0.6–0.7 across
all KRs.** Consistently hitting 1.0 means targets are not ambitious enough.

---

## Step-by-step procedure: quarterly strategic planning

**Step 1 — Choose the strategy.** Run the Mode 1 selection checklist and decision matrix. Note the
primary strategy and, if any, the secondary one.

**Step 2 — Collect real baselines.** The generator ships with plausible sample metrics, but a real
quarter needs real numbers. Gather current and target values for the strategy's metric set (keys
listed under "Script reference" below).

**Step 3 — Configure teams and run the generator.**

```bash
# Growth strategy, default teams (Growth, Platform, Mobile, Data)
python3 scripts/okr_cascade_generator.py growth

# Retention with your actual org structure
python3 scripts/okr_cascade_generator.py retention --teams "Engineering,Design,Data"

# Revenue with 40% product contribution
python3 scripts/okr_cascade_generator.py revenue --contribution 0.4

# Override specific metrics with real baselines
python3 scripts/okr_cascade_generator.py growth --metrics '{"mau_current": 200000, "mau_target": 300000, "mom_growth": 8}'

# Export JSON for OKR tools (Lattice, Ally, Workboard) or further editing
python3 scripts/okr_cascade_generator.py growth --json > q3_okrs.json
```

**Step 4 — Read the alignment scores.** Check horizontal alignment and balance first (see R3).
Vertical/coverage below 100% means a broken link, usually from hand-editing.

**Step 5 — Human-edit the cascade.** Generated OKRs are a draft, not a deliverable:
- Replace sample numbers with real baselines and realistic targets.
- Fix the even team split for unequal teams (R5).
- Adjust team allocation — the script assigns each team a predefined set of objectives per strategy;
  teams it does not recognize are warned on stderr and assigned to objective 1 as supporting. Read
  those warnings and reassign.
- Team level takes the first two KRs of each parent objective by default — add or swap KRs to match
  what each team actually owns.
- If blending a secondary strategy, keep 3-5 objectives per level total.

**Step 6 — Validate before finalizing.**
- [ ] 3-5 objectives per level, 3-5 key results per objective
- [ ] Every KR has a current baseline and a target
- [ ] Every objective has an owner
- [ ] No conflicting objectives across teams
- [ ] Check-in cadence defined (R1)
- [ ] Objectives are outcomes, not outputs ("Improve platform reliability", not "Fix bugs")

**Step 7 — Run the quarter.** Weekly team check-in, bi-weekly product review, week-6 mid-quarter
review, week-12 close with 0.0–1.0 scoring and documented learnings. Use `assets/okr_template.md`
as the living tracker. Quarterly OKRs should ladder up to an annual goal (see "Annual Alignment" in
`references/okr_framework.md`).

---

## Output format

**Dashboard** (default): company / product / team OKRs, an alignment matrix tree
(`CO-1 → PO-1 → GRO-1 (Growth)`), and the five alignment scores with a GOOD / NEEDS ATTENTION /
POOR verdict (thresholds 80% / 60%).

**JSON** (`--json`): machine-readable cascade for OKR tools or post-processing. Schema:

| Level | Key-result fields |
|---|---|
| company | `id`, `title`, `current`, `target`, `unit`, `status` |
| product | `id`, `title`, `contributes_to`, `current`, `target`, `unit`, `target_basis` (`proportional` \| `shared`), `contribution_pct`, `status` |
| team | `id`, `title`, `contributes_to`, `current`, `target`, `unit`, `target_basis`, `status` |

Plus top-level `quarter`, `strategy`, `company`, `product`, `teams`, `alignment_scores`, `summary`
(objective/KR counts), and `config` (teams + contribution). IDs: `CO-n`, `PO-n`, `PO-n-KRm`,
`<TEAMPREFIX>-n`, `<TEAMPREFIX>-n-KRm`. `references/examples/sample_growth_okrs.json` is a complete
example — it is byte-identical to live `growth --json` output, so it doubles as a contract check.

**Strategy brief** (for stakeholders): a one-page document combining (a) the selection checklist
answers, (b) the chosen strategy and why now, (c) the company objectives and their KRs, (d) the
alignment matrix from the dashboard, (e) the top risks to the quarter. Derive it from the generator
output rather than writing it from scratch.

**Team structure signal:** the balance score plus each team's objective count is a quick health check
on org design — a team consistently at zero objectives or carrying the majority of them is a
structuring question, not just a planning one.

---

## Script reference

`scripts/okr_cascade_generator.py [strategy] [options]`

| Option | Description | Default |
|---|---|---|
| `strategy` | `growth` \| `retention` \| `revenue` \| `innovation` \| `operational` | `growth` |
| `--teams`, `-t` | Comma-separated team names | `Growth,Platform,Mobile,Data` |
| `--contribution`, `-c` | Product share of company OKRs (0-1, exclusive of 0) | `0.3` |
| `--json`, `-j` | JSON output instead of dashboard | off |
| `--metrics`, `-m` | JSON object overriding strategy metric defaults | none |

Metric keys available for `--metrics` (per strategy):

- **growth**: `mau_current`, `mau_target`, `mom_growth`, `new_markets`, `seg_users`, `act_current`, `act_target`, `use_cases`, `cac_reduction`, `viral_current`, `viral_target`, `org_current`, `org_target`
- **retention**: `ret_current`, `ret_target`, `nps_current`, `nps_target`, `churn_current`, `churn_target`, `stick_current`, `stick_target`, `csat_current`, `csat_target`, `ticket_reduction`, `ltv_lift`, `ltvcac_current`, `ltvcac_target`, `expansion_lift`
- **revenue**: `arr_current`, `arr_target`, `rev_growth`, `gross_margin`, `arpu_lift`, `t2p_current`, `t2p_target`, `new_tiers`, `exp_lift`, `rev_churn`, `upsell_lift`
- **innovation**: `breakthrough`, `new_rev_pct`, `ttm_reduction`, `recognitions`, `awareness_current`, `awareness`, `parity_reduction`, `unique_caps`, `patents`, `integrations_current`, `integrations`
- **operational**: `cycle_current`, `cycle_target`, `deploy_lift`, `automation_current`, `automation`, `users_per_eng_current`, `users_per_eng`, `cost_reduction`, `uptime`, `incident_reduction`, `enps_current`, `enps_target`, `on_time`

Requires Python 3. No third-party dependencies. Errors exit non-zero with a message on stderr
(bad `--metrics` JSON, contribution out of range). Unknown team names print a warning on stderr and
are assigned to objective 1 as supporting — do not ignore those warnings.

---

## Reference documents

| Document | Contents |
|---|---|
| `references/okr_framework.md` | OKR methodology, cascade model, contribution model, the 3 Cs of objectives, KR anatomy and types, alignment scoring and which dimensions discriminate, pitfalls, quarterly cadence |
| `references/strategy_types.md` | All five strategy types: when to use, company/product/team objective and KR templates, metrics to track, multi-strategy combinations, selection checklist |
| `assets/okr_template.md` | Fill-in quarterly planning and tracking template with check-in and scoring formats |
| `references/examples/sample_growth_okrs.json` | Complete `growth --json` example (matches live output) |

---

## Confidence & unverified claims

**High confidence:**
- The generator's behavior, CLI, output schema, and alignment math — all verified by running every
  strategy, JSON export, custom teams, metric overrides, and both error paths on Python 3.13.
- The additive/ratio distinction (R4) and the structural-vs-discriminating scoring distinction (R3)
  — these are properties of the code, inspectable in `scripts/okr_cascade_generator.py`.
- The sample JSON matching live output — verified by byte-comparison after key stripping.

**Medium confidence:**
- Strategy-selection guidance and company-stage mapping — standard product-management practice,
  internally consistent across the reference docs, but the stage-to-strategy mapping is a
  heuristic, not a rule. Treat as a strong default to argue against, not a prescription.
- Thresholds (horizontal >75%, balance >80%, overall >80%, 0.7 = success, 0.6–0.7 average) —
  widely used OKR conventions, not empirically validated benchmarks. They are decision aids; a
  cascade that scores below threshold but fits the business is still right.

**Low confidence / unverified:**
- The metric *values* shipped as strategy defaults (MAU 100k→150k, NPS 40→60, ARR $10M→$15M, etc.)
  are illustrative samples, not benchmarks for any real company. Never quote them as targets.
- Team allocation tables per strategy (which teams own which objectives) encode one opinion about
  org design. They are meant to be edited; a team that silently inherits objective 1 is a
  placeholder, not a recommendation.
- No claim in this skill is sourced from external references; the frameworks are the ones the
  source skill shipped, coherence-checked and bug-fixed, not re-validated against literature.

---

## Related skills

- `product-analytics` — metric frameworks (AARRR, North Star, HEART) and the analysis behind the
  baselines this skill consumes.
- `product-discovery` — validate opportunities before they become roadmap commitments.
- `roadmap-communication` — present the resulting roadmap to stakeholders.
- `competitive-teardown` / `competitive-intel` — competitive input to strategy selection.
- `agile-product-owner` / `project-management` — execution layer below team OKRs.
