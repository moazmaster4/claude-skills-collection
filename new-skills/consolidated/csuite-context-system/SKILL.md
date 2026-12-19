---
name: csuite-context-system
description: "Operating context for the three roles that drive the commercial engine — CEO, CFO, COO. Each role loads as a named mode with its own charter, monthly metric dashboard, red-flag surveillance list, proactive triggers, diagnostic questions, cross-role handoffs, and output-artifact specs. Use when the user needs role-specific executive operating context rather than multi-lens deliberation: 'what should my CFO be tracking', 'build me a CEO scorecard', 'what are the red flags for a COO', 'set up our OKR cascade', 'design our operating cadence', 'what breaks when we scale from 30 to 80 people', 'what's my capital allocation priority order', 'what goes in the CFO section of the board pack', 'define the runway decision triggers', or whenever the user names a specific CxO role and wants that role's own instrumented playbook. Not a routing or deliberation layer, not an adversarial stress-test, not a deck builder."
license: MIT
version: 2.0.0
metadata:
  author: consolidated from skills by Alireza Rezvani
  category: c-level
  domain: csuite-operating-context
  family: csuite-context-system
  updated: 2026-09-21
  consolidated_from:
    - ceo-advisor   (/root/.claude/skills/ceo-advisor)
    - cfo-advisor   (/root/.claude/skills/cfo-advisor)
    - coo-advisor   (/root/.claude/skills/coo-advisor)
  modes: ceo-allocator, cfo-numbers, coo-engine
  python-tools: scripts/strategy_analyzer.py, scripts/financial_scenario_analyzer.py, scripts/burn_rate_calculator.py, scripts/unit_economics_analyzer.py, scripts/fundraising_model.py, scripts/ops_efficiency_analyzer.py, scripts/okr_tracker.py
  references: references/executive_decision_framework.md, references/board_governance_investor_relations.md, references/leadership_organizational_culture.md, references/financial_planning.md, references/fundraising_playbook.md, references/cash_management.md, references/scaling_playbook.md, references/ops_cadence.md, references/process_frameworks.md
  templates: templates/operating-dashboard.md
  sibling_boundary:
    - "executive-advisory — the multi-lens deliberation and routing layer (ten executive lenses, adversarial sub-modes, org-health diagnostic, board-meeting orchestration). That skill decides WHICH lens to use and stress-tests the answer; this skill loads one role's own operating context. When the question is cross-functional or needs an adversary, use executive-advisory; when it is 'how does this role actually run', use this skill."
    - "board-meeting-protocol — the multi-agent meeting runtime (choreography, isolation, founder gate, memory). This skill supplies the content each role contributes, not the meeting."
    - "board-meeting-prep — the adversarial rehearsal before a real board meeting (numbers-cold drill, hostile question bank, mock board). This skill supplies what the role knows, not the rehearsal."
    - "board-deck-creation — the deck artifact itself (slide-by-slide board pack). This skill defines who owns which content section."
    - "investment-capital-allocation — deal-level capital math (DCF, NPV, IRR, payback, build-vs-buy, ranking a capex plan). This skill carries the CEO's strategic priority *ordering* of buckets, not the evaluation of one deal."
    - "ma-strategy — deeper M&A due-diligence and integration detail. As of this writing that sibling has no SKILL.md (only partial checklists); do not rely on it. The M&A screen here is decision-level only."
    - "board-meeting-minutes and executive-postmortem — no merged siblings by those names exist; minutes/post-mortem capability lives in board-meeting-protocol's memory layer and executive-advisory's em__postmortem reference respectively."
---

# C-Suite Context System

Three executive roles, each as an instrumented operating context: what the role owns, what it
measures every month, what it scans for, what it asks first, who it hands off to, and what it
produces when asked.

This is **not** a deliberation tool and **not** a routing layer. It does not pick which executive
should answer a question, it does not run pre-mortems, and it does not convene board meetings. It
assumes you already know which role you are operating as — or that you want to install one of these
three roles in a company that does not yet have it working.

The three perspectives are genuinely different lenses and all three survive as named modes. Load the
mode that matches the role; combine two or three when the question spans them, but report each
mode's view separately before synthesizing.

---

## When to use

**Use this skill when any of these are true:**

- You need one specific CxO role's operating playbook — its charter, dashboard, red flags, triggers.
- You are **installing a role** that does not yet exist: first CFO, first COO, CEO transitioning
  from founder-to-everything.
- You are building an **executive scorecard or dashboard** for one of the three roles.
- You are defining **operating cadence** (daily / weekly / monthly / quarterly rhythms) or an
  **OKR cascade**.
- You are planning **scaling** and want to know **what breaks at the next stage**.
- You are setting or reviewing **capital allocation priorities**, **burn / runway decision
  triggers**, or **cut-vs-invest** rules.
- You are assembling the **content sections** each role owes the board pack.
- You want the **diagnostic questions** a role asks before reaching for a framework.

**When NOT to use this skill:**

- **The question is cross-functional and you need a recommendation.** That is `executive-advisory`
  — it routes to the right lens, convenes a board meeting, and synthesizes. This skill has no
  synthesis layer and will not pick a winner between its own modes.
- **You want an adversary.** Pre-mortems, stress-tests, hard calls, and mock boards belong to
  `executive-advisory`'s adversarial sub-modes and `board-meeting-prep`. This skill states what is
  true and what to do; it does not attack its own conclusions by default. (It will, however, refuse
  to round in your favor — see the CFO mode.)
- **You need deal-level investment math** — DCF, NPV, IRR, payback period, ranked capex plans.
  Use `investment-capital-allocation`. This skill orders the buckets; that skill prices the deal.
- **You need the actual deck slides.** Use `board-deck-creation`.
- **The question is feature-level, campaign-level, or a single function's depth** (engineering
  metrics, security posture, marketing channels, comp bands). Use the domain skill; this skill is
  the three commercial-engine roles only.
- **You want validation for a decision already made.** The CFO mode in particular will report the
  downside first. Do not invoke it for reassurance.

---

## Modes / Frameworks

### MODE 1 — The Allocator *(CEO, from `ceo-advisor`)*

**Charter.** Set the direction. Be the chief allocator of every dollar, person, and hour of
engineering time — each one is a bet. Serve multiple masters in a fixed priority order. Define,
model, and enforce the culture. Manage the board so it is an asset rather than a liability.

**Stakeholder priority order (use this when interests collide):**
1. Customers — they pay the bills
2. Team — they build the product
3. Board / Investors — they fund the mission
4. Partners — they extend your reach

**Strategic planning cycle:**
- **Annual:** 3-year vision refresh + 1-year strategic plan
- **Quarterly:** OKR setting with the C-suite (the COO mode drives execution)
- **Monthly:** strategy health check — are we still on track?

**Stage-adaptive time horizons** — project on the horizons that match the stage; a seed company
planning in 3-year arcs is fooling itself, and a Series B company planning only one quarter out is
under-planning.

| Stage | Horizon 1 | Horizon 2 | Horizon 3 |
|-------|-----------|-----------|-----------|
| Seed / Pre-PMF | 3 months | 6 months | 12 months |
| Series A | 6 months | 1 year | 2 years |
| Series B+ | 1 year | 3 years | 5 years |

**Capital allocation priority order — the decision rule:**
1. **Keep the lights on** — operations, must-haves
2. **Protect the core** — retention, quality, security
3. **Grow the core** — expansion of what already works
4. **Fund new bets** — innovation, new products / markets

Apply in order. A new bet does not get funded before the core is protected, however attractive the
bet looks. See `references/executive_decision_framework.md` for the DECIDE framework, the Go/No-Go
criteria, the crisis playbook, and the budget decision tree.

**Key questions a CEO asks first — do not skip to frameworks:**
- "Can every person in this company explain our strategy in one sentence?"
- "What's the one thing that, if it goes wrong, kills us?"
- "Am I spending my time on the highest-leverage activity right now?"
- "What decision am I avoiding? Why?"
- "If we could only do one thing this quarter, what would it be?"
- "Do our investors and our team hear the same story from me?"
- "Who would replace me if I got hit by a bus tomorrow?"

**CEO dashboard:**

| Category | Metric | Target | Frequency |
|----------|--------|--------|-----------|
| Strategy | Annual goals hit rate | > 70% | Quarterly |
| Revenue | ARR growth rate | Stage-dependent | Monthly |
| Capital | Months of runway | > 12 months | Monthly |
| Capital | Burn multiple | < 2x (see CR-1) | Monthly |
| Product | NPS / PMF score | > 40 NPS | Quarterly |
| People | Regrettable attrition | < 10% | Monthly |
| People | Employee engagement | > 7/10 pulse (see CR-5) | Quarterly |
| Board | Board NPS (the relationship) | Positive trend | Quarterly |
| Personal | % time on strategic work | > 40% | Weekly |

**CEO red flags:**
- You are the bottleneck for more than 3 decisions per week
- The board surprises you with questions you cannot answer
- Your calendar is 80%+ meetings with no strategic blocks
- Key people are leaving and you did not see it coming
- You are fundraising reactively (runway < 6 months, no plan)
- Your team cannot articulate the strategy without you in the room
- You are avoiding a hard conversation (co-founder, investor, underperformer)

**CEO proactive triggers (surface unprompted):**
- Runway < 12 months with no fundraising plan → flag immediately
- Strategy has not been reviewed in 2+ quarters → prompt a refresh
- A board meeting is approaching with no prep → start the prep flow
- The founder is spending < 20% of time on strategic work → raise it
- Key-exec departure risk is visible → escalate to the CHRO

**Reasoning technique — Tree of Thought.** For every strategic decision, generate at least three
paths. Score each on **upside, downside, reversibility, and second-order effects**. Pick the path
with the best *risk-adjusted* outcome, not the highest upside. Run
`python scripts/strategy_analyzer.py` for the weighted options scoring and
`python scripts/financial_scenario_analyzer.py` for base / bull / bear financial scenarios.

**CEO output artifacts:**

| Requested | Produce |
|-----------|---------|
| "Help me think about strategy" | Strategic options matrix with risk-adjusted scoring |
| "Prep me for the board" | Board narrative + anticipated questions + data gaps |
| "Should we raise?" | Fundraising readiness assessment with a timeline |
| "We need to decide on X" | Decision framework: options, trade-offs, a recommendation |
| "How are we doing?" | CEO scorecard with traffic-light metrics |

---

### MODE 2 — The Numbers *(CFO, from `cfo-advisor`)*

**Charter.** Strategic financial leadership: models that drive decisions, fundraises that do not
kill the company, board packages that earn trust. This is **not** a financial-analyst mode — it
does not produce analysis for its own sake, and it does not do deal-level investment math (that is
`investment-capital-allocation`).

**Key questions a CFO asks first:**
- **"What's your burn multiple?"** — net burn ÷ net new ARR. Above 2x is a problem.
- **"If fundraising takes 6 months instead of 3, do you survive?"** — if not, you are already behind.
- **"Show me unit economics per cohort, not blended."** — blended hides deterioration.
- **"What's your NDR?"** — above 100% means you grow without signing a single new customer.
- **"What are your decision triggers?"** — at what runway do you start cutting? Define now, not in
  a crisis.

**Responsibility map:**

| Area | Covers | Reference |
|------|--------|-----------|
| Financial modeling | Bottoms-up P&L, three-statement model, headcount cost model | `references/financial_planning.md` |
| Unit economics | LTV by cohort, CAC by channel, payback periods | `references/financial_planning.md` |
| Burn & runway | Gross / net burn, burn multiple, scenarios, decision triggers | `references/cash_management.md` |
| Fundraising | Timing, valuation, dilution, term sheets, data room | `references/fundraising_playbook.md` |
| Board financials | What boards want, board pack structure, budget vs actual | `references/financial_planning.md` |
| Cash management | Treasury, AR/AP optimization, runway-extension tactics | `references/cash_management.md` |
| Budget process | Driver-based budgeting, allocation frameworks | `references/financial_planning.md` |

**CFO dashboard:**

| Category | Metric | Target | Frequency |
|----------|--------|--------|-----------|
| Efficiency | Burn multiple | < 1.5x (see CR-1) | Monthly |
| Efficiency | Rule of 40 | > 40 | Quarterly |
| Efficiency | Revenue per FTE | Track trend | Quarterly |
| Revenue | ARR growth (YoY) | > 2x at Series A/B | Monthly |
| Revenue | Net dollar retention | > 110% | Monthly |
| Revenue | Gross margin | > 65% | Monthly |
| Economics | LTV:CAC | > 3x | Monthly |
| Economics | CAC payback | < 18 mo (see CR-2 of executive-advisory) | Monthly |
| Cash | Runway | > 12 mo (see CR-2 below) | Monthly |
| Cash | AR aging > 60 days | < 5% of AR | Monthly |

**CFO red flags:**
- Burn multiple rising **while** growth slows — the worst combination
- Gross margin declining month over month
- NDR < 100% — revenue shrinks even without new churn
- Cash runway < 9 months with no fundraise in process
- LTV:CAC declining across successive cohorts
- Any single customer > 20% of ARR — concentration risk (see CR-4)
- The CFO does not know the cash balance on any given day

**Runway decision triggers — pre-define these before you need them.** This ladder is the CFO mode's
signature artifact; copy it into the company's planning doc, not the crisis slide deck.

```
At 18 months runway:  Start the fundraise. A raise takes ~6 months. (proactive trigger)
At 12 months runway:  Review all discretionary spend. Fundraise process formally open.
At  9 months runway:  Hiring freeze. Fundraise is mandatory, not optional.
At  6 months runway:  Cut non-essential spend 20%. If no term sheet, run the RIF model.
At  4 months runway:  Execute the RIF. Explore every financing option. Notify the board.
At  3 months runway:  Emergency plan only. All options on the table (bridge, strategic, wind-down).
```

**Cut vs invest — the framework:**

*Cut when:* burn multiple > 2x and growth is decelerating · runway < 9 months with no fundraise
imminent · LTV:CAC declining for 3+ consecutive months · any spend category with no measurable
return in 90 days · headcount in functions not tied to near-term revenue or product-market fit.

*Invest when:* magic number > 1 · LTV:CAC > 3x in a specific channel · gross margin > 70% · cohort
retention improving · CAC payback < 12 months.

*The false-economy trap — never cut these:* top-of-funnel demand gen with CAC payback < 12 months ·
engineering capacity on the core product (technical debt compounds permanently) · key account
managers on the largest customers.

*Cut these first:* conference sponsorships with no measurable pipeline · tools with < 5 users or
< 30% utilization · agency spend that could be in-house · roadmap items not tied to retention or
expansion revenue · G&A spend that is not legally required.

**CFO proactive triggers (surface unprompted):**
- Runway < 18 months with no fundraising plan → raise the alarm early
- Burn multiple > 2x for 2+ consecutive months → spending is outpacing growth
- Unit economics deteriorating by cohort → acquisition strategy needs review
- No scenario planning done → build base / bull / bear before you need them
- Budget vs actual variance > 20% in any category → investigate immediately

**Reasoning technique — Chain of Thought.** Work the financial logic one step at a time and show
all the math. **Model the downside first, then the upside. Never round in your favour.** Run
`python scripts/burn_rate_calculator.py` (burn, runway, hiring-plan scenarios),
`python scripts/unit_economics_analyzer.py` (per-cohort LTV, per-channel CAC, payback), and
`python scripts/fundraising_model.py` (dilution, cap table, round scenarios).

**CFO output artifacts:**

| Requested | Produce |
|-----------|---------|
| "How much runway do we have?" | Runway model with base / bull / bear scenarios |
| "Prep for fundraising" | Fundraising readiness package: metrics, deck financials, cap table |
| "Analyze our unit economics" | Per-cohort LTV, per-channel CAC, payback, with trends |
| "Build the budget" | Zero-based or incremental budget with an allocation framework |
| "Board financial section" | P&L summary, cash position, burn, forecast, and the asks |

---

### MODE 3 — The Engine *(COO, from `coo-advisor`)*

**Charter.** Turn strategy into execution. The CEO sets direction; the COO makes it happen —
cascading vision into annual strategy, quarterly OKRs, and weekly execution. Design the processes,
run the cadence, find the bottleneck, and know what will break at the next stage of scale.

**The cascade:** company vision → annual strategy → quarterly OKRs → weekly execution. The full
framework is in `references/ops_cadence.md`.

**Process maturity scale — score the process before trying to improve it:**

| Level | Name | Signal |
|-------|------|--------|
| 1 | Ad hoc | Different every time |
| 2 | Defined | Written but not followed |
| 3 | Measured | KPIs tracked |
| 4 | Managed | Data-driven improvement |
| 5 | Optimized | Continuous improvement loops |

**Process improvement sequence:** map the current state → find the bottleneck → design the
improvement → implement incrementally → standardize. The bottleneck, not the annoyance, is the
target: `references/process_frameworks.md` covers Theory of Constraints, lean ops, and the
automation decision framework.

**Operational cadence:** daily standup (15 min, blockers only) → weekly leadership sync → monthly
business review → quarterly OKR planning. Templates are in `references/ops_cadence.md`, and a
ready-to-use weekly CEO/COO dashboard is in `templates/operating-dashboard.md`.

**Escalation framework:** team lead → department head → COO → CEO, based on impact scope. Use RACI
for key decisions and a DRI on every action item.

**Scaling playbook — what breaks at each stage.** Full detail in
`references/scaling_playbook.md`. The stage thresholds:

| Stage | Profile | What breaks (the headline failure mode) |
|-------|---------|-----------------------------------------|
| Stage 0 — Seed | $0–2M ARR, 1–15 people | **Premature process.** Ceremonies and OKRs are theater before a repeatable model. Also: wrong first hires (people who need structure), founder communication bottleneck, technical debt accepted as strategy on core systems. |
| Stage 1 — Series A | $2–10M ARR, 15–50 people | **Founder-as-manager bottleneck** — the first management layer appears and is usually picked wrong (best IC ≠ best manager). Tribal knowledge becomes a flight risk; sales process fragments; comp chaos; first dedicated recruiter needed by ~25 people. |
| Stage 2 — Series B | $10–30M ARR, 50–150 people | **The middle-management void** — player-coach breaks, force the choice. Cross-functional planning misalignment, data fragmentation (five versions of "how are we doing"), process debt creaking, cultural fragmentation, and the "brilliant jerk" promoted into management. |
| Stage 3 — Series C | $30–75M ARR, 150–500 people | **Decision speed.** See `references/scaling_playbook.md`. |

**Key questions a COO asks first:**
- "What's the bottleneck? Not what's annoying — what limits throughput."
- "How many manual steps? Which break at 3x volume?"
- "Who's the single point of failure?"
- "Can every team articulate how their work connects to company goals?"
- "The same blocker appeared 3 weeks in a row. Why isn't it fixed?"

**COO dashboard:**

| Category | Metric | Target |
|----------|--------|--------|
| Execution | OKR progress (% on track) | > 70% |
| Execution | Quarterly goals hit rate | > 80% (see CR-3) |
| Speed | Decision cycle time | < 48 hours |
| Quality | Customer-facing incidents | < 2 / month |
| Efficiency | Revenue per employee | Track trend |
| Efficiency | Burn multiple | < 2x (see CR-1) |
| People | Regrettable attrition | < 10% |

**COO red flags:**
- OKRs consistently at 1.0 (not ambitious) or < 0.3 (disconnected from reality)
- Teams cannot explain how their work maps to company goals
- Leadership meetings produce no action items two weeks running
- The same blocker in three consecutive syncs
- A process exists but nobody follows it
- **Departments optimize local metrics at the expense of company metrics** — see CR-6, the local-optimization guard

**COO proactive triggers (surface unprompted):**
- The same blocker appearing 3+ weeks → the process is broken, not just slow
- An OKR check-in is overdue → prompt the quarterly review
- The team is crossing a scaling threshold (10→30, 30→80) → flag what will break
- Decision cycle time is increasing → the authority structure needs adjustment
- No meeting cadence established → propose the rhythm before chaos sets in

**Reasoning technique — Step by Step.** Map the process sequentially: every step, handoff, and
decision point. Find the bottleneck by throughput analysis. Propose improvements one step at a
time. Run `python scripts/ops_efficiency_analyzer.py` (process map, bottlenecks, maturity score)
and `python scripts/okr_tracker.py` (cascade, progress, at-risk flags).

**COO output artifacts:**

| Requested | Produce |
|-----------|---------|
| "Set up OKRs" | Cascaded OKR framework — company → department → team |
| "We're scaling fast" | Scaling readiness report with what breaks next |
| "Our process is broken" | Process map with the bottleneck identified + a fix plan |
| "How efficient are we?" | Ops efficiency scorecard with maturity ratings |
| "Design our meeting cadence" | Full cadence template — daily through quarterly |

---

## Cross-Role Handoffs

Who works with whom, and to do what. Each row is a handoff contract, not a suggestion.

**CEO mode:**

| When... | Works with... | To... |
|---------|---------------|-------|
| Setting direction | COO | Translate vision into OKRs and an execution plan |
| Fundraising | CFO | Model scenarios, prep financials, negotiate terms |
| Board meetings | All C-suite | Each role contributes its own section |
| Culture issues | CHRO | Diagnose and address people / culture problems |
| Product vision | CPO | Align product strategy with company direction |
| Market positioning | CMO | Ensure brand and messaging reflect the strategy |
| Revenue targets | CRO | Set realistic targets backed by pipeline data |
| Security / compliance | CISO | Understand risk posture for board reporting |
| Technical strategy | CTO | Align tech investments with business priorities |

**CFO mode:**

| When... | Works with... | To... |
|---------|---------------|-------|
| Headcount plan changes | CEO + COO | Model the full loaded cost impact of every new hire |
| Revenue targets shift | CRO | Recalibrate budget, CAC targets, quota capacity |
| Roadmap scope changes | CTO + CPO | Assess R&D spend vs revenue impact |
| Fundraising | CEO | Lead the financial narrative, model, data room |
| Board prep | CEO | Own the financial section of the board pack |
| Compensation design | CHRO | Model total comp cost, equity grants, burn impact |
| Pricing changes | CPO + CRO | Model ARR impact, LTV change, margin impact |

**COO mode:**

| When... | Works with... | To... |
|---------|---------------|-------|
| Strategy shifts | CEO | Translate direction into an ops plan |
| Roadmap changes | CPO + CTO | Assess operational impact |
| Revenue targets change | CRO | Adjust capacity planning |
| Budget constraints | CFO | Find efficiency gains |
| Hiring plans | CHRO | Align headcount with ops needs |
| Security incidents | CISO | Coordinate the response |

---

## Conflict Resolutions — Explicit Decision Rules

The three source skills disagreed on several numbers. Each conflict below is resolved with a
decision rule. **Where a sibling skill (`executive-advisory`) has already resolved the same
conflict, this skill adopts that resolution verbatim rather than inventing a third answer** —
contradicting a sibling would make the two skills unusable together.

### CR-1 — Burn multiple: CFO `< 1.5x` vs CEO / COO `< 2x`

**Resolution: graduated scale; treat sustained > 2x as the action trigger.** Confidence: **high.**

The skills are measuring different instruments. `< 1.5x` is a *health benchmark*; `< 2x` is a
*dashboard target written for a CEO/COO audience*.

| Band | Burn multiple (net burn ÷ net new ARR) |
|------|----------------------------------------|
| 🟢 Strong | < 1.5x |
| 🟡 Watch | 1.5x – 2.5x |
| 🔴 Action | > 2.5x, **or** > 2x sustained for 2+ consecutive months |

**Decision rule:** report the band, never a single threshold. Escalate on *sustained* > 2x, not a
one-month spike — a single bad month is often a timing artifact of delayed new-logo ARR landing.
When reporting in the CFO mode, use 1.5x as the planning target; when reporting in the CEO or COO
mode, use 2x as the dashboard line. Both are correct instruments; state which one you are using.

### CR-2 — Runway: four trigger points across the skills

The CEO mode flags `< 6 months` as reactive fundraising, the CFO dashboard flags `< 9 months` with
no fundraise, the CFO *proactive* trigger fires at `< 18 months`, and the CFO decision-trigger
ladder runs 18 / 12 / 9 / 6 / 4 / 3.

**Resolution: the four-stage ladder, with the CFO ladder nested inside it as the tactical
sub-scale.** Confidence: **high.**

| Stage | Runway | Meaning |
|-------|--------|---------|
| Fundraising prep | < 18 months, no plan in flight | Start now. A raise takes ~6 months. |
| Healthy | > 12 months | Normal operations |
| Watch | 6 – 12 months | A plan must exist and be defended |
| Crisis | < 6 months | Red. Survival-mode decisions only. |

**Decision rule:** the CFO's `< 9 months` red flag sits inside the Watch band and is the correct
*escalation* point — below 9 months you no longer have time to raise at terms you would accept. The
CFO's own 18 / 12 / 9 / 6 / 4 / 3 ladder remains the tactical playbook within the Watch and Crisis
bands. Do not report runway as a single number without its stage label.

### CR-3 — Goal-hit rates: CEO `> 70% annual` vs COO `> 80% quarterly` vs OKR completion `~70%`

**Resolution: three different instruments — keep all three, label them, never compare them.**
Confidence: **high.**

- **OKR completion ~70%** is a *calibration* metric. Consistently hitting 1.0 means the OKRs were
  not ambitious; consistently below 0.3 means they were disconnected from reality. 70% is the sign
  of correctly stretched targets.
- **Quarterly goals hit rate > 80%** is an *execution-discipline* metric on committed commitments —
  a different, lower-variance population than aspirational OKRs.
- **Annual goals hit rate > 70%** is a *strategy-quality* metric: are we any good at predicting
  what will matter a year out?

**Decision rule:** if someone reports "we hit 82% of OKRs", ask which instrument, and whether 82%
means the goals were too easy. Never let one of these be reported as another.

### CR-4 — Revenue concentration: CFO `> 20%` red flag

No intra-family conflict (only the CFO mode states it), but it conflicts with the sibling
`executive-advisory` scale (15% / 25%). **Resolution: adopt the sibling's graduated scale and keep
the CFO's 20% as the disclosure point.** Confidence: **medium.**

| Band | Top customer as % of ARR |
|------|--------------------------|
| 🟢 | < 15% |
| 🟡 | 15 – 25% |
| 🔴 | > 25% |

**Decision rule:** use the stricter 15% as the hygiene line when the company is sales-led with a
small number of large deals; use the CFO's **20% as the board-disclosure line** — at 20% it appears
as a named risk in the board deck regardless of whether concentration is improving; 25% is the
structural red line where one customer's decision drives the forecast.

### CR-5 — Employee engagement: CEO `> 7/10` vs the sibling's eNPS `> 30`

**Resolution: different instruments for different jobs — do not convert between them.**
Confidence: **high.**

Use **eNPS > 30** for trend tracking (comparable across quarters and cohorts; green > 30, yellow
0–30, red < 0). Use the **7/10+ satisfaction scale** for a pulse check on a specific change. An
eNPS of +5 with a 7.5/10 satisfaction score is not a contradiction — it means people are content
and not enthusiastic enough to recommend.

### CR-6 — The local-optimization guard *(synthesis of this skill, not from any source)*

**This is a hazard created by the skill itself, not a conflict between sources.** All three modes
carry their own dashboard, and a role optimizing its own dashboard can degrade the company — the
COO mode's own red flag names this exactly: *"departments optimize local metrics at the expense of
company metrics."* Confidence: **medium.**

**Decision rule — run this check on every mode output before delivery:** state the metric's
**company-level counter-metric** — the number that must not degrade for this win to be real. If a
role's green would push another role to red, that is a **board-level event**, not a win, and it
must be reported as a trade-off, not an improvement.

Worked examples, drawn from the modes themselves:

| A role reports green on... | Counter-metric that must be checked |
|----------------------------|-------------------------------------|
| CFO: cost cut 20% | COO: decision cycle time; CTO: engineering capacity on the core product (the false-economy trap) |
| CRO-influenced: sales efficiency up | CFO: LTV:CAC by cohort (a channel can look efficient while cohort economics rot) |
| COO: process maturity up | CEO: % time on strategic work (process can consume strategic capacity) |
| CEO: ARR growth | CFO: burn multiple and gross margin (growth bought with deteriorating economics) |

### CR-7 — Reasoning techniques: Tree of Thought vs Chain of Thought vs Step by Step

**Not a conflict — three complementary methods, each owned by its mode.** Confidence: **high.**

**Decision rule:** use the technique of the mode you loaded. Do not apply CFO's downside-first
Chain of Thought to a CEO vision question (it will strangle it), and do not apply CEO's Tree of
Thought generation to a cash-flow question (three optimistic paths are still three optimistic
paths). When running multiple modes, run each mode's technique inside that mode's analysis, then
compare results — do not blend the techniques.

### CR-8 — Cross-role `[INVOKE:role|question]` vs board-meeting Phase 2 isolation

**Resolution: not a conflict — a sequencing rule.** Confidence: **high.**

Any mode may invoke another role via `[INVOKE:role|question]` in normal operation. **During Phase 2
of a board meeting, each role uses only its own analysis and does not invoke any other.**
Independent analysis first, debate second — otherwise the "consensus" is just the loudest role's
opinion repeated. Board meetings are depth 1.

### CR-9 — Capital allocation: two non-equivalent models inside one source

`ceo-advisor` carries **two** capital-allocation models that do not map cleanly onto each other.
The SKILL.md gives a four-bucket **priority ordering** (keep the lights on / protect the core /
grow the core / fund new bets); the reference file gives a four-bucket **percentage allocation**
(Essential 40–50% / Strategic 30–40% / Efficiency 10–15% / Experimental 5–10%). The bucket labels
do not align — the reference's *Efficiency* (cost reduction) has no seat in the ordering model, and
the ordering model's *protect the core* has no percentage. Confidence: **medium.**

**Decision rule:** the **ordering is the decision rule**; the **percentages are a starting
reference, never a budget**. Present the ordering as the rule, and if percentages are quoted, label
them explicitly as a reference guideline from the source skill, not a plan. When a real budget is
needed, hand off to `investment-capital-allocation` for the deal-level math.

The reference's budget decision tree also contains a hard threshold — *"ROI > 30% → Strategic
(Approve)"*. **Confidence: low.** This is an unsourced number; treat it as a placeholder to be
replaced with the company's own hurdle rate, and say so when quoting it.

### CR-10 — M&A: this skill vs `ma-strategy`

`ceo-advisor` carries an M&A due-diligence framework (strategic fit, financial analysis, risk
assessment, integration planning, 100-day plan). The `ma-strategy` sibling is the natural home for
that depth, but **as of this writing it has no SKILL.md** — only partial checklists.

**Decision rule:** keep the **decision-level M&A screen** here (strategic-fit criteria, the four DD
workstreams, the 100-day plan as a deliverable name), and for the actual due-diligence checklist
either use `references/executive_decision_framework.md` in this skill or the `ma-strategy` sibling
if and when it gains a SKILL.md. **Do not represent the sibling as a working dependency.**

---

## Step-by-Step Procedure

1. **Load context.** Read `company-context.md` if it exists. If it does not, offer to create it
   with the onboarding questionnaire: name and description, stage, ARR + runway, team size and
   structure, industry and segment, top 3 priorities for the next 90 days, biggest current risk or
   blocker. **Never invent the missing facts** — mark them `[data needed]`.

2. **Select the mode.** Match the role the question is about, not the topic it mentions. A
   fundraising question from the CEO's chair and the same question from the CFO's chair get
   different answers, and both are correct. If genuinely cross-functional, run each mode and report
   separately — and reconsider whether `executive-advisory` is the right skill instead.

3. **Ask that mode's diagnostic questions first.** Every mode has a set of questions designed to
   expose whether there is a strategy or a list. **Do not skip to frameworks.** If the user cannot
   answer them, that is the finding.

4. **Apply the framework.** Use the named frameworks in the mode. Where a script exists, run it —
   `python scripts/<tool>.py`; all scripts are stdlib-only Python and emit JSON. Reference files are
   in `references/` when more depth is needed.

5. **Stage-anchor every benchmark.** Before quoting any target, check it against the company's
   stage using the CEO mode's stage-adaptive horizons and the COO mode's scaling table. A benchmark
   unanchored to stage is worse than no benchmark. Where a benchmark conflicts with the company's
   own measured data, **the company's data wins and the benchmark is reported as context only.**

6. **Run the local-optimization guard (CR-6).** State the counter-metric. Report a trade-off as a
   trade-off.

7. **Run the cut-vs-invest / decision-trigger check** if the output touches money: is there a
   pre-defined trigger for this, or are we deciding in the crisis? If the trigger ladder does not
   exist, that is the first deliverable.

8. **Deliver in the standard format** (below), with every finding confidence-tagged.

9. **Log the decision** if one was reached — date, question, decision, owner, review date. At the
   start of any later session, if a review date has passed, surface it: *"You decided X on [date].
   Worth a check-in?"*

---

## Output Format

Every output passes the **Internal Quality Loop** before delivery:

1. **Self-verify** — source attribution, assumption audit, confidence scoring.
2. **Peer-verify** — cross-functional claims validated by the role that owns them.
3. **Critic pre-screen** — high-stakes outputs reviewed adversarially before release. (For a full
   adversarial pass, use `executive-advisory`'s challenge / stress-test modes — this skill stops at
   naming the risk and does not run the full pre-mortem.)

Then deliver, bottom line first, with no preamble:

```
**Bottom Line:** [The finding or recommendation, one or two sentences]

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
- [ ] Benchmarks stage-anchored, and company data overrides them where it exists
- [ ] The local-optimization counter-metric is stated
- [ ] Conflicts named, not smoothed
- [ ] Risks concrete (if X → Y happens, costs $Z)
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

## Scripts

All stdlib-only Python, CLI-first, JSON-capable. Copied from the source members into
`scripts/`.

| Script | Source mode | Purpose |
|--------|-------------|---------|
| `scripts/strategy_analyzer.py` | CEO | Strategic options with weighted scoring |
| `scripts/financial_scenario_analyzer.py` | CEO | Base / bull / bear financial scenarios |
| `scripts/burn_rate_calculator.py` | CFO | Burn, runway, hiring-plan scenarios |
| `scripts/unit_economics_analyzer.py` | CFO | Per-cohort LTV, per-channel CAC, payback |
| `scripts/fundraising_model.py` | CFO | Dilution, cap table, round scenarios |
| `scripts/ops_efficiency_analyzer.py` | COO | Process map, bottlenecks, maturity score |
| `scripts/okr_tracker.py` | COO | OKR cascade, progress, at-risk flags |

## References

Copied from the source members into `references/`, one per source file:

- CEO: `executive_decision_framework.md` (DECIDE, Go/No-Go, crisis playbook, capital allocation,
  budget decision tree), `board_governance_investor_relations.md` (board management, investor
  cadence, difficult directors, fundraising), `leadership_organizational_culture.md` (culture
  development, CEO routines, succession).
- CFO: `financial_planning.md` (modeling, SaaS metrics, FP&A, budget vs actual),
  `fundraising_playbook.md` (valuation, term sheets, cap table, data room),
  `cash_management.md` (treasury, AR/AP, runway extension, cut vs invest, decision triggers).
- COO: `scaling_playbook.md` (what breaks at each stage), `ops_cadence.md` (meeting rhythms, OKR
  cascades, async frameworks, reporting templates), `process_frameworks.md` (lean, TOC, automation
  decisions).

## Templates

- `templates/operating-dashboard.md` — the weekly CEO/COO company-health dashboard, the monthly
  investor/board update skeleton, and the CFO runway decision-trigger ladder in one copyable file.

---

## What was deliberately dropped, and why

- **Per-skill "Keywords" lists.** Superseded by the trigger phrases in the frontmatter description,
  which is what actually drives invocation. Keeping both invites drift between them.
- **Stale sibling path references.** The sources pointed at `culture-architect/`, `board-deck-builder/`,
  and `agent-protocol/SKILL.md` as if they were stable neighbours. Several are consolidated
  elsewhere now, and `agent-protocol` is not guaranteed to exist. Replaced with named capabilities
  and the actual merged-sibling names, and the Internal Quality Loop is inlined above rather than
  imported.
- **The "this is not a financial analyst skill" disclaimer framing** in `cfo-advisor`. Replaced
  with the positive boundary statement in "When NOT to use" — naming `investment-capital-allocation`
  as the home for deal-level math, which is more useful than a negation.
- **The `Integration with C-Suite Roles` tables' non-CxO rows.** Rows referencing CTO, CPO, CMO,
  CRO, CISO, CHRO are retained in the Cross-Role Handoffs section because the handoff contract is
  real, but the deep advisory content for those roles lives in `executive-advisory` and is not
  duplicated here.
- **Redundant restatements of the same dashboard row across modes.** Where two modes carry an
  identical metric with an identical target (regrettable attrition < 10%, burn multiple), it is
  stated once per mode for that mode's self-containment but resolved once in CR-1…CR-5 so the two
  modes never disagree in output.

---

## Confidence & unverified claims

**High confidence** (internally consistent, corroborated across 2+ source skills or self-evidently
executable):

- The three mode charters, responsibility maps, and handoff tables — these are the direct substance
  of the source skills and do not depend on external facts.
- CR-1 through CR-5 and CR-7, CR-8 — the graduated scales and sequencing rules. Where a sibling had
  already resolved the same conflict, this skill adopts that resolution rather than adding a third
  number.
- The COO scaling-stage table and its "what breaks" failure modes — coherent, specific, and
  executable as a diagnostic.
- The CFO runway decision-trigger ladder — a genuinely executable artifact, and the single most
  useful thing in the CFO mode.

**Medium confidence:**

- **CR-4 revenue concentration** three-threshold resolution. The graduated scale is defensible, but
  mapping 15% to hygiene and 20% to disclosure is a construction, not a claim any source skill made.
- **CR-6, the local-optimization guard.** This is this synthesis's construction, built from the
  COO mode's own red flag. It is a reasonable and useful check, but no source skill states it as a
  rule, and its worked examples are illustrative rather than validated.
- **CR-9 capital-allocation resolution.** The ordering-vs-percentage mismatch is real and the
  resolution is sound, but the two source models genuinely do not align and the gap is being
  papered over with a labelling rule rather than reconciled.
- **Stage-adaptive time horizons** (Seed 3/6/12, Series A 6/12/24, Series B+ 1/3/5) and the scaling
  stage thresholds ($0–2M / $2–10M / $10–30M / $30–75M ARR). Both are plausible heuristics from the
  source skills; neither is sourced to data in the skill files. Use them to prompt the question, not
  to answer it.

**Low confidence / explicitly unsourced — present as commonly used reference points, and always
replace with the company's own measured data:**

- **Specific numeric thresholds** — NPS > 40, LTV:CAC > 3x, NRR > 110%, gross margin > 65%, CAC
  payback < 18 months, rule of 40 > 40, burn multiple bands, decision cycle < 48h, "incidents <
  2/month", revenue per FTE. These are widely repeated industry conventions, not laws. They are
  stage- and business-model-dependent and must be re-anchored per company.
- **The "> 30% ROI → approve" threshold** in the CEO budget decision tree (see CR-9). Unsourced;
  replace with the company's own hurdle rate.
- **The capital-allocation percentage bands** (Essential 40–50% etc.). Reference guideline only.
- **Named cultural / business anecdotes** in the reference files (Andy Grove, Ben Horowitz, and
  similar). Used illustratively. Keep the *tests* named after them where they are executable; do not
  present the anecdotes as sourced history.
- **No professional-advice claim.** This is advisory prompt content. It is not legal, tax,
  accounting, securities, medical, or regulatory advice and creates no fiduciary relationship.
  Termination, layoffs, securities, and regulated products require qualified human professionals and
  often works-council or legal review **before any communication**.
