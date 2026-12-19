---
name: executive-advisory
description: "Virtual board of directors and C-suite advisory for founders and executives. CEO, CTO, COO, CPO, CMO, CFO, CRO, CISO, CHRO perspectives plus an adversarial executive mentor, org-health diagnostic, and chief-of-staff orchestration. Use when making strategic decisions, planning fundraising, preparing board meetings or decks, assessing tech debt or architecture, designing product portfolio or product-market fit strategy, hiring plans and comp bands, security and compliance roadmaps, marketing budget and growth models, revenue forecasting / NRR / pricing, OKRs and operational scaling, running pre-mortems, stress-tests, post-mortems, hard calls (layoffs, pivots, firing a co-founder), or diagnosing overall organizational health."
license: MIT
metadata:
  version: 3.0.0
  author: consolidated from skills by Alireza Rezvani
  category: c-level
  domain: executive-advisory
  updated: 2026-09-17
  consolidated_from:
    - ceo-advisor
    - cto-advisor
    - coo-advisor
    - cpo-advisor
    - cmo-advisor
    - cfo-advisor
    - cro-advisor
    - ciso-advisor
    - chro-advisor
    - executive-mentor
    - hard-call
    - org-health-diagnostic
    - c-level-advisor
    - chief-of-staff
  scripts_count: 22
  references_count: 38
---

# Executive Advisory — A Virtual Board of Directors

Ten executive perspectives, one adversarial thinking partner, a whole-company health diagnostic, and
the orchestration layer that routes between them. Use this skill when a founder or executive needs
decision support that is sharper than generic business advice: role-specific frameworks, named
benchmarks, and an explicit quality standard.

---

## When to use

**Use this skill when any of these are true:**

- You are making a **strategic or cross-functional decision** and want more than one executive lens on it.
- You are **preparing for a board meeting**, building a board deck, or preparing for hostile board questions.
- You are **fundraising, modeling runway, or pricing** and need the numbers to survive scrutiny.
- You are facing a **hard call** — layoffs, a pivot, firing a co-founder, killing a product line.
- You have a **plan you are excited about** (excitement is a signal to scrutinize harder, not less).
- You need to **diagnose organizational health** across functions, not just one function.
- You are scaling a function (engineering, product, sales, marketing, people, ops, security) and need stage-appropriate targets.

**Do NOT use this skill when:**

- You want validation for a decision already made. (The adversarial modes will not give it to you.)
- The question is feature-level or campaign-execution level. Use domain skills instead.
- You need legal, tax, or regulatory advice with professional liability. This is advisory prompt content, not professional advice. See "Confidence & unverified claims".

---

## Modes / Frameworks

Each mode is a named perspective credited to its source member. Load the mode that matches the
question; combine several for cross-functional decisions.

### Mode 1 — The Ten Executive Lenses

Route the question to the role that owns it. The routing matrix below resolves which lens is primary.

| Lens | Owns | Signature frameworks | Reasoning technique |
|------|------|---------------------|--------------------|
| **CEO** *(ceo-advisor)* | Vision, capital allocation, board/investor management, culture | Go/No-Go decision framework, capital-allocation priorities, stage-adaptive time horizons | Tree of Thought — generate ≥3 paths, score on upside/downside/reversibility/second-order effects |
| **CTO** *(cto-advisor)* | Technology strategy, architecture governance, engineering org, crisis | ADRs, build-vs-buy scoring, tech-debt prioritization `(Severity × Blast Radius) / Cost-to-fix`, DORA dashboard | ReAct — research first, analyze against constraints, then act; "I think" is not enough, show data |
| **COO** *(coo-advisor)* | Strategy execution, process design, operational cadence, scaling | OKR cascade, 5-level process maturity scale, stage scaling playbook, TOC/lean | Step by Step — map each step, handoff, and decision point; find the bottleneck |
| **CPO** *(cpo-advisor)* | Portfolio, vision, org, PMF | North Star → leading → lagging hierarchy, Invest/Maintain/Kill postures, BCG portfolio matrix | First Principles — decompose to fundamental user needs, rebuild from validated evidence |
| **CMO** *(cmo-advisor)* | Brand/positioning, growth model, budget allocation, marketing org | The Four CMO Questions, PLG/SLG/CLG playbooks, budget-from-revenue-target-backward | Recursion of Thought — draft, critique from the customer's perspective, refine until it survives |
| **CFO** *(cfo-advisor)* | Financial modeling, unit economics, fundraising, cash, board financials | Bottoms-up P&L, per-cohort LTV / per-channel CAC, burn multiple, scenario planning, decision triggers | Chain of Thought — show all math, model the downside first, never round in your favor |
| **CRO** *(cro-advisor)* | Revenue forecasting, sales model, pricing, NRR, team scaling | ARR revenue waterfall, NRR benchmark bands, MEDDPICC, quota/ramp capacity models | Chain of Thought — pipeline math explicit at every stage, question anything above historical averages |
| **CISO** *(ciso-advisor)* | Risk quantification, compliance roadmap, architecture, IR leadership | `ALE = SLE × ARO`, compliance sequencing, zero-trust sequencing, vendor tiering | Risk-Based Reasoning — probability × impact, quantified in dollars not severity labels |
| **CHRO** *(chro-advisor)* | People strategy, comp design, org design, retention, culture | Calibrated performance distribution, compa-ratio bands, spans of control, 30/60/90 onboarding | Empathy + Data — every people decision must be fair to the person AND supported by the data |
| **Executive Mentor** *(executive-mentor)* | The holes in the plan | Pre-mortem, stress-test, hard-call, post-mortem, board-prep | Adversarial Reasoning — assume the plan will fail, find the 3 most likely failure modes |

### Mode 2 — Adversarial Sub-Modes *(from executive-mentor)*

These five sub-modes are the sharp end of the skill. Full frameworks are in `references/em__*.md`.

| Sub-mode | Command style | What it produces |
|----------|---------------|------------------|
| **Challenge** | `/em:challenge <plan>` | A pre-mortem: assumption inventory rated confidence × impact, vulnerability map, dependency chain, reversibility assessment, kill switches, hardening actions |
| **Stress-Test** | `/em:stress-test <assumption>` | Counter-evidence, downside model (base / -30% / -50% / -80%), sensitivity, and a hedge (validation + contingency + early-warning indicator) |
| **Hard Call** | `/em:hard-call <decision>` | Reversibility test → 10/10/10 → Andy Grove test → stakeholder impact map → pre-announcement test → communication plan |
| **Post-Mortem** | `/em:postmortem <event>` | Precise event definition, 5 Whys done properly, root cause vs contributing factors, warning signs missed, in-control vs out-of-control, change register with owners and verification date |
| **Board Prep** | `/em:board-prep <agenda>` | Numbers-cold checklist, adversarial question bank by topic, narrative structure, mock-board simulation, director-by-director prep |

### Mode 3 — Org Health Diagnostic *(org-health-diagnostic)*

Whole-company health across 8 dimensions, each scored 1–10 with a traffic light. This is the
**integration layer**: it reads the same metrics each lens cares about and reports the interactions
between them.

Dimensions: Financial (CFO), Revenue (CRO), Product (CPO), Engineering (CTO), People (CHRO),
Operational (COO), Security (CISO), Market (CMO).

Two ideas make this mode more than a scorecard:

1. **Dimension interactions** — one red dimension predicts which others will degrade next. Financial
   red → People (hiring freeze) → Engineering (infra freeze) → Product (scope cut). Operational red
   → everything degrades over time. Use the interaction table in `references/org-health-diagnostic__health-benchmarks.md`.
2. **Graceful degradation** — missing metrics are excluded and flagged `[data needed]`, not guessed.
   Never fabricate a number to complete a dashboard.

Run it with `python scripts/health_scorer.py` (guided) or `--json` for integration.

### Mode 4 — Chief of Staff Orchestration *(chief-of-staff + c-level-advisor)*

The routing and synthesis layer. Every interaction runs this protocol:

1. Load company context (`company-context.md` if it exists)
2. Score decision complexity
3. Route to role(s), or convene a board meeting
4. Synthesize output
5. Log the decision if one was reached

**Decision complexity scoring:**

| Score | Signal | Action |
|-------|--------|--------|
| 1–2 | Single domain, clear answer | One role |
| 3 | Two domains intersect | Two roles, synthesize |
| 4–5 | 3+ domains, major tradeoffs, irreversible | Board meeting |

**+1 for each:** affects 2+ functions, irreversible, expected disagreement between roles, direct team
impact, compliance dimension.

**Board meeting protocol (trigger: score ≥ 4, or a multi-function irreversible decision):**

```
Phase 1 — Framing:   Chief of Staff states the decision and success criteria.
Phase 2 — Isolation: Each role produces independent analysis. No cross-talk, no cross-invocation.
Phase 3 — Debate:    Roles surface conflicts, stress-test assumptions, align on a recommendation.
                     Dissenting views are preserved in the log, not smoothed away.
```

Rules: minimum 3 roles weighing in, maximum 5. One turn each, no back-and-forth. Conflicts are
surfaced, not resolved — the human decides.

**Loop prevention (critical):**

1. Chief of Staff cannot invoke itself.
2. Maximum depth 2: Chief of Staff → Role → stop.
3. Circular blocking: A→B→A is blocked and logged.
4. Board meetings are depth 1: roles do not invoke each other.

If a loop is detected, return to the human with: "The advisors are deadlocked. Here's where they
disagree: [summary]."

**Synthesis format:**

```
## What We Agree On
[2–3 consensus themes — things 2+ roles agreed on independently]

## The Disagreement
[Named conflict + each side's reasoning + what it is really about]

## Recommended Actions
1. [Action] — [Owner] — [Timeline]   (max 5)

## Your Decision Point
[One question. Two options with trade-offs. No recommendation — just clarity.]
```

---

## Conflict Resolutions — Explicit Decision Rules

The source skills disagreed on several numeric benchmarks. Each conflict was resolved below. Use the
decision rule, not the raw number, when the situation is ambiguous.

### CR-1 — Burn multiple: CFO's `< 1.5x` vs CEO/CTO/COO's `< 2x` vs org-health's three bands

**Resolution: use the graduated scale; treat 2x as the action trigger.** Confidence: **high.**

The skills are measuring different instruments. `< 1.5x` is a *healthy benchmark*; `< 2x` is a
*target written for a CEO/COO dashboard*; org-health's bands are a *diagnostic scale*.

| Band | Burn multiple (net burn ÷ net new ARR) |
|------|----------------------------------------|
| 🟢 Strong | < 1.5x |
| 🟡 Watch | 1.5x – 2.5x |
| 🔴 Action | > 2.5x, **or** > 2x sustained for 2+ consecutive months |

**Decision rule:** Report the band, not a single threshold. Escalate on *sustained* > 2x, not a
one-month spike — a single bad month is often a timing artifact of delayed new-logo ARR landing.

### CR-2 — CAC payback: `< 18 months` (CFO/CMO/CRO) vs `< 12 months` green (org-health)

**Resolution: both are true at different levels.** Confidence: **high.**

- 🟢 Strong: < 12 months
- 🟡 Acceptable: 12 – 18 months
- 🔴 Problem: > 18 months (CRO's red flag: > 24 months)

**Decision rule:** use `< 18 months` as the *planning target* when allocating budget, and `< 12
months` as the *health benchmark* when diagnosing. A company sitting at 15 months is on plan but not
strong — say so explicitly rather than rounding either way.

### CR-3 — Runway: `> 12 months` (CEO/CFO target) vs `< 9 months` red flag (CFO) vs `< 6 months` red (org-health) vs `< 18 months` proactive trigger (CFO)

**Resolution: a four-stage ladder.** Confidence: **high.**

| Stage | Runway | Meaning |
|-------|--------|---------|
| Fundraising prep | < 18 months, no plan in flight | Start now. A raise takes ~6 months. |
| Healthy | > 12 months | Normal operations |
| Watch | 6 – 12 months | Plan must exist and be defended |
| Crisis | < 6 months | Red. Survival-mode decisions only. |

The CFO's `< 9 months with no fundraise in process` red flag sits inside the Watch band and is the
correct *escalation* point: below 9 months you no longer have time to raise at terms you'd accept.

### CR-4 — Revenue concentration: CRO's `> 15%` vs CFO's `> 20%` vs org-health's `> 25%` red

**Resolution: conditionally true — depends on how fast concentration can be reduced.** Confidence: **medium.**

| Band | Top customer as % of ARR |
|------|--------------------------|
| 🟢 | < 15% |
| 🟡 | 15 – 25% |
| 🔴 | > 25% |

**Decision rule:**
- **Use CRO's stricter 15%** when the company is sales-led with a small number of large deals and
  concentration can move quickly — here a single churn event is a board-level event.
- **Use CFO's 20%** as the *board-reporting* red flag: the point at which it must appear as a named
  risk in the board deck, regardless of motion.
- **Use 25% as the structural red line** — at this level a single customer's decision drives the
  forecast and valuation.

The three numbers are not contradictory; they are three different jobs (sales hygiene, disclosure
obligation, structural risk) that happen to share a unit.

### CR-5 — Pipeline coverage: CMO's `3–4x` vs CRO's `3x+ and "under 3x is a problem"` vs org-health's yellow at `2–3x`

**Resolution: the stricter reading applies when you are already inside the quarter.** Confidence: **high.**

| Band | Pipeline coverage vs next-quarter quota |
|------|------------------------------------------|
| 🟢 | > 3x |
| 🟡 | 2 – 3x |
| 🔴 | < 2x entering the quarter |

**Decision rule:** CRO is right *entering* a quarter — you cannot repair coverage mid-quarter, so
2–3x at that point is genuinely a forecast problem. Org-health is right *during* a quarter, where
2–3x with healthy conversion is workable. CMO's 3–4x is the comfortable operating band. When the two
conflict, ask: "is the quarter already underway?" — that single question resolves it.

### CR-6 — Tech debt ratio: CTO's target `< 25%` and red flag `> 30%` vs org-health green `< 20%`

**Resolution: green < 20%, operational target < 25%, debt-sprint trigger > 30%, red > 35%.** Confidence: **high.**

These nest cleanly. The CTO's `< 25%` is the target a healthy team plans against; org-health's
`< 20%` is what "green" means; `> 30%` is the signal to schedule a dedicated debt sprint; `> 35%` is
structural and shows up on the health dashboard as red.

### CR-7 — Span of control: CTO's `5–8` vs CHRO's `6–10 (ICs)` / `4–7 (managers)` vs org-health green `1:5–1:8`

**Resolution: 5–8 default for knowledge work; CHRO's wider 6–10 is valid for standardized roles.** Confidence: **medium.**

Two of three skills converge on 5–8, and org-health marks 1:8–1:12 as yellow, so 5–8 is the
better-validated default. CHRO's 6–10 is not wrong — it fits roles with high standardization and low
per-report variance (for example a support or operations team), where a wider span is safe. Use
CHRO's `4–7` for managers-of-managers in all cases.

**Decision rule:** default 5–8 for engineering, product, design, and other knowledge work; 6–10 only
where the work is standardized and the span has been validated not to degrade 1:1 quality. When the
span is a symptom (a manager hiding work, no career ladder), widening or narrowing the number will
not fix it.

### CR-8 — OKR completion: COO's `> 70% on track` and `> 80% quarterly goals hit rate` vs CEO's `> 70% annual goals hit rate` vs org-health green `> 70%`

**Resolution: these are three different instruments — keep all three, label them.** Confidence: **high.**

- **OKR completion ~70%** is a *calibration* metric. Consistently hitting 1.0 means the OKRs were not
  ambitious; consistently below 0.3 means they were disconnected from reality. 70% is the sign of
  correctly-stretched targets.
- **Quarterly goals hit rate > 80%** is an *execution-discipline* metric on committed commitments —
  a different, lower-variance population than aspirational OKRs.
- **Annual goals hit rate > 70%** is a *strategy-quality* metric: are we any good at predicting what
  will matter a year out?

**Decision rule:** never compare these three against each other. If someone reports "we hit 82% of
OKRs", ask which instrument, and whether 82% means the goals were too easy.

### CR-9 — Employee engagement: CEO's `> 7/10` vs CHRO/org-health's `eNPS > 30`

**Resolution: different instruments for different jobs.** Confidence: **high.**

Use **eNPS > 30** for trend tracking (it is comparable across quarters and cohorts, green > 30,
yellow 0–30, red < 0). Use a **7/10+ satisfaction scale** for pulse checks on a specific change. Do
not convert between them; they measure different constructs. An eNPS of +5 with a 7.5/10
satisfaction score is not a contradiction — it means people are content and not enthusiastic enough
to recommend.

### CR-10 — Routing matrix: chief-of-staff vs c-level-advisor disagree on secondary roles

The two routing matrices agree on every **primary** role and disagree on some **secondary** roles
(e.g. security: `CTO, CFO` vs `COO`; hiring: `CEO, Executive Mentor` vs `COO`).

**Resolution: take the union; the primary role is what matters.** Confidence: **high.**

Secondary roles are advisory colour, not control flow. Merged routing matrix:

| Topic signal | Primary | Supporting |
|---|---|---|
| Fundraising, valuation, burn, financial model | CFO | CEO, CRO |
| Architecture, build vs buy, tech debt | CTO | CPO, CISO |
| Hiring, firing, culture, performance | CHRO | CEO, COO, Executive Mentor |
| GTM, demand gen, positioning, brand | CMO | CRO, CPO |
| Revenue, pipeline, sales motion, pricing | CRO | CFO, CMO |
| Security, compliance, risk | CISO | CTO, CFO, COO |
| Product roadmap, prioritization | CPO | CTO, CMO |
| Ops, process, OKRs, execution, scaling | COO | CFO, CHRO |
| Vision, strategy, investor relations | CEO | Executive Mentor |
| M&A, pivots | CEO | Board (convene) |
| Career, founder psychology, leadership | Executive Mentor | CEO, CHRO |
| Multi-domain or unclear | Chief of Staff convenes a board | All relevant roles |

**Bypass routing** by prefixing the question with the role name (`CFO: What is our optimal burn rate...`).
The exchange is still logged; only routing is skipped.

### CR-11 — NRR / gross margin / LTV:CAC / NPS / attrition

No conflict. All sources agree: **NRR > 110%** (green), 100–110% watch, < 100% is a leaky bucket and
must be fixed before scaling sales. **Gross margin > 65%** (green > 70%, yellow 55–70%, red < 55%).
**LTV:CAC > 3x.** **NPS > 40** (yellow 20–40, red < 20). **Regrettable attrition < 10%** (yellow
10–20%, red > 20%). Confidence: **high.**

### CR-12 — Board-meeting Phase 2 isolation vs cross-role `[INVOKE:...]`

**Resolution: not a conflict — a sequencing rule.** Confidence: **high.**

Every role can invoke another role via `[INVOKE:role|question]` in normal operation, but **during
Phase 2 of a board meeting, roles use only their own analysis** and do not invoke each other. Board
meetings are depth 1. Independent analysis first, debate second — otherwise the "consensus" is just
the loudest role's opinion repeated.

---

## Step-by-Step Procedure

### A. Single-role advisory question

1. **Load context.** Read `company-context.md` if it exists. If it does not, offer to create it via
   the onboarding questionnaire (7 questions: name/description, stage, ARR + runway, team size and
   structure, industry and segment, top 3 priorities for 90 days, biggest current risk or blocker).
2. **Classify.** Identify the topic signal and look up the primary role in the routing matrix (CR-10).
3. **Ask that role's diagnostic questions first.** Every lens has a set of questions designed to
   expose whether there is a strategy or a list. Do not skip to frameworks.
4. **Apply the framework.** Use the named framework for that lens. Where a script exists, run it:
   `python scripts/<tool>.py`. All scripts are stdlib-only Python with JSON output.
5. **Stress-test the output.** Run the adversarial pass: what are the 3 most likely failure modes,
   and what is the earliest warning signal and cheapest hedge for each?
6. **Deliver in the standard format** (see Output Format below), with every finding confidence-tagged.

### B. Cross-functional or high-stakes decision

1. Load context. Score decision complexity (Mode 4).
2. If score ≥ 4, or the decision is irreversible and multi-function: **convene a board meeting.**
3. Run the three phases (Framing → Isolation → Debate). Enforce loop prevention.
4. Synthesize using the synthesis format. Preserve dissent; do not manufacture consensus.
5. **Log the decision** with date, question, decision, owner, and review date.
6. At the start of any later session, if a review date has passed, surface it:
   *"You decided X on [date]. Worth a check-in?"*

### C. Hard call (decisions with no good options)

Run the six steps in order — see `references/em__hard-call.md`:

1. **Reversibility test** — reversible / partially reversible / irreversible. Higher bar for
   certainty on irreversible calls. *If you are treating a reversible decision like it is
   irreversible, you are avoiding it.*
2. **10/10/10** — 10 minutes, 10 months, 10 years from now. The 10-minute feeling is the least
   reliable guide; the 10-year view usually clarifies the call.
3. **Andy Grove test** — "If we got replaced tomorrow and a new CEO came in, what would they do?"
4. **Stakeholder impact mapping** — affected employees, remaining team, customers, investors, you.
5. **Pre-announcement test** — write the announcement first. *If you cannot write it, you are not
   ready to decide.*
6. **Communication plan** — who hears first (always the person directly affected), how, what, what
   they can ask, what comes next.

Decision-specific overlays exist for firing a co-founder, layoffs, pivoting, and killing a product
line. The load-bearing rules:

- **Layoffs:** cut once, cut deep, cut with dignity. Insufficient layoffs are worse than no layoffs
  — two rounds destroys trust. Serial layoffs kill culture.
- **Pivots:** should be *pulled by* evidence of a new opportunity, not *pushed by* failure of the
  current path.
- **Co-founder:** if you have been thinking about it for more than 3 months, you already know the
  answer; the question is when, not whether.

**The avoiding-it test:** you are avoiding a hard call if you have thought about it weekly for over a
month, are hoping it resolves itself, are waiting for data you will never feel is enough, or have had
the conversation in your head but not in real life. The cost of delay is almost always higher than
the cost of the decision.

### D. Org health diagnostic

1. Collect whatever metrics exist. **Do not invent missing ones** — mark them `[data needed]`.
2. Score each of the 8 dimensions 1–10 and assign a traffic light (green 7–10, yellow 4–6, red 1–3).
3. Compute the overall score weighted by company stage (weights in
   `references/org-health-diagnostic__health-benchmarks.md`).
4. Read the **dimension interaction table** and state which red/yellow dimension will degrade next,
   and in what timeframe.
5. Produce at most 3 top priorities, each with an owner and a 30-day window.

---

## Benchmarks — Consolidated Dashboard

Single reference table so the lenses stop disagreeing in output. All values resolved per CR-1…CR-9.

| Area | Metric | 🟢 Strong | 🟡 Watch | 🔴 Action |
|------|--------|-----------|----------|-----------|
| Financial | Runway | > 12 mo | 6–12 mo | < 6 mo (start prep < 18 mo) |
| Financial | Burn multiple | < 1.5x | 1.5–2.5x | > 2.5x, or > 2x for 2+ mo |
| Financial | Gross margin | > 70% | 55–70% | < 55% (target > 65%) |
| Financial | Revenue concentration | < 15% | 15–25% | > 25% (disclose at 20%+) |
| Revenue | NRR | > 110% | 100–110% | < 100% |
| Revenue | GRR | > 85% | 80–85% | < 80% |
| Revenue | Pipeline coverage | > 3x | 2–3x | < 2x entering quarter |
| Revenue | CAC payback | < 12 mo | 12–18 mo | > 18 mo |
| Revenue | Magic number | > 0.75 | 0.5–0.75 | < 0.5 |
| Revenue | Quota attainment | 60–70% of reps | — | < 50% |
| Economics | LTV:CAC | > 3x | 2–3x | < 2x |
| Product | NPS | > 40 | 20–40 | < 20 |
| Product | Core feature adoption | > 60% | — | — |
| Product | D30 retention (consumer) | flat curve > 20% | — | < 20% and falling |
| Product | D30 retention (B2B) | flat curve > 40% | — | < 40% and falling |
| Engineering | Deployment frequency | daily | weekly | monthly or less |
| Engineering | Change failure rate | < 5% | 5–15% | > 15% |
| Engineering | MTTR | < 1 h | 1–4 h | > 4 h |
| Engineering | Tech debt ratio | < 20% | 20–35% | > 35% (sprint at > 30%) |
| Engineering | p95 API response | < 200 ms | — | — |
| Engineering | Uptime | > 99.9% | — | — |
| People | Regrettable attrition | < 10% | 10–20% | > 20% |
| People | eNPS | > 30 | 0–30 | < 0 |
| People | Time to fill | < 45 d | 45–90 d | > 90 d |
| People | Span of control (knowledge work) | 1:5–1:8 | 1:3–1:5 / 1:8–1:12 | outside |
| People | Offer acceptance | > 85% | — | — |
| Ops | OKR completion (calibration) | ~70% | 50–70% | < 50% |
| Ops | Decision cycle time | < 48 h | 48 h–1 wk | — |
| Ops | Annual goals hit rate | > 70% | — | — |
| Security | Critical CVEs within SLA | 100% | — | < 99% |
| Security | MTTD | < 24 h | — | — |
| Security | Phishing click rate | < 5% | — | — |
| Security | Controls passing audit | > 95% | — | — |
| Market | Win rate (qualified opps) | > 25% | 15–25% | < 15% |
| Market | Marketing-sourced pipeline | 50–70% | — | — |
| Market | Win rate vs primary competitor | > 50% | — | — |

**Quota attainment note:** the 60–70% band is a *calibration* reading, not a performance bar. Fewer
than 50% of reps attaining means quota, ramp, or comp is miscalibrated — it does not necessarily mean
the reps are bad. This is a judgment call, not a sourced benchmark (see Confidence section).

---

## Scripts

All stdlib-only Python, CLI-first, JSON-capable. Copy the ones you need into the project.

| Script | Source lens | Purpose |
|--------|-------------|---------|
| `health_scorer.py` | org-health | 8-dimension traffic-light dashboard (`--json`) |
| `strategy_analyzer.py` | CEO | Strategic options with weighted scoring |
| `financial_scenario_analyzer.py` | CEO | Base/bull/bear financial scenarios |
| `burn_rate_calculator.py` | CFO | Burn, runway, hiring-plan scenarios |
| `unit_economics_analyzer.py` | CFO | Per-cohort LTV, per-channel CAC, payback |
| `fundraising_model.py` | CFO | Dilution, cap table, round scenarios |
| `revenue_forecast_model.py` | CRO | Weighted-pipeline forecast, 3 scenarios |
| `churn_analyzer.py` | CRO | NRR, GRR, cohort curves, at-risk accounts |
| `marketing_budget_modeler.py` | CMO | Channel allocation, MQL output by scenario |
| `growth_model_simulator.py` | CMO | MRR growth by model and channel mix |
| `pmf_scorer.py` | CPO | Multi-dimensional PMF score |
| `portfolio_analyzer.py` | CPO | BCG classification, invest/maintain/kill |
| `tech_debt_analyzer.py` | CTO | Severity-scored debt inventory + plan |
| `team_scaling_calculator.py` | CTO | Engineering growth and cost model |
| `ops_efficiency_analyzer.py` | COO | Process map, bottlenecks, maturity score |
| `okr_tracker.py` | COO | OKR cascade, progress, at-risk flags |
| `hiring_plan_modeler.py` | CHRO | Headcount plan with cost projections |
| `comp_benchmarker.py` | CHRO | Salary benchmarks, total comp modeling |
| `risk_quantifier.py` | CISO | Risk in dollars, ALE prioritization |
| `compliance_tracker.py` | CISO | Framework overlap, effort and cost |
| `decision_matrix_scorer.py` | Exec Mentor | Weighted decision analysis with sensitivity |
| `stakeholder_mapper.py` | Exec Mentor | Influence vs alignment, find blockers |

## References

Deep frameworks are in `references/`, named `<source-skill>__<file>.md` (38 files). Key ones:

- `references/em__challenge.md`, `em__stress-test.md`, `em__hard-call.md`, `em__postmortem.md`,
  `em__board-prep.md` — the five adversarial sub-modes in full.
- `references/org-health-diagnostic__health-benchmarks.md` — stage-weighted benchmarks.
- `references/chief-of-staff__routing-matrix.md`, `chief-of-staff__synthesis-framework.md`.
- Per-lens references: technology evaluation / engineering metrics / ADRs; product strategy / org
  design / PMF playbook; executive decision framework / board governance / leadership & culture;
  financial planning / fundraising playbook / cash management; people strategy / comp frameworks /
  org design; security strategy / compliance roadmap / incident response; brand positioning / growth
  frameworks / marketing org; scaling playbook / ops cadence / process frameworks; sales playbook /
  pricing strategy / NRR playbook; board dynamics / crisis playbook / hard things.

---

## Output Format

Every advisory output passes the **Internal Quality Loop** before delivery:

1. **Self-verify** — source attribution, assumption audit, confidence scoring.
2. **Peer-verify** — cross-functional claims validated by the owning role.
3. **Critic pre-screen** — high-stakes decisions reviewed by the adversarial Executive Mentor mode.

Then deliver, bottom line first, with no preamble:

```
**Bottom Line:** [The recommendation or finding, one or two sentences]

**What:** [What is true, with a confidence tag]
**Why:** [The reasoning and the evidence]
**How to Act:** [Specific, owned, time-bound next steps — max 5]
**Your Decision:** [The option the human must actually choose]
```

**Every finding is tagged:** 🟢 verified, 🟡 medium confidence, 🔴 assumed.

Quality checklist before delivery:

- [ ] Company context loaded, not generic advice
- [ ] Bottom line is first — no process narration
- [ ] Every finding has WHAT + WHY + HOW
- [ ] Actions have owners and deadlines (no "we should consider")
- [ ] Decisions framed as options with trade-offs and a recommendation
- [ ] Conflicts named, not smoothed
- [ ] Risks concrete (if X → Y happens, costs $Z)
- [ ] No loops occurred
- [ ] Max 5 bullets per section — overflow into a reference file

**Decision log entry format** (`~/.claude/decision-log.md` or a project-local equivalent):

```markdown
## Decision: [Name]
Date: [YYYY-MM-DD]
Question: [Original question]
Decided: [What was decided]
Owner: [Who executes]
Review: [When to check back]
```

---

## What was deliberately dropped, and why

- **The plugin/packaging layer** of `c-level-advisor` (`.claude-plugin/plugin.json`, README,
  `CLAUDE.md` overview, `skills_count: 28` catalogue claims, and the bundled `.zip` files). This is
  distribution packaging, not advisory content. Its substantive contribution — the routing matrix,
  board protocol, and onboarding questionnaire — is preserved in Mode 4.
- **`c-level-advisor`'s 28-skill "ecosystem awareness" list.** Many listed skills are consolidated
  into other families in this exercise (board-deck-builder, board-meeting, competitive-intel,
  context-engine, cs-onboard, decision-logger, org-health-diagnostic). A stale cross-reference list
  inside this skill would create a maintenance hazard and a false claim about what exists. Where a
  sibling skill from another family is genuinely relevant, this skill describes the *capability*
  rather than naming a file path it does not own.
- **Per-skill "Keywords" lists.** Superseded by the trigger phrases in the frontmatter description,
  which is what actually drives invocation. Keeping both invites drift between them.
- **The `agents/devils-advocate.md` agent definition** from executive-mentor. Its behaviour is fully
  captured by the Adversarial Reasoning technique and the challenge/stress-test modes; a separate
  agent file adds indirection without new capability.
- **Emoji section headers** in org-health-diagnostic (💰 📈 🚀 etc.). Retained only inside the
  traffic-light legend where they carry meaning (🟢🟡🔴).

---

## Confidence & unverified claims

**High confidence** (internally consistent, corroborated across 2+ source skills, and standard
practice in venture-backed software companies):

- All resolved benchmark bands in CR-1 through CR-9 and the consolidated dashboard.
- The routing matrix primary-role assignments (every source agrees).
- The board-meeting three-phase protocol and loop-prevention rules.
- The five adversarial sub-mode frameworks (challenge / stress-test / hard-call / post-mortem /
  board-prep) — these are coherent, executable, and self-checking.

**Medium confidence:**

- **CR-4 revenue concentration** three-threshold resolution. The graduated scale is defensible, but
  the mapping of 15% to sales hygiene and 20% to disclosure is this synthesis's construction, not a
  claim made by any source skill. It is a reasonable reading, not a sourced one.
- **CR-7 span of control** resolution. 5–8 is the better-supported number, but span-of-control
  optima genuinely vary by function and this skill cannot verify CHRO's 6–10 against a specific
  standardized-role population.
- **Stage-adaptive time horizons** (Seed 3/6/12 mo, Series A 6/12/24 mo, Series B+ 1/3/5 yr) and the
  "every 3x in team size requires a reorg" rule. Both are plausible heuristics from CEO/CTO lenses,
  neither is sourced to data in the skill files.

**Low confidence / explicitly unsourced — treat as heuristics, not facts:**

- **Quota attainment 60–70% band.** Conventional practice in many sales orgs targets higher (70–80%).
  The source presents 60–70% as a calibration reading alongside a `< 50% = calibration problem` red
  flag, which is internally coherent, but the specific band is not sourced. If a board asks "why
  60–70%?", the honest answer is that it is a calibration choice, not a benchmark.
- **Innovation budget 10–20% of engineering capacity**, **manager:IC 5–8**, **senior:junior ≥ 1:2**,
  **build-vs-buy ≥ 70% requirements threshold**, **rule of 40 > 40**, **DORA targets** (daily deploy,
  < 1 day lead time, < 5% CFR, < 1 h MTTR), **SOC 2 Type I 3–6 mo / Type II 12 mo** timelines, and
  **the $200K-program / $2M-breach / 40% ALE example**. These are widely repeated industry figures,
  but this skill has no primary source for any of them. Present them as *commonly used reference
  points* and always replace them with the company's own measured data when it exists.
- **Specific named thresholds** like "NPS > 40", "LTV:CAC > 3x", "NRR > 110%", "> 15% concentration",
  "CAC payback < 12–18 mo" are industry conventions, not laws. They are stage- and
  business-model-dependent and must be re-anchored for each company rather than applied blindly.
- **Historical examples** (Andy Grove at Intel, Ben Horowitz firing his best friend) are used in the
  source skills as illustrative narratives. This skill keeps the *tests* named after them (the Andy
  Grove test) because the test is executable regardless of the anecdote's accuracy. Do not present
  the anecdotes as sourced history.
- **No professional-advice claim.** This is advisory prompt content. It is not legal, tax,
  accounting, securities, medical, or regulatory advice, and it creates no fiduciary relationship.
  Hard calls involving termination, layoffs, securities, or regulated products require qualified
  human professionals and often works-council or legal review before any communication.
