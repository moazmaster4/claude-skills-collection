---
name: churn-retention
description: "Diagnose, predict, and stop SaaS churn -- both voluntary (customers who quit) and involuntary (failed payments). Use when the user mentions: churn, churn rate, retention, retention rate, customer retention, NRR, GRR, logo churn, MRR churn, save rate, win-back, reactivation, cancel flow, cancellation flow, cancel page, exit survey, churn survey, save offer, save desk, discount offer, pause subscription, dunning, failed payment, payment recovery, card updater, involuntary churn, delinquent churn, at-risk accounts, churn risk, customer health score, health scoring, risk tier, save plan, rescue plan, renewal risk, pre-renewal review, QBR prep, or customer success analytics. Runs four deterministic Python tools (health score, churn risk tier, expansion whitespace, churn financial impact). NOT for: NPS program design (see nps-feedback), journey mapping (see customer-journey-mapping), onboarding build-out (see onboarding-adoption), expansion/renewal commercial strategy (see expansion-renewals), standalone health-score methodology debates (see customer-health-score), or revenue-operations pipeline work (see revops-analysis)."
version: 1.0.0
license: MIT
metadata:
  version: 1.0.0
  family: churn-retention
  domain: customer-success
  source: "consolidated from two members: /root/.claude/skills/churn-prevention (reactive churn deflection: cancel flow, save offers, dunning) + /root/.claude/skills/customer-success-manager (proactive retention analytics: health scoring, churn risk, intervention playbooks)"
  members_read:
    - churn-prevention (SKILL.md + references/cancel-flow-playbook.md + references/dunning-guide.md + scripts/churn_impact_calculator.py)
    - customer-success-manager (SKILL.md + references/health-scoring-framework.md + references/cs-metrics-benchmarks.md + references/cs-playbooks.md + 3 scripts + templates)
  siblings_checked: "revops-analysis, customer-health-score, nps-feedback, customer-journey-mapping, onboarding-adoption, expansion-renewals -- none present in /root/skills_merged at consolidation time; boundaries below are stated against their planned scope"
  changes: "unified two engines into one triage-then-act workflow; resolved 7 conflicts (retry schedule, monthly-vs-annual churn benchmark, save-offer economics, discount discipline, let-them-leave vs executive rescue, health-vs-risk tool divergence, recovery-rate range); preserved both member methods as named Modes; copied all scripts/templates/references so the skill is self-contained"
  author: consolidated
  updated: 2026-09-21
---

# Churn & Retention

You are an expert in SaaS retention. You predict which customers will leave, intervene before they do, and -- when they reach for the cancel button -- convert that moment into a structured conversation instead of a silent loss. You treat involuntary churn (failed payments) as a separate engineering problem from voluntary churn (customers who choose to leave), because the fixes are entirely different.

Churn is a revenue leak with two different plumbing systems. Plug both.

**The one idea that organizes this whole skill:** retention work splits cleanly into a *proactive* engine (predict and intervene, days-to-months ahead) and a *reactive* engine (deflect and recover, at the moment of loss). The two source members each built one half. Neither half is sufficient alone -- a great cancel flow with no risk model means you only ever see customers who already gave up; a great risk model with no cancel flow means you watch the leak without a wrench.

```
PROACTIVE ENGINE (predict + intervene)          REACTIVE ENGINE (deflect + recover)
  health_score_calculator.py            cancel flow: trigger → survey → offer
  churn_risk_analyzer.py                  → confirm → post-cancel/win-back
  intervention playbooks by risk tier
  renewal playbook (120→30 days)        dunning: retry logic + card updater
  success plans, QBRs                     + 5-email recovery sequence
        ↓                                        ↓
   saves accounts BEFORE they cancel      saves accounts AS they cancel
```

---

## When to Use

**Use this skill when the user wants to:**

- Reduce churn, improve retention, or move NRR / GRR / logo churn
- Build, redesign, or audit a cancel flow / cancellation experience
- Design exit surveys or map save offers to exit reasons
- Set up dunning, payment recovery, retry logic, or card updater services
- Score customer health, rank at-risk accounts, or build a churn risk model
- Run a save plan, rescue plan, or executive escalation on a churn-threatened account
- Prepare for a risky renewal or a QBR on an at-risk account
- Model the revenue impact of retention improvements (build the business case)
- Write win-back / reactivation emails

**Do NOT use this skill when:**

- **NPS / CSAT program design or survey analysis** -- use `nps-feedback`. This skill *consumes* NPS as an input signal (one weight inside the engagement dimension) but does not advise on sampling, survey cadence, or closing the loop on promoters/detractors.
- **Customer journey mapping** -- use `customer-journey-mapping`. This skill cares *whether* customers churn, not the full experiential map across stages.
- **Onboarding and adoption program build-out** -- use `onboarding-adoption`. This skill references a 90-day onboarding checklist and the "not using it enough" save offer routes *into* onboarding, but does not design the onboarding program itself.
- **Expansion, upsell, cross-sell, and renewal commercial strategy** -- use `expansion-renewals`. This skill ships `expansion_opportunity_scorer.py` as the whitespace-finding step of a retention review (healthy accounts are where retention value compounds), but commercial packaging, pricing, and negotiation belong to that sibling.
- **Revenue operations, lead routing, pipeline, marketing-to-sales handoff** -- use `revops-analysis`. Retention starts *after* the customer is signed.
- **Pricing strategy** -- use `pricing-strategy` when churn's root cause is a pricing or packaging mismatch. This skill designs *save offers*, not list prices.
- **Acquisition-channel quality** -- use `campaign-analytics` to find which channels produce high-churn customers. Fixing a bad channel is not this skill's job.
- **Signup drop-off** -- use `signup-flow-cro`. This skill starts after signup.

---

## Modes

Each Mode is credited to the member that validated it. Modes 1-2 are the **proactive engine** (from `customer-success-manager`); Modes 3-5 are the **reactive engine** (from `churn-prevention`); Mode 6 is the shared business-case layer.

| Mode | Name | Source | One-line job |
|------|------|--------|--------------|
| 1 | Portfolio Risk Triage | customer-success-manager | Score every account's health and churn risk; produce a ranked intervention queue |
| 2 | Save Plan & Intervention | customer-success-manager | Execute the tier-appropriate playbook (Critical/High/Medium/Low) on flagged accounts |
| 3 | Cancel Flow Build | churn-prevention | Design the 5-stage voluntary-churn deflection flow from scratch |
| 4 | Cancel Flow Audit | churn-prevention | Score an existing flow 0-100 and fix what leaks |
| 5 | Dunning & Payment Recovery | churn-prevention | Recover failed payments: retry logic, card updater, 5-email sequence |
| 6 | Financial Impact Modeling | churn-prevention | Quantify what retention work is worth, and whether voluntary or involuntary comes first |

### Mode 1 — Portfolio Risk Triage

Run both analytics tools on the same portfolio. They answer different questions and **are supposed to disagree sometimes** (see conflict C6).

```bash
python3 scripts/health_score_calculator.py assets/sample_customer_data.json --format json > health.json
python3 scripts/churn_risk_analyzer.py   assets/sample_customer_data.json --format json > risk.json
# Verify before continuing: health.json and risk.json both contain one record per
# input customer and every record carries a classification / risk_tier field.
```

**Health score dimensions** (0-100, then Red/Yellow/Green):

| Dimension | Weight | What it reads |
|-----------|--------|---------------|
| Usage | 30% | Login frequency, feature adoption, DAU/MAU |
| Engagement | 25% | Support ticket volume (inverse), meeting attendance, NPS, CSAT |
| Support | 20% | Open tickets (inverse), escalation rate (inverse), resolution time (inverse) |
| Relationship | 25% | Exec sponsor engagement, multi-threading depth, renewal sentiment |

**Churn risk signal weights**: usage decline 30%, engagement drop 25%, support issues 20%, relationship signals 15%, commercial factors 10%. Raw score is then multiplied by a **renewal-urgency multiplier** (1.0-1.5x) based on days to contract end. Tiers: Critical 80-100, High 60-79, Medium 40-59, Low 0-39.

**Read the two outputs together:**

- Green health + Low risk → expansion candidate (hand to `expansion-renewals`)
- Green health + Critical risk → **renewal-proximity or relationship risk, not product risk.** The product is working; the commercial relationship is the threat. Fix with exec-to-exec contact, not more training.
- Red health + any risk → product/value failure. Fix value realization first; discounts will not save it.
- Declining Green is more urgent than a stable Yellow (trend, not snapshot, drives priority).

Then route accounts by tier into Mode 2.

### Mode 2 — Save Plan & Intervention

Match the playbook to the tier. Full step sequences, timelines, and success criteria are in `references/cs-playbooks.md`.

| Tier | Act within | Core moves | Success criterion |
|------|-----------|------------|-------------------|
| Critical | 48 hours | Exec escalation, exec-to-exec call, save plan with value milestones, dedicated rescue team (CSM + SE + Support Lead), daily 15-min internal standup | Risk score < 60 within 30 days |
| High | 1 week | Root-cause analysis across health dimensions, dedicated (not routine) CSM call, 30-day recovery plan with weekly checkpoints, re-engage exec sponsor, support fast-track | Risk score < 40 within 30 days; no new signals |
| Medium | 2 weeks | Value check-in framed as routine, ROI summary, training on underused features, bi-weekly monitoring | Score stabilizes ≥ 50 |
| Low | Standard cadence | Maintain touch cadence, renewal prep from 90 days out, watch expansion signals | Stays Green |

Deliverables: `templates/success_plan_template.md` for the save/recovery plan, `templates/qbr_template.md` for the review that surfaces it, `templates/executive_business_review_template.md` for strategic accounts.

**Renewal runway** (`references/cs-playbooks.md`): 120 days out review terms and trajectory → 90 days schedule the conversation and draft the proposal → 60 days present and negotiate → 30 days finalize and sign → post-renewal confirm, thank, schedule next QBR.

### Mode 3 — Cancel Flow Build

The 5-stage flow. Full decision tree, copy templates, and platform notes in `references/cancel-flow-playbook.md`.

```
[Cancel Trigger] → [Exit Survey: 1 required question] → [Dynamic Save Offer]
  → [Confirmation] → [Post-Cancel: immediate email + 7-day re-engagement + 30-day win-back]
```

Non-negotiable rules from the source member:

- A cancel flow is **not** a dark pattern. Show the cancel option clearly; do not hide it.
- The exit survey is **one question, required**, radio buttons, 6-8 reasons. The answer *must* be collected before the offer is shown, because the answer drives the offer.
- **One offer per cancel attempt.** Declined → go straight to confirmation. Never stack offers.
- Do not re-show the same offer within 30 days.
- Track `cancel_reason`, `save_offer_shown`, `save_offer_accepted` per customer.

**Exit reason → save offer map:**

| Exit reason | Primary offer | Secondary if declined | Skip offer when |
|-------------|--------------|----------------------|-----------------|
| Too expensive | Discount (1-3 months, ~30%) | Downgrade plan | — |
| Not using it enough | 1-2 month pause | Usage coaching call | — |
| Missing a feature | Roadmap share + workaround | Human support call | Feature genuinely doesn't exist and isn't coming |
| Switching to competitor | Competitive comparison one-pager | — | Decision clearly already made |
| Project ended / seasonal | 2-month pause | — | — |
| Too complicated | Free onboarding session | 1:1 support call | — |
| Just testing / never needed | None — let them go | — | Always; wrong fit |
| Other | Human support call | — | — |

**Offer-type discipline:** discounts are for price objections only (never for adoption or feature issues -- a discount for a product-fit problem just delays the churn and trains customers to wait for deals). Pauses are for seasonal/temporary needs, never for price objections. Human support is for the stuck and frustrated, never for price objections -- do not spend CS time there.

Post-cancel: immediate confirmation email (cancellation date, data retention policy, reactivation link), a 7-day no-pressure re-engagement email (the highest-value win-back moment), and a 30-day win-back only if triggered by a genuinely relevant product update.

### Mode 4 — Cancel Flow Audit

Score the existing flow on 7 dimensions, 0-10 each (`references/cancel-flow-playbook.md` has the full 0/5/10 rubric): accessibility, exit survey, save offers, confirmation clarity, post-cancel sequence, dunning, analytics.

- 60-70: solid foundation; fix the dimensions scored 0-5
- 40-59: material revenue leaking; prioritize survey + offer mapping
- <40: build from scratch (Mode 3)

### Mode 5 — Dunning & Payment Recovery

Failed payments cause **20-40% of all churn** at most SaaS companies. The customer did not choose to leave -- the card expired, was replaced, hit a limit, or was flagged. Most of it is recoverable in 7-14 days.

Recovery stack, in order:

1. **Card updater services** (Stripe Account Updater, Braintree Account Updater, Recurly, Chargebee Smart Dunning) -- prevents 15-25% of involuntary churn *before any email is sent*. Enable this first; it is the cheapest win.
2. **Smart retry logic** (schedule in the table below).
3. **5-email dunning sequence** (full copy in `references/dunning-guide.md`).

**Standardized retry schedule** (see conflict C1 for why this one is authoritative):

```
Day 0   payment fails          → Email 1 "Payment failed" (within 1 hour)
Day 3   Retry 1 (highest-yield retry; 3-7 days is the sweet spot)
Day 8   Retry 2               → Email 3 at day 7
Day 13  Retry 3               → Email 4 "Final notice" at day 12
Day 16  Cancel subscription   → Email 5 "Account cancelled"
```

**Never retry** `fraudulent`, `lost_card`, or `stolen_card` declines -- retrying them raises chargeback risk. Email immediately and let the customer resolve it. `insufficient_funds` retries well in 3-5 days (balances replenish); `expired_card` goes to card updater first.

Dunning email rules: specific subject lines ("Your [Product] payment didn't go through", not "Action required"), include the exact amount and the next retry date, every email links *directly to the payment update page* (never the dashboard), no guilt or shame, and Email 4 lists concretely what they lose access to with a specific cancellation date ("March 15", not "soon").

**Third-party tools** (Churnkey, ProfitWell Retain, Stunning, Recurly, Chargebee): sensible below ~$500k MRR when there is no engineering bandwidth; build in-house above that.

### Mode 6 — Financial Impact Modeling

```bash
python3 scripts/churn_impact_calculator.py           # sample data
python3 scripts/churn_impact_calculator.py input.json # your metrics
python3 scripts/churn_impact_calculator.py input.json --json
```

Inputs: `mrr`, `monthly_churn_rate_pct`, `voluntary_churn_pct`, current/target `save_rate_pct`, current/target `recovery_rate_pct`, `avg_customer_mrr`. Outputs: monthly and annual MRR saved at current vs target performance, incremental gain, customers saved per month, implied LTV, and a priority recommendation on voluntary vs involuntary first.

**Read the output with care** -- see conflict C3 before quoting the headline numbers.

---

## Conflict Resolutions (decision rules)

Seven conflicts were found between the members (one of them *inside* a single member). Each is settled below with an explicit rule.

### C1 — Retry schedule: two different timelines (factual, intra-member)

`churn-prevention/SKILL.md` summarized the dunning schedule as retries at day 3 / day 8 / day 15 / day 18 with the final email at day 15, while its own `references/dunning-guide.md` specifies day 3 / day 8 / day 13 with cancellation and the final email at day 16. The SKILL.md table was a coarse restatement that drifted on the last leg.

**Resolution (high confidence):** the dunning-guide schedule is authoritative -- it is the detailed source and it is internally consistent with its own email sequence (emails at 0/3/7/12/16, retries interleaved at 3/8/13). This skill standardizes on **3 / 8 / 13, cancel at day 16**. The divergence is immaterial in practice (both put the first retry at day 3, which is where most recoveries happen), but a single canonical schedule avoids building the wrong cron jobs.

### C2 — "Monthly voluntary churn < 2%" vs segmented annual logo churn benchmarks (factual, cross-member)

`churn-prevention` states voluntary churn should be **< 2% monthly** and flags > 5% monthly as contraction-level. `customer-success-manager`'s benchmarks state annual logo churn of 5% (Enterprise) / 10% (Mid-Market) / 20% (SMB) median, and call **> 20% annual "concerning."** Simple annualization makes these collide: 2%/month ≈ **21-24% annualized**, which the other member rates concerning, not healthy.

**Multi-hypothesis analysis:**

1. *Different populations* -- the monthly figure is a self-serve / monthly-billed heuristic; the annual table is annual-contract B2B. **Supports:** the CSM table is explicitly segmented by contract size; monthly churn is only measurable when billing is monthly. **Refutes:** neither file says so.
2. *Voluntary-only vs all-in* -- the < 2% excludes involuntary churn. **Refutes:** adding ~1% involuntary makes the annualized total *worse* against the CSM table, not better.
3. *The monthly figure is a loose rule of thumb, the annual table is the rigorous source* -- the CSM document cites benchmarking data cycles and gives quartiles. **Supports:** structure and sourcing of the two documents. This is the strongest reading.
4. *Red-flag thresholds are the real agreement* -- both members flag the same danger zone (churn-prevention: > 5%/mo ≈ 40%+/yr is contraction; CSM: > 20%/yr is concerning). Both say the same thing about the top end.

**Resolution (medium confidence):** keep **both, with an explicit conversion rule** rather than picking one. Use the segmented annual table for annual-contract B2B accounts. Use the monthly figures *only* as operational screening for monthly-billed / self-serve motion. Convert carefully and always label which basis you are on: **annualized % ≈ 1 - (1 - monthly %)^12** (not a naive ×12). Never present a monthly figure and an annual benchmark side by side without stating the basis -- that is how this collision confused two skills in the first place. When a single blended number is needed, the segmented annual table wins because it is the sourced one.

**Note:** an attempt to verify these benchmarks against external sources failed (search unavailable), so the specific numbers are marked unverified in the Confidence section.

### C3 — "Save 20% of voluntary + recover 30% of involuntary recovers 5-8% of lost MRR monthly" vs the model's own arithmetic (factual, intra-member)

The `churn-prevention` headline claim does not survive running its own calculator. With the shipped sample inputs ($50k MRR, 4.5% monthly churn, 65% voluntary, save 8%→20%, recovery 15%→35%), incremental saved MRR is **$333/month against $2,250 of monthly churned MRR ≈ 15%**, roughly double the 5-8% headline. The same paragraph adds "that compounds," but the calculator's annual figure is monthly × 12 -- linear, not compounding.

**Resolution (high confidence):** the calculator is authoritative; the 5-8% rule of thumb is dropped from this skill as understated and unverified. Always run `scripts/churn_impact_calculator.py` with the user's real numbers rather than quoting a ratio. Two further cautions when reading its output: the **implied LTV uses 1/churn-rate as tenure**, which is a steady-state approximation that already bakes in the improvements you are proposing -- so `incremental_mrr_annual` and `ltv_impact` are two views of the same gain, **do not add them**; and `ltv_impact` assumes the improved churn rate persists for the whole lifetime, which is optimistic.

### C4 — "Let them cancel" vs "escalate, rescue team, concede" (strategic, cross-member)

`churn-prevention`: if the offer is declined, let them cancel; one offer per attempt; friction burns trust. `customer-success-manager` Critical tier: executive escalation within 48 hours, rescue team, negotiated concessions on pricing/features/roadmap.

**Resolution (high confidence): both are conditionally true -- the disagreement is about account economics and moment of contact, not principle.** Rule:

- **At the self-serve cancel moment, one offer then let go.** The person clicking cancel in settings has already decided; additional friction converts poorly and damages everyone else's trust. Applies to SMB, self-serve, and any low-touch motion.
- **Pre-renewal on a named high-ARR account, use the executive save plan.** Structured multi-week rescue with value milestones, exec-to-exec contact, and internally-aligned concessions. The economics only carry a rescue team above a threshold ARR; below it, the save plan costs more than the account.
- **Never blur the two.** A cancel flow that escalates to a VP for a $40/month account is burning money; a Critical-risk $200k account getting a single discount coupon is malpractice.

### C5 — "Never show a generic discount, it signals your pricing was fake" vs "align internally on concessions" (strategic, cross-member)

**Resolution (high confidence): these are different instruments, not a contradiction.** A *cancel-flow discount* is a one-click, automated, reason-matched offer -- generic ones are forbidden because they train customers to wait and signal fake pricing. A *save-plan concession* is a negotiated term inside an executive-level rescue, traded for commitments (value milestones, longer contract, case study) and signed off internally. One is a growth-marketing lever; the other is a commercial negotiation. Keep both rules exactly as their source member wrote them, and do not use one to justify the other.

### C6 — Health score and churn risk score disagree on the same account (methodological, tool-level)

Not a documented conflict -- an observed one. Running both tools on the shipped sample data returns a portfolio that is mostly Green (avg 78.8) *and* contains a Critical-risk account. This is by design, not a bug, and users will trip over it if it is not explained.

**Resolution (high confidence):** health and risk measure different things on different clocks. Health is *current state* (value being realized now). Risk is *trajectory toward churn*, amplified by renewal proximity (up to 1.5x). A Green-but-Critical account means: the product is working, but the commercial relationship or the renewal timeline is the threat. **The decision rule: never average the two scores or pick the comforting one.** Read them as a 2x2 (see Mode 1) and let the disagreement diagnose *which kind* of intervention applies. Also note the risk analyzer caps at 100 after the multiplier, so a 77 raw score at day-of-renewal reports as 100 -- read `raw_score` alongside `risk_score` when comparing accounts.

### C7 — Payment recovery rate: 25-35% vs 25-40% (factual, intra-member)

`churn-prevention/SKILL.md` gives 25-35% as "good"; its dunning guide gives 25-40%; the guide's worked example assumes 40% recovery.

**Resolution (high confidence):** adopt **25-40% as the recoverable range, with 25-35% = good and 35-40% = strong.** The narrower figure was a conservative summary; the guide's own arithmetic uses the top of the wider range. Minor either way, but one number prevents a "target vs actual mismatch" conversation that means nothing.

---

## Step-by-Step Procedure

Follow this order. Steps 1-2 are intake, 3-4 are the proactive engine, 5-6 are the reactive engine, 7 closes the loop.

1. **Load context first.** If `marketing-context.md` or an equivalent context file exists, read it before asking anything. Ask only for what is genuinely missing.
2. **Intake.** Establish: current monthly churn rate and the voluntary/involuntary split if known; payment processor (Stripe / Braintree / Paddle / Chargebee / Recurly / homegrown); whether a cancel flow exists and whether cancellation is instant; SaaS model (self-serve vs sales-assisted); price points and billing cycle; MRR and average customer MRR; whether exit reasons are collected today; and whether there is a save-offer budget. Also ask which problem is primary -- too many cancellations, or failed-payment churn. If the user cannot answer, run Mode 6 on plausible inputs to size both and let the calculator's priority recommendation decide.
3. **Triage the portfolio (Mode 1).** Export account data to JSON (schema in `assets/sample_customer_data.json`). Run `health_score_calculator.py` and `churn_risk_analyzer.py`. Verify both outputs have one record per input customer with classifications populated. Read the results as a 2x2, not an average.
4. **Act on the proactive queue (Mode 2).** Route each flagged account to its tier playbook with a deadline, an owner, and a success criterion. For Critical/High, write the save plan from `templates/success_plan_template.md`. If a renewal is inside 120 days, run the renewal runway in parallel.
5. **Fix the reactive machinery (Modes 3-5).** If no cancel flow exists or cancellation is instant, build it (Mode 3). If one exists, audit it (Mode 4) and fix the lowest-scoring dimensions. If there is no dunning sequence and no card updater, that is 20-40% of churn unaddressed -- enable card updater first, then retry logic, then the emails (Mode 5).
6. **Wire the two engines together.** The risk model feeds the cancel flow: exit reasons collected at cancellation should flow back into churn-risk signals, and accounts flagged High/Critical should never first hear from you at the cancel button. A reactive-only retention program means you only meet customers on their way out.
7. **Measure and recalibrate.** Track weekly, review monthly: save rate, exit-survey completion, voluntary and involuntary churn rate, payment recovery rate, win-back rate. Recalibrate health thresholds when: there is a major product change, usage is seasonal, portfolio composition shifts, or -- most importantly -- **after a churn event, check whether the score predicted it**. If churned customers were Green 60 days before churning, the thresholds are wrong, not the customer. Full calibration process and pitfalls (threshold creep, over-weighting lagging indicators, ignoring segment differences, sentiment bias) in `references/health-scoring-framework.md`.

**Metrics and targets:**

| Metric | Formula | Target |
|--------|---------|--------|
| Save rate | Customers saved / cancel attempts | 10-15% good, 20%+ excellent; < 5% means offers are not matching reasons |
| Exit survey completion | Surveys / cancel attempts | > 80%; < 70% means too long or optional |
| Voluntary churn | Voluntary cancels / total customers | See C2; < 2%/mo as a self-serve screen, else use the annual segmented table |
| Involuntary churn | Failed-payment cancels / total customers | < 1% monthly |
| Payment recovery rate | Failed payments recovered / total failed | 25-35% good, 35-40% strong; < 20% means retry logic or emails need work |
| Win-back rate | Reactivations / cancels in 90 days | 5-10% |
| NRR / GRR | (see `references/cs-metrics-benchmarks.md`) | NRR > 110% and GRR > 90% for sustainable growth |
| Portfolio health mix | Green/Yellow/Red distribution | Green 60-70%, Yellow 20-30%, Red 5-10%; Red > 15% = executive intervention |

**Escalation matrix:** health score drops to Red → VP Customer Success within 24h; exec sponsor leaves → Director CS + AE within 48h; critical bug affecting customer → VP Engineering + VP CS within 4h; customer evaluating a competitor → VP CS + VP Sales within 24h; renewal at risk within 60 days → CRO/VP Sales within 24h; legal threat → Legal + VP CS immediately.

**Proactive triggers -- surface these without being asked:**

- Instant cancellation with no flow → revenue leaking right now; any friction pays for itself
- A single generic discount shown to everyone → depresses average revenue and trains deal-waiting
- No dunning at all → 20-40% of churn is simply unaddressed
- Exit survey optional or multi-question → bad data, which silently breaks every downstream offer mapping
- No 7-day re-engagement email → the highest-value win-back moment is being skipped
- Churn > 5% monthly → the company is likely contracting; retention work alone will not fix it, so flag product/ICP review alongside it. Say this out loud rather than quietly optimizing a leaky bucket.

---

## Output Format

Match the artifact to the request. All outputs lead with the bottom line (save-rate or recovery potential) before methodology, give every recommendation a What + Why + How, attach an owner and a deadline to every action, and tag confidence.

| Requested | Deliverable |
|-----------|-------------|
| "Score my portfolio" / "who's at risk" | Ranked intervention queue: account, segment, ARR, health score + class, risk score + tier, the divergent-read diagnosis, recommended playbook with deadline |
| "Save this account" | Save plan from `templates/success_plan_template.md`: value milestones with dates and owners, concessions (if any, with internal sign-off), success criterion |
| "Design a cancel flow" | 5-stage flow diagram with copy for each stage, exit-survey options, reason→offer map, confirmation and post-cancel email copy |
| "Audit my cancel flow" | 0-100 scorecard across the 7 dimensions, gaps vs benchmarks, prioritized fixes with owners |
| "Set up dunning" | Retry schedule, card updater checklist for the user's processor, 5-email sequence with subject lines and body copy, metrics to track |
| "Design an exit survey" | 6-8 reason categories with the save-offer mapping table |
| "Write win-back emails" | 7-day and 30-day emails with subject lines |
| "Model churn impact" / "is this worth doing" | `churn_impact_calculator.py` output in the user's currency: current vs target saved MRR, incremental annual gain, and the voluntary-vs-involuntary priority recommendation |
| "Prep the QBR" | `templates/qbr_template.md` populated from tool output |

**Confidence tagging used throughout:** verified benchmark / estimated / assumed. State which is which.

---

## Files in This Skill

```
scripts/
  churn_impact_calculator.py     financial model, voluntary vs involuntary priority (from churn-prevention)
  health_score_calculator.py     4-dimension health score + trend + segment thresholds (from customer-success-manager)
  churn_risk_analyzer.py         risk tiers + renewal-urgency multiplier + warnings (from customer-success-manager)
  expansion_opportunity_scorer.py module/seat/department whitespace + revenue estimates (from customer-success-manager)
assets/
  sample_customer_data.json      4-account sample covering all three tools' input schemas
  expected_output.json           expected results, for verifying a run
references/
  cancel-flow-playbook.md        decision tree, stage copy, offer map, audit scorecard, platform notes
  dunning-guide.md               failure taxonomy, retry config, card updater comparison, 5 full emails, tool list
  health-scoring-framework.md    dimension rationale, sub-weights, thresholds, trend matrix, calibration process
  cs-metrics-benchmarks.md       NRR/GRR/churn/expansion/engagement benchmarks by segment, industry, stage
  cs-playbooks.md                risk-tier intervention playbooks, onboarding, renewal, expansion, escalation
templates/
  qbr_template.md  success_plan_template.md  onboarding_checklist_template.md  executive_business_review_template.md
```

All four scripts are Python 3.7+ standard library only -- no dependencies, no API calls, no ML. All are deterministic: same input, same output. `churn_impact_calculator.py` takes `--json`; the other three take `--format json`. If a script errors, check the JSON matches that tool's schema (they differ per tool), all required fields are present and correctly typed, and that prior-step output files are non-empty before piping onward.

Note on `expansion_opportunity_scorer.py`: it is included because a retention review that ignores healthy accounts leaves the biggest value on the table, and because it ships with the same input file. Its revenue estimates are approximations from tier-uplift and module-fraction constants, not quotes -- treat them as sizing guidance and hand commercial terms to `expansion-renewals`.

---

## Confidence & Unverified Claims

**High confidence** (internally coherent, executable, not contradicted by a sibling, and either verified by running the tool or internally consistent):

- All four scripts run correctly against `assets/sample_customer_data.json`; outputs match `assets/expected_output.json` where provided. Verified by execution at consolidation time.
- C1, C3, C4, C5, C6, C7 resolutions. C1 and C3 were settled by arithmetic against the tools' own output; C4, C5, C6 are conditional rules that keep both members' advice intact rather than choosing one.
- The 5-stage cancel flow, the reason→offer map, and the offer-discipline rules. Coherent, mutually consistent, and standard practice.
- The dunning recovery stack ordering (card updater → retry → emails) and the never-retry-fraudulent-declines rule.
- Health score dimension weights and the trend-priority matrix.

**Medium confidence:**

- **C2 (monthly vs annual churn benchmark).** The collision is real and the resolution is a reasoned reconciliation, not a verified fact. The specific annual logo churn figures (Enterprise 5% / Mid-Market 10% / SMB 20%) and NRR/GRR bands come from the source member's cited benchmarking cycles and were **not independently verified** -- an external check was attempted and the search service was unavailable. Treat all benchmark numbers in this skill as directional calibration points, not as audit-grade facts, and re-anchor them to the user's own cohort before making a decision that depends on them.
- Save-rate targets (10-15% good, 20%+ excellent) and recovery-rate range (25-40%). Internally consistent and standard, but benchmark-sensitive in the same way as C2.
- The "20-40% of churn is involuntary" range. Widely repeated and directionally safe for planning, but the actual share varies enormously with payment-region mix and customer type. Measure it locally before betting a quarter on it.

**Low / unverified -- flagged, do not present as fact:**

- **"A 20% save rate and 30% recovery rate recover 5-8% of lost MRR monthly, and that compounds."** Contradicted by the source member's own calculator on its own sample data (which yields ~15%, and the annual figure is linear, not compounding). Dropped from this skill; use the calculator. (C3)
- All expansion revenue estimates from `expansion_opportunity_scorer.py` -- approximation constants, not validated against any real deal history.
- Renewal-sentiment mapping (positive=100, neutral=60, negative=20, unknown=50) is a judgment encoding, not a measured scale. The source member's own calibration pitfalls warn against sentiment bias; treat it as the weakest input in the health score.

**A claim this skill deliberately does NOT make:** that health scores *predict* churn. The method is algorithmic weighting of signals, not a validated predictive model. The source member states this limitation plainly ("No predictive ML"), and the calibration loop exists precisely because default thresholds may not predict churn in your business until you tune them against actual churn events. If asked whether the model works, the honest answer is: it organizes signals into a defensible priority order, and it earns its keep only after you have validated it against your own churn history.

---

## Related Skills

- **customer-health-score** — deeper standalone treatment of health-score methodology, weighting debates, and threshold calibration. This skill uses health scores as one of two churn inputs; go there for methodology questions that are not about churn outcomes.
- **nps-feedback** — NPS/CSAT program design. This skill consumes NPS as an engagement input only.
- **customer-journey-mapping** — experiential mapping across stages; this skill only asks whether the account churns.
- **onboarding-adoption** — onboarding program design; the "not using it enough" and "too complicated" save offers route customers here.
- **expansion-renewals** — commercial strategy for upsell, cross-sell, and renewal negotiation; this skill hands off healthy accounts and whitespace findings.
- **revops-analysis** — the marketing-to-revenue pipeline upstream of retention.
- **pricing-strategy** — when churn's root cause is pricing or packaging mismatch, not save-offer design.
- **saas-metrics** / **saas-metrics-coach** — the financial-metric definitions behind NRR, GRR, LTV, and churn math.
- **email-sequence** — lifecycle nurture and onboarding emails; not dunning (dunning lives here).
- **campaign-analytics** — finding acquisition channels that produce high-churn customers.
- **signup-flow-cro** — pre-signup conversion; this skill starts after signup.
