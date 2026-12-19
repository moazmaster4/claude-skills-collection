# Board Deck Frameworks

Reference material for `board-deck-creation`. Read alongside `../SKILL.md` — the decision rules in that file govern where the guidance here applies.

> **Provenance and confidence:** the frameworks below are attributed to the sources named. An
> attempt to verify them against primary sources during consolidation **failed — the web search
> service returned no citable results.** Treat them as widely-followed industry conventions, not as
> authoritative or current figures. Benchmark numbers are **external reference only** — never enter
> them into a deck's Target column (SKILL.md, conflict C8).

---

## The SaaS Board Pack (Point Nine / Christoph Janz style)

Point Nine's board pack format became a widely-imitated standard for early-stage SaaS. Core
principle: **the numbers tell the story; the narrative explains the numbers.**

### Required Metrics (the conventional SaaS board set)
- **ARR** as the headline revenue metric (MRR may appear as supporting detail — see SKILL.md C10)
- **MoM / QoQ growth rate**
- **NRR (Net Revenue Retention)** — conventionally the single most-watched SaaS metric
- **Gross margin**
- **CAC payback period** — months to recover customer acquisition cost
- **Burn multiple** = net burn / net new ARR
- **Runway** — months at current burn

### Benchmark Table (EXTERNAL — reference only, not targets)

> These bands are rule-of-thumb heuristics attributed to early-stage SaaS board-pack convention.
> No primary source was locatable to verify them (see Confidence & Unverified Claims in SKILL.md).
> They shift by stage, sector, and vintage. Use for attributed commentary only, or omit.

| Metric | "Good" | "Great" | "Warning" |
|--------|--------|---------|-----------|
| MoM growth | 10-15% | >20% | <7% |
| NRR | >110% | >130% | <100% |
| Gross margin | >65% | >75% | <60% |
| CAC payback | <18 months | <12 months | >24 months |
| Burn multiple | <2x | <1.5x | >3x |
| Logo churn | <10%/yr | <5%/yr | >15%/yr |

Correct usage: *"Our NRR of 112% sits above the >110% band commonly cited for healthy Series A SaaS."*
Incorrect usage: pasting ">110%" into the Target column of the dashboard. Targets come from your plan.

A mild internal tension in these bands is preserved deliberately: gross margin is described as
"typically 60-80% for SaaS" while the table marks <60% a warning and >65% good. The first is a
typical-range observation; the second is a quality threshold. Neither contradicts the other — a
company can sit inside the typical range and still be below the good threshold.

### SaaS ARR Waterfall

Show this every quarter. **All five movement lines, always** (SKILL.md, conflict C6) — contraction
gets its own line because NRR cannot be computed correctly without it, and folding contraction into
churn hides downgrades the board will ask about.

```
Starting ARR:        $1,970,000
+ New ARR:           +$480,000   (new logos)
+ Expansion ARR:     +$120,000   (upsells/cross-sells)
- Churned ARR:       -$90,000    (cancellations)
- Contraction ARR:   -$35,000    (downgrades)
= Ending ARR:        $2,445,000
```

**NRR** (excludes new-logo ARR, per the standard convention):
```
NRR = (Starting + Expansion - Churned - Contraction) / Starting
    = (1,970,000 + 120,000 - 90,000 - 35,000) / 1,970,000
    = 1,965,000 / 1,970,000
    = 99.7%   <-- flag this: below 100% means the installed base is shrinking
```
Equivalent form: `NRR = (Ending - New) / Starting = (2,445,000 - 480,000) / 1,970,000 = 99.7%`.
Both forms agree — verified during consolidation.

**Burn multiple** = net burn / net new ARR. With the quarter above (net new ARR = 480 + 120 − 90 −
35 = 475K) and a quarterly net burn of $855K: burn multiple = 855/475 = 1.8x.

---

## Sequoia-Style Board / Fundraising Deck Structure

The canonical fundraising deck, used for raising rounds and for investor updates where the audience
does not yet know the company:

1. **Company Purpose** — one sentence, the existential "why"
2. **The Problem** — pain, size, who has it
3. **The Solution** — what you do, how it's different
4. **Why Now** — market timing, tailwinds, enabling factors
5. **Market Size** — TAM/SAM/SOM with bottom-up methodology
6. **Competition / Product** — competitive landscape (2x2), honest about rivals, plus product/demo
7. **Business Model** — how you make money, pricing, CAC, LTV, gross margin
8. **Traction / Roadmap** — proof it's working: growth, retention, logos; then the next 12-18 months
9. **Team** — why you're the ones to win this
10. **Financials & The Ask** — 3-year model with assumptions, amount, use of funds, milestones to
    the next round

> **Variation note (medium confidence):** the source skill lists a 10-item version that folds
> competition into slide 6 with product. Widely circulated versions split competition and product
> into separate slides. Either is defensible; pick one and keep the deck ≤15 slides. The source's
> own summary omitted competition and business model from its numbered list — that is an omission,
> not an alternative, and both are restored here.

**For ongoing board updates:** swap slides 1-5 (context) for "State of the Business" and "Last
Quarter vs Plan." Boards know the company — skip the pitch. (This is the quarterly mode in
SKILL.md; the two structures are never blended — conflict C2.)

**Sequoia-style writing principles:** one core idea per slide; the title is the takeaway; every
claim carries a number or an example; the argument closes a loop from problem to capital; show the
demo or screenshot rather than describing it; never write "we have no competitors" — it signals no
market or no thought. Appendix carries the detail (full model, architecture, customer interviews)
and is pulled in only when asked.

---

## Investor-Specific Tailoring

Selected by the `stage` argument. Changes emphasis and commentary only — never the structure.

### What Different Investor Types Care About

**Early-stage VCs (Seed, A):**
- Growth rate above all else
- NRR — "does the product retain?"
- Founder-market fit narrative
- Milestone achievement vs last board meeting

**Growth-stage VCs (B, C):**
- Capital efficiency (burn multiple, CAC payback)
- GTM repeatability — can you hire 10 AEs and have it work?
- Market leadership signals
- Path to profitability (even if years away)

**Strategic investors:**
- Synergies with their portfolio/business
- Technology differentiation
- Partnership potential

**Angels:**
- Team above all
- Personal conviction in the thesis
- Exit scenarios

### Tailoring the Narrative
- If you're ahead of plan: "Here's why, and here's how we'll sustain it"
- If you're behind plan: "Here's why, here's what we've learned, here's the new plan"
- If the plan was wrong: "The assumption that was wrong, what we know now, updated thesis"

Never pretend the plan was right when it wasn't. Board members have memories and models.

---

## How to Present Bad News

Boards have seen everything. What loses credibility isn't bad results — it's bad framing.

### The Credibility Formula
1. **Lead with the headline** — "We missed ARR target by 18%"
2. **Quantify the gap** — absolute and percentage
3. **Diagnose the cause** (one primary, max two secondary)
4. **Show your work** — "We analyzed 12 churned/stalled deals and found..."
5. **Present the fix** — specific, dated, owned by a name
6. **Update the forecast** — bottom-up rebuild, not wishful thinking
7. **Flag the risk** — "If X doesn't close, here's the contingency"

### What "Showing Your Work" Looks Like
Bad: "Sales cycle was longer than expected."
Good: "Sales cycle stretched from 45 to 72 days. Root cause: new legal review requirement at
enterprise accounts, triggered by our SOC 2 Type II gap. Fix: SOC 2 audit underway (target: Dec 15),
and we've pre-built contract language to accelerate review. Impact: estimated 3 stalled deals
($420K ARR) unblock in Q4."

### Scenarios and How to Handle Each
| Scenario | Frame |
|----------|-------|
| Missed revenue target | Lead with it; diagnose cause; bottom-up revised forecast |
| Key customer churned | Announce it; explain why; show retention analysis of remaining accounts |
| Key exec left | Announce it; show succession/coverage plan; don't overpromise the replacement timeline |
| Burn accelerated | Show P&L detail; explain what drove it; adjust runway projection; plan to fix |
| Market headwinds | Acknowledge; show relative performance vs peers; pivot if needed |
| Fundraise delayed | Runway impact; bridge options; revised timeline |

> **Disclosure guardrail:** this table governs framing, not disclosure. Material facts the directors
> are entitled to are disclosed first and framed second. See SKILL.md, ethical guardrail.

---

## Appendix Data That Boards Actually Use

Boards use the appendix for due diligence, not during the meeting. Include:

**Financial:**
- Full P&L (monthly for last 4 quarters)
- Cash flow statement
- 3-year model with assumptions
- Unit economics by cohort

**Revenue:**
- Customer list by ARR (anonymized or full, per board agreement)
- Pipeline detail by deal
- Cohort analysis (NRR by cohort vintage)
- Churn analysis: when, why, segment

**Product:**
- Feature adoption rates
- NPS score distribution and trend
- DAU/MAU by segment

**Team:**
- Org chart
- Full headcount list with fully loaded costs
- Open reqs with priority ranking

**Budget rule (SKILL.md, conflict C1):** the appendix is capped at 12 slides in a normal quarter,
with an outer limit of 20 for due-diligence-heavy quarters. Total deck — body plus appendix — must
not exceed 25 slides. If it does, cut: boards do not read an oversized appendix.

---

## Quarterly vs Monthly Board Meetings

### Quarterly (Series A+)
- Full board pack, all sections
- 2 hours: 30 min pre-read, 90 min discussion
- Voting items at end
- Sent 72 hours before (48 hours minimum)
- Add 1-2 "deep dive" topics beyond standard update

### Monthly (Seed / High-Growth A)
- Metrics dashboard + financials + pipeline + top risks only
- 45-60 minutes
- Informal tone, more conversational
- Sent 24 hours before
- Skip slides for items where nothing changed

### When to Increase Frequency
- Approaching 6-month runway
- Major strategic pivot
- Fundraise in progress
- Significant underperformance vs plan
- M&A discussions

---

## Meeting Logistics (Often Overlooked)

- **Pre-read requirement:** board packs should be read before the meeting. If you are presenting
  slides, you are wasting time. Open with: "I'll be brief on X since you've read it. Want to spend
  time on Y?"
- **One note-taker:** CEO's EA or COO; not the CEO (they need to be present)
- **Follow-up within 24 hours:** action items, voting outcomes, next meeting date
- **Board portal vs email:** use a board portal (Carta, Boardable, Notion) for version control and
  D&O protection
