---
name: ma-strategy
description: Mergers and acquisitions — both sides of the deal. Strategic rationale, target screening, due diligence, valuation, deal structure and term-sheet negotiation, and post-close integration. Use when evaluating an acquisition, preparing a company to be acquired, running M&A due diligence, planning the 100-day integration, structuring an earnout or lockup, or deciding whether to kill a deal. Triggers "M&A", "acquisition", "acqui-hire", "due diligence", "data room", "term sheet", "LOI", "earnout", "integration plan", "post-merger integration", "being acquired", "sell the company".
version: 1.1.0
metadata:
  source_members:
    - ma-playbook (Alireza Rezvani)
  domain: strategy / m&a
  consolidated_from: 1 member
  fixed_in_this_merge:
    - integration is no longer the last step; it begins pre-close (was presented as the final phase)
    - the two contradicting revenue-concentration thresholds (30% vs 40%) are reconciled onto one severity ladder
---

# M&A Strategy — both sides of the deal

Frameworks for acquiring a company and for being acquired. The two sides share a vocabulary and
a timeline but have opposite incentives — each gets its own mode.

## When to use

- **Buying:** strategic rationale, target screening, diligence, valuation, term-sheet negotiation,
  integration planning.
- **Selling:** readiness assessment, data-room preparation, advisor selection, negotiation, transition.
- **Mid-deal:** running or answering due diligence, structuring an earnout or lockup, deciding
  whether to keep going or walk.

## When NOT to use

- **Valuing your own business for internal planning** — use `investment-capital-allocation`; this
  skill values a company *as an acquisition target*, not as an operating asset.
- **Pricing a listed security trade** — neither skill; multiples here price a whole business.
- **Post-incident review or organisational change outside a deal** — `executive-postmortem` /
  `org-change-management`. This skill's integration mode is scoped to a transaction close.
- **Hiring a team without an asset purchase** — an acqui-hire is in scope, a bulk hire is not.

## Boundary with `investment-capital-allocation`

That skill owns *where capital goes* — internal capex gates, ranking a capital plan, hurdle rates,
DCF of an operating project. This skill owns *buying or selling a whole company*. The seam is
deliberate: if the question is "should we build this or buy it", `investment-capital-allocation`
prices the build and this skill prices the buy; the answer comes from comparing the two.

## The one diagram to hold in your head

```
                 BUYER SIDE                    SELLER SIDE
  rationale ──→ screening ──→ diligence ──→ valuation ──→ negotiation ──→ close
        ▲                                                       │
        └─────── rationale must survive diligence ─────────────┘
                                                     │
                          INTEGRATION STARTS HERE (Day −30), not at close
                                                     ▼
                              stabilize → orient → integrate → (kill switch?)
```

## Modes / frameworks

### Mode A — Acquiring

1. **Strategic rationale, before anything else.** Three questions, and the first one is the deal
   killer: *can you build this faster or cheaper?* If yes, do not acquire.
   - **Buy vs build** — the honest version of this question, priced against `investment-capital-allocation`.
   - **What are you buying?** Acqui-hire (talent), product (technology), or market (customers).
     The answer determines the valuation method and the integration shape.
   - **Integration complexity** — how hard is it to merge? Estimated here, scoped in Mode C.
2. **Target screening** → shortlist by fit with the rationale, not by availability.
3. **Due diligence** — Mode B.
4. **Valuation** — pick the method by what you are buying (table below).
5. **Negotiation** — the buyer's leverage is competing offers and the seller's urgency.
6. **Integration** — Mode C, **starting at Day −30**.

### Mode B — Due diligence

Six domains. The headline questions and the red flags, from the source checklist:

| Domain | Key questions | Red flags |
|---|---|---|
| Financial | Revenue quality, customer concentration, burn rate | >30% revenue from one customer |
| Technical | Code quality, tech debt, architecture fit | Monolith with no tests |
| Legal | IP ownership, pending litigation, contracts | Key IP owned by individuals |
| People | Key-person risk, culture fit, retention risk | Founders have no lockup/earnout |
| Market | Market position, competitive threats | Declining market share |
| Customers | Churn rate, NPS, contract terms | High churn, short contracts |

Full per-domain detail (revenue-quality subtests, code-review items, IP assignment checks,
HR-compliance items, market-position tests): `references/due-diligence-checklist.md`.

**Timeline** the source prescribes — preliminary 1–2 wk, deep dive 4–6 wk, confirmation 1–2 wk,
final 1 wk. Diligence that compresses below this leaves the buyer holding the risk.

**Severity discipline.** Every finding gets a severity, and the severity *determines the action* —
a finding without a severity cannot be acted on:

| Severity | Examples | Action |
|---|---|---|
| Deal killer | IP not properly assigned, undisclosed litigation, fraud | Walk away |
| Major renegotiation | Customer concentration >40%, key-person risk, tech debt >6 mo | Reduce price or add protections |
| Integration risk | Culture mismatch, legacy systems, manual processes | Budget for remediation |
| Monitor | High churn, declining NPS, aging tech stack | Track post-close |

### Mode C — Integration (the mode that decides whether the deal worked)

> Most acquisitions fail not because of bad deals but bad integration.

**The integration paradox:** move too fast and you break what you bought; move too slow and talent
leaves, customers churn, value evaporates. The source's rule: **decide on day 1 what stays separate
and what merges, then execute without wavering.**

- **Pre-close (Day −30 to 0)** — appoint ONE integration lead, reporting to the CEO, with authority
  over all workstreams, full-time for 100 days. Not a committee. Land the communication plan before
  close, not after.
- **Week 1 (days 1–7) — stabilize.** The first all-hands sets the tone; uncertainty is the enemy.
- **Month 1 (days 1–30) — orient.** People, technology, customers, and a visible quick win.
- **Months 2–3 (days 31–100) — integrate.** Systems integration by priority, culture integration,
  and a written definition of integration success.
- **Post-100 days** — cross-functional projects to prevent "two companies in a trenchcoat".

Full plan with owners and day-1 decisions per workstream: `references/integration-playbook.md`.

**The kill switch.** Review honestly at month 4 and month 6. Signs of failure: key people leaving
despite retention packages, churn above baseline, milestones consistently missed, culture clash
worsening, revenue synergies absent at month 6. Three options, in rising cost: double down with a
new lead and plan → operate semi-autonomously → divest. **Admitting failure early costs less than
dragging it out.** And the hardest one: if the *rationale* was wrong, no amount of integration
discipline recovers the value — kill it on that basis, not on the symptoms.

### Mode D — Being acquired

1. **Readiness signals** — inbound strategic interest, consolidation in the market, fundraising
   harder than operating, founder ready for a transition. None of these alone is a reason to sell;
   two or more is worth a conversation.
2. **Preparation, 6–12 months before** — clean and ideally audit the financials; document all IP
   and contracts; reduce customer concentration; lock up key employees; build the data room; engage
   an M&A advisor. Skipping preparation costs price, not just speed.
3. **Negotiation** — the seller's leverage is competing offers and their own replaceability:

| Term | What to watch | Your leverage |
|---|---|---|
| Valuation | Earnout traps (unreachable targets) | Multiple competing offers |
| Earnout | Milestone definitions, measurement period | Cash-heavy vs earnout-heavy split |
| Lockup | Duration, conditions | Your replaceability |
| Reps & warranties | Scope of liability | Escrow vs indemnification cap |
| Employee retention | Who gets offers, on what terms | Key-person dependencies |

## Conflict resolutions (decision rules)

### C1 — Integration was the last step; it must start pre-close (HIGH, fixed)

The source's quick start reads as a linear pipeline ending in `… → negotiation → integration`,
implying integration begins after close. Its own integration reference contradicts this flatly:
the integration lead is appointed at **Day −30**, the pre-close phase exists, and the first
all-hands is a week-1 deliverable. Every integration failure the reference names is a
late-start failure.

**Resolution:** integration begins at Day −30, in parallel with diligence and negotiation. The
pipeline diagram above makes this explicit, and Mode C's first bullet is the pre-close phase. The
linear reading was a summary artefact, not a workflow.

### C2 — Revenue concentration: 30% red flag vs 40% renegotiation (HIGH, reconciled)

The diligence table lists ">30% revenue from one customer" as a red flag; the severity guide lists
">40% customer concentration" as *major renegotiation*. Taken at face value the same finding both
raises an eyebrow and re-prices the deal at two different thresholds.

**Resolution:** these are two rungs of one ladder, not a contradiction — 30% is the **screening
flag** (investigate concentration; ask about contract length, renewal risk, and relationship
ownership) and 40% is the **deal-structure trigger** (price reduction or contractual protections).
The severity table above now reads 30% as the flag and 40% as the renegotiation line. Use the
lower number to *notice*, the higher number to *act*.

### C3 — "Most acquisitions fail" is asserted, not cited (MEDIUM, demoted)

The integration reference opens with the claim that most acquisitions fail on integration. It is
widely repeated and directionally consistent with the kill-switch framing, but no source is given
and no failure-rate number is stated anywhere in the family.

**Resolution:** the claim is kept as a *framing device* (it justifies the mode's existence) but is
**not stated as a statistic**. No percentage is asserted. Flagged low confidence below.

### C4 — Valuation multiples stated as ranges (MEDIUM, kept, flagged)

"2–15x ARR for SaaS" and "$1–3M per engineer in hot markets" are rules of thumb, not markets. The
spread on the revenue multiple is 7×, which makes it close to uninformative as a single number.

**Resolution:** kept as *order-of-magnitude orientation only*, with the method-selection rule doing
the real work — multiples for revenue-stage SaaS, comparables for market signal, DCF only for
profitable companies, per-engineer figures only for acqui-hires. Every multiple is flagged
low-confidence below and must be re-anchored against actual comparable transactions before use.

### C5 — The buyer's DD checklist and the seller's preparation list are inverse (LOW, kept)

The buyer's financial red flags are exactly the seller's preparation checklist, in reverse. This is
by design and is the most useful single insight in the family: **to prepare to be acquired, close
every red flag the buyer will look for.** Stated explicitly in Mode D step 2 rather than left
implicit.

## Red flags that apply to both sides

- No clear strategic rationale beyond "it's a good deal".
- Culture clash visible during diligence and ignored.
- Key people not locked in before close.
- Integration plan doesn't exist, or is "we'll figure it out".
- Valuation based on projections, not actuals.

## C-suite contribution map

| Role | Contribution to M&A |
|---|---|
| CEO | Strategic rationale, negotiation lead |
| CFO | Valuation, deal structure, financing |
| CTO | Technical diligence, integration architecture |
| CHRO | People diligence, retention planning |
| COO | Integration execution, process merge |
| CPO | Product roadmap impact, customer overlap |

For the operating context behind each role's view, use `csuite-context-system`; this table states
only what each role owes the deal.

## Reference docs

- `references/due-diligence-checklist.md` — full per-domain diligence checklist (856 words), red
  flag severity guide, diligence timeline
- `references/integration-playbook.md` — the 100-day integration plan (914 words): pre-close,
  week 1, month 1, months 2–3, post-100, failure modes, kill switch

## Confidence & unverified claims

- **HIGH** — C1 and C2. Both are pure internal contradictions resolved against the family's own
  detailed references; no external claim involved. The mode structure, the severity ladder, the
  negotiation tables, and the role map are the source's own substance, internally coherent.
- **MEDIUM** — the method-selection rule for valuation (which method fits which stage): standard
  practice, reasoned rather than sourced. C5's inverse-list insight is an observation about the
  family, not a market claim.
- **LOW / unverified:**
  - **All valuation multiples** — the 2–15x ARR band and the $1–3M per engineer figure are rules of
    thumb carried over from the source. Never checked against transactions, never market-current.
    Re-anchor against real comparables before quoting a number in a live deal.
  - **"Most acquisitions fail because of bad integration"** (C3) — kept as framing, never as a
    statistic; no failure rate is asserted.
  - **The diligence timeline** (1–2 / 4–6 / 1–2 / 1 weeks) and the **100-day** integration window
    are conventions, not empirics. They are defensible defaults for a mid-size technology deal and
    will be wrong at both extremes of deal size.
  - **The earnout and lockup leverage table** reflects seller-side common sense, not a negotiation
    dataset.
  - No web search was performed. Every rule above is either internal to the source or explicitly
    demoted to low confidence.
