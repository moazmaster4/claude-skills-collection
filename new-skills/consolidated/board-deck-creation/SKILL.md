---
name: board-deck-creation
description: "Build board and investor update decks as story-driven artifacts, not data dumps. Produces the slide-by-slide board pack (executive summary, metrics dashboard, CFO financials, CRO pipeline, CPO product, CMO growth, CTO engineering, CHRO team, CISO risk, strategic outlook, appendix), the Sequoia-style fundraising deck, condensed monthly updates, the 4-act narrative through-line, and the bad-news delivery framework. Use when preparing a board deck, board pack, investor update, quarterly business review (QBR), fundraising/investor deck, or board presentation. Never invents numbers — gaps are explicit [TBD] placeholders."
license: MIT
command: /board-deck
metadata:
  version: 2.0.0
  author: consolidated from skills by Alireza Rezvani
  category: business / board
  domain: board-governance
  updated: 2026-09-21
  consolidated_from:
    - board-deck-builder (/root/.claude/skills/board-deck-builder)
  bundled_assets:
    - references/deck-frameworks.md
    - templates/board-deck-template.md
    - scripts/arr_waterfall.py
  sibling_skills:
    - executive-advisory (advisory judgment, board-prep rehearsal, governance calendar, calculators)
    - company-narrative-messaging (cross-audience story consistency, crisis communication)
    - roadmap-communication (roadmap artifacts, release notes)
    - plan-premortem (stress-test the plan before presenting it)
    - board-meeting (6-phase board deliberation protocol)
triggers:
  - board deck
  - board pack
  - board presentation
  - board update
  - board meeting deck
  - investor update
  - investor deck
  - fundraising deck
  - investor relations
  - quarterly review
  - quarterly business review
  - QBR
  - board narrative
  - board slides
  - deck for the board
  - prepare board meeting
---

# Board Deck Creation

Build board decks that tell a story — not just show data. Every section has an owner, a narrative, and a "so what."

This skill **produces the deck artifact**. It does not decide strategy, stress-test assumptions, or rehearse you for the room — those belong to the sibling skills listed under Sibling Boundaries below.

## When To Use

Use this skill when the deliverable is a **deck someone will read or present**:

- A **quarterly board update** (full board pack, all sections).
- A **monthly condensed update** (early-stage / high-burn situations).
- A **fundraising or investor deck** (Sequoia-style narrative structure).
- A **quarterly business review (QBR)** for executives or investors.
- A **rewrite of an existing deck** that has no narrative, buried bad news, or metrics without targets.

Do **not** use this skill when:

- You need **advisory judgment on a strategic question** — use `executive-advisory` (virtual board of directors).
- You need to **rehearse hard questions and know your numbers cold** — use `executive-advisory` → `board-prep` reference.
- You need to **stress-test the plan's assumptions before you present it** — use `plan-premortem`.
- You need a **roadmap, release notes, or changelog** — use `roadmap-communication`.
- You are managing **cross-audience story consistency or a crisis communication** — use `company-narrative-messaging`. This skill handles bad news *inside the deck*; that one handles what you told employees vs. investors vs. customers.
- You are **running the board deliberation itself** — use `board-meeting` (6-phase protocol).

## Quick Start

```
/board-deck [quarterly|monthly|fundraising] [stage: seed|seriesA|seriesB|growth]
```

Examples:
```
/board-deck quarterly seriesA
/board-deck monthly seed
/board-deck fundraising seriesA
```

Then **provide the metrics you actually have**. This skill fills gaps with explicit `[TBD]` placeholders and flags them in a coverage list at the end. **It never invents numbers.**

The `stage` argument does two things, and only two things:
1. **Sets default cadence** — `seed` → monthly mode; `seriesA` and up → quarterly mode (override explicitly when reality differs).
2. **Selects investor tailoring** — see the Investor Tailoring matrix in `references/deck-frameworks.md` (early-stage VCs, growth-stage VCs, strategic investors, angels).

Stage does **not** change the deck structure. Structure is chosen by the mode, not the stage.

## Modes

Three modes. Each has a fixed structure, a slide budget, and a pre-read window.

| Mode | Structure | Slide budget | Pre-read window | When |
|------|-----------|--------------|-----------------|------|
| **quarterly** | Board pack, sections 1-11 below | 10-12 body slides + appendix ≤12 (total ≤25) | 72h preferred, 48h minimum | Series A+; the standard full board meeting |
| **monthly** | Sections 2, 3, 4, 9 only (dashboard, financials, pipeline, top risks) | 4-6 slides; skip any slide where nothing changed | 24h | Seed stage, high-growth A, or any elevated-risk period |
| **fundraising** | Sequoia 10-slide format (see `references/deck-frameworks.md`) | 10-15 slides + appendix | n/a (sent on request) | Raising a round; also fits an investor update to a new prospect |

Mode selection rule: **if the audience already knows the company, use quarterly or monthly. If they do not, use fundraising.** Boards know the company — skip the pitch.

## Deck Structure — Quarterly Mode (Standard Order)

Every slide follows: **Headline → Data → Narrative → Ask/Next**. The headline is the takeaway, not a topic label.

### 1. Executive Summary (CEO)
**3 sentences. No more.**
- Sentence 1: State of the business (where we are)
- Sentence 2: Biggest thing that happened this period
- Sentence 3: Where we're going next quarter and what determines success

*Bad:* "We had a good quarter with lots of progress across all areas."
*Good:* "We closed Q3 at $2.4M ARR (+22% QoQ), signed our largest enterprise contract, and enter Q4 with 14-month runway. The strategic shift to mid-market is working — ACV up 40% and sales cycle down 3 weeks. Q4 priority: close the $3M Series A and hit $2.8M ARR."

### 2. Key Metrics Dashboard (COO)
**6-8 metrics max. Use a table.** Every metric needs a target and a status.

| Metric | This Period | Last Period | Target | Status |
|--------|-------------|-------------|--------|--------|
| ARR | $2.4M | $1.97M | $2.3M | ✅ |
| QoQ growth | 22% | 19% | 17% | ✅ |
| Burn multiple | 1.8x | 2.1x | <2x | ✅ |
| NRR | 112% | 108% | >110% | ✅ |
| CAC payback | 11 months | 14 months | <12 months | ✅ |
| Headcount | 24 | 21 | 25 | 🟡 |

Pick metrics the board actually tracks. Swap out anything they have said they do not care about. The **Target column must come from the company's own plan** — never from an external benchmark table (see Confidence & Unverified Claims).

### 3. Financial Update (CFO)
- P&L summary: Revenue, COGS, Gross margin, OpEx, Net burn
- Cash position and runway (months)
- Burn multiple trend (3-quarter view)
- Variance to plan (what was different and why)
- Forecast update for next quarter

**One sentence on each variance.** Boards hate "revenue was below target" with no explanation. Say why.

### 4. Revenue & Pipeline (CRO)
- ARR waterfall: starting → new → expansion → churn → **contraction** → ending (all five movement lines, always — see Conflict Resolution C6)
- NRR and logo churn rates
- Pipeline by stage (in $, not just count)
- Forecast: next quarter with a confidence level
- Top 3 deals: name / amount / close date / risk

**The forecast must have a confidence level.** "We expect $2.8M" is weak. "High confidence $2.6M, upside to $2.9M if two late-stage deals close" is useful.

### 5. Product Update (CPO)
- Shipped this quarter: 3-5 bullets, user impact for each
- Shipping next quarter: 3-5 bullets with target dates
- PMF signal: NPS trend, DAU/MAU ratio, feature adoption
- One key learning from customer research

**No feature lists.** Only features with evidence of user impact.

### 6. Growth & Marketing (CMO)
- CAC by channel (table)
- Pipeline contribution by channel ($)
- Brand/awareness metrics relevant to stage (traffic, share of voice)
- What's working, what's being cut, what's being tested

### 7. Engineering & Technical (CTO)
- Delivery velocity trend (last 4 quarters)
- Tech debt ratio and plan
- Infrastructure: uptime, incidents, cost trend

**Keep this short unless there is a material issue.** Boards do not need sprint details. Security goes on section 9, not here — one infra/uptime line at most (Conflict Resolution C5).

### 8. Team & People (CHRO)
- Headcount: actual vs plan
- Hiring: offers out, pipeline, time-to-fill trend
- Attrition: regrettable vs non-regrettable
- Engagement: last survey score, trend
- Key hires this quarter, key open roles

### 9. Risk & Security (CISO)
- Security posture: status of critical controls
- Compliance: certifications in progress, deadlines
- Incidents this quarter (if any): impact, resolution, prevention
- Top 3 risks and mitigation status

### 10. Strategic Outlook (CEO)
- Next quarter priorities: 3-5 items, ranked
- Key decisions needed from the board
- Asks: budget, introductions, advice, votes

**The asks slide is the most important slide in the deck.** Be specific. "We'd like 3 warm introductions to CFOs at Series B companies" beats "any help would be appreciated."

### 11. Appendix
- Detailed financial model
- Full pipeline data
- Cohort retention charts
- Customer case studies
- Detailed headcount breakdown

The appendix is for due diligence, not for the meeting. If the appendix exceeds its budget (Conflict Resolution C1), cut it — boards do not read it.

## Narrative Framework

Boards see 10+ decks per quarter. Yours needs a through-line.

**The 4-Act Structure** (works for good news and bad news — it is credible because it acknowledges reality):
1. **Where we said we'd be** (last quarter's targets)
2. **Where we actually are** (honest assessment)
3. **Why the gap exists** (one cause per variance, not excuses)
4. **What we're doing about it** (specific, dated actions)

**Opening frame:** start with the one thing that matters most. The board should know the key message by slide 3, not slide 30.

**Slide titles are takeaways.** "Q3 ARR $2.4M, +22% QoQ, ahead of plan" is a title. "ARR Update" is a topic label. Rewrite every label as a takeaway.

## Delivering Bad News

Never bury it. Boards find out eventually, and finding out late makes it worse.

**Framework:**
1. **State it plainly** — "We missed Q3 ARR target by $300K (12% gap)"
2. **Own the cause** — "Primary driver was longer-than-expected sales cycle in the enterprise segment"
3. **Show you understand it** — "We analyzed 8 lost/stalled deals; the pattern is X"
4. **Present the fix** — "We've made 3 changes: [specific, dated changes]"
5. **Update the forecast** — "Revised Q4 target is $2.6M; here's the bottom-up build"

**What NOT to do:**
- Do not lead with good news to soften bad news — boards notice and distrust the framing.
- Do not explain without owning — "market conditions" is a context, not a cause.
- Do not present a fix without data behind it.
- Do not show a revised forecast without showing your assumptions.

**Ethical guardrail:** this framework governs *framing*, never *disclosure*. Material information the directors are entitled to under their fiduciary role — a co-founder departure, a material lawsuit, a lost major customer, a runway shortfall — is disclosed first and framed second. Framing bad news is legitimate; omitting it is not. If a disclosure is legally sensitive, say so explicitly and route it through counsel before the deck goes out.

For a full scenario table (missed target, key customer churned, key exec left, burn accelerated, market headwinds, delayed fundraise) see `references/deck-frameworks.md`.

## Common Board Deck Mistakes

| Mistake | Fix |
|---------|-----|
| Too many slides (total >25) | Cut ruthlessly — if you can't explain it in the room, the slide is wrong |
| Metrics without targets | Every metric needs a target and a status |
| No narrative | Data without story forces boards to draw their own conclusions |
| Burying bad news | Lead with it, own it, fix it |
| Vague asks | Specific, actionable, person-assigned asks only |
| No variance explanation | Every gap from target needs one-sentence cause |
| Stale appendix | The appendix is only useful if it's current |
| Designing for the reader, not the room | Decks are presented — they must work spoken aloud |
| Topic-label titles | Every title is a takeaway |
| Borrowed benchmarks as targets | Targets come from your plan; benchmarks are reference-only |

## Step-By-Step Procedure

1. **Establish mode and stage.** Ask (or infer) quarterly / monthly / fundraising and the company stage. If unknown, default to `quarterly` and note the assumption.
2. **Collect the inputs.** Ask for: last deck + targets, current metrics, P&L, pipeline export, headcount, and any bad news the user is hesitating to include. Do not proceed to drafting until bad news is on the table (it surfaces anyway; better here than on slide 14).
3. **Compute the hard numbers, don't hand-wave them.** Run `scripts/arr_waterfall.py` to build the ARR waterfall, NRR, logo churn impact, burn multiple, and runway. The script refuses to emit a number it was not given — it returns `[TBD]` placeholders, which is the intended behavior.
4. **Choose the structure for the mode.** Quarterly → sections 1-11. Monthly → sections 2, 3, 4, 9. Fundraising → Sequoia 10-slide format.
5. **Draft the narrative first, slides second.** Write the 4-act through-line and the executive summary's 3 sentences before any other slide. If you cannot write the summary, the story is not clear yet.
6. **Fill the template.** Use `templates/board-deck-template.md`. Fill every bracketed field. Leave `[TBD]` where data is missing — do not estimate, interpolate, or "typical-value" a number.
7. **Apply the bad-news framework** to every variance and every miss, in order: state → own → understand → fix → re-forecast.
8. **Run the quality gates** (below). Fix failures, re-run.
9. **Emit the coverage list.** At the end of the draft, list every `[TBD]`, every assumed input, and any section the user declined to supply. This is what the user must verify before the deck is sent.
10. **Recommend the pre-read and follow-up cadence** for the mode (72h/48h quarterly, 24h monthly; follow-up action items within 24 hours of the meeting).

### Quality Gates (run before the deck ships)
- [ ] Total slides within the mode budget, appendix included.
- [ ] Every metric in the dashboard has a target and a status — no orphan numbers.
- [ ] Every variance to plan has a one-sentence cause.
- [ ] The forecast has an explicit confidence level.
- [ ] Every ask has a name attached and is specific.
- [ ] Every title is a takeaway, not a topic label.
- [ ] Bad news appears early and follows the 5-step framework.
- [ ] No number in the deck is invented — all gaps are marked `[TBD]`.
- [ ] No target was copied from an external benchmark table.
- [ ] The deck reads aloud in the time budget (quarterly: 30 min pre-read + 90 min discussion; monthly: 45-60 min).

## Output Format

Deliver, in this order:
1. **The deck** — markdown slide-by-slide (one `## Slide N` per slide), using `templates/board-deck-template.md` as the base.
2. **Speaker notes** — 2-3 lines per slide on what to say aloud, since decks are presented, not read.
3. **The coverage list** — every `[TBD]`, assumption, and declined input, with a recommendation on which ones must be resolved before sending.
4. **The ask summary** — the board asks and decisions needed, lifted out so they can be tracked to closure after the meeting.

## Conflict Resolutions (Decision Rules)

These are the internal contradictions found in the source skill and how they were resolved. Keep the rule, not the original ambiguity.

- **C1 — Slide budget.** The source said quarterly decks are "20-30 slides" while also listing ">25 slides" as a mistake, and its own 11-section template produces ~11 slides. **Resolution:** quarterly = 10-12 body slides + appendix ≤12, total ≤25 including appendix. The "20-30" figure described the whole pack *including* appendix; the mistake table's ≤25 limit is the binding constraint. Appendix-only cap of 20 in the reference is treated as an outer limit for due-diligence-heavy quarters, not a target.
- **C2 — Two incompatible structures.** The source's standard order opens with an executive summary; its fundraising guidance points to the Sequoia format, which opens with company purpose/problem/solution. **Resolution:** split into modes. Quarterly/monthly use the board pack; fundraising uses Sequoia. Decision rule: *audience knows the company → board pack; audience does not → Sequoia.* Never blend them — a board pack with a pitch opening wastes the board's time.
- **C3 — Monthly scope.** The source's cadence notes list pipeline in the monthly deck while the reference says monthly is "metrics dashboard + financials + top risks only," and both conflict with the stated "8-12 slides" for a condensed deck. **Resolution:** monthly = sections 2, 3, 4, 9 → 4-6 slides, pipeline retained (the CRO forecast is core), and the "skip slides where nothing changed" rule applies. 8-12 slides was inconsistent with "condensed" and is dropped.
- **C4 — Pre-read timing.** SKILL said 48 hours; the reference said 48 hours with 72 preferred. **Resolution:** quarterly 72h preferred / 48h minimum; monthly 24h. Ordered and non-contradictory.
- **C5 — Security appears twice.** Section 7 (CTO) has a security one-liner and section 9 (CISO) owns the security slide. **Resolution:** CTO gets one infra/uptime line only; CISO owns posture, compliance, incidents, and the top-3 risk table. Security issue that is material gets its own CISO slide and is named in the executive summary.
- **C6 — ARR waterfall lines.** Section 4's description lists five movements but omits contraction, while the template includes it. **Resolution:** always include contraction as its own line. NRR cannot be computed correctly without it, and hiding contraction in churn is a credibility loss.
- **C7 — Invocation.** The source referenced `/board-deck` in prose but declared no command field, and its name (`board-deck-builder`) did not match it. **Resolution:** `command: /board-deck` is declared in frontmatter. The merged skill answers to both the `/board-deck` command and the natural-language triggers above.
- **C8 — Benchmarks vs targets.** The reference's benchmark tables (Point Nine-style SaaS targets, Sequoia format) could be pasted into the Target column as if they were the company's plan. **Resolution:** Target columns come from the company's own plan only. Benchmarks are labeled external and used for commentary ("our NRR of 112% sits above the >110% band typically associated with healthy Series A SaaS"), never as targets. See Confidence & Unverified Claims.
- **C9 — Unused stage argument.** `seed|seriesA|seriesB` changed nothing in the source output. **Resolution:** stage now does exactly two things — default cadence and investor-tailoring selection — and is documented as such. It does not alter structure.
- **C10 — ARR vs MRR.** The reference asserts "ARR (not MRR — boards think annually)" as fact. **Resolution:** ARR is the primary metric in every deck (a board convention, widely followed), and MRR may appear as supporting detail where the business is genuinely monthly. The claim that boards categorically think annually is softened to a convention, not stated as a fact about all boards.
- **C11 — Spin risk.** The bad-news framework could be misused to soften material bad news out of the deck. **Resolution:** the ethical guardrail above separates disclosure (non-negotiable, first) from framing (skillful, second).

## Cadence Notes

- **Quarterly (standard):** full deck, all sections. 2 hours: 30 min pre-read, 90 min discussion. Voting items at the end. Add 1-2 deep-dive topics beyond the standard update.
- **Monthly (early-stage):** condensed — dashboard, financials, pipeline, top risks. 45-60 minutes, more conversational tone. Skip slides where nothing changed.
- **Increase frequency when:** approaching 6-month runway, major strategic pivot, fundraise in progress, significant underperformance vs plan, or M&A discussions.
- **Logistics:** one note-taker (EA or COO, never the CEO — the CEO needs to be present). Follow up with action items, voting outcomes, and the next meeting date within 24 hours. Use a board portal (Carta, Boardable, Notion) for version control and D&O protection rather than email.

## Sibling Boundaries

Where this skill stops and another begins. These are non-overlapping by design; do not duplicate the other skill's content here.

- **`executive-advisory`** — owns advisory judgment (the virtual board of directors), board composition and governance, the annual board calendar, the meeting-preparation timeline, director-by-director prep, and the calculator scripts (`burn_rate_calculator.py`, `churn_analyzer.py`, `fundraising_model.py`). Use it to *decide* and to *rehearse*; use this skill to *write the deck*.
- **`company-narrative-messaging`** — owns the single coherent company story across employees, investors, customers, and candidates, plus contradiction detection between audiences and crisis communication sequences. Use it when the same news must land consistently in an all-hands, an investor update, and a recruiting deck.
- **`roadmap-communication`** — owns roadmap narratives, stakeholder updates, release notes, and changelogs. Section 5 of the board deck summarizes product impact; it is not a roadmap.
- **`plan-premortem`** — owns stress-testing a plan's assumptions before resources are committed. Run it on the plan *inside* the deck before you present that plan to a board.
- **`board-meeting`** — owns the 6-phase deliberation protocol (context load, isolated C-suite contributions, critic analysis, synthesis, founder review, decision extraction). This skill produces the artifact; that one runs the meeting.

## Confidence & Unverified Claims

- **High confidence.** The deck structure, section ownership, narrative framework, bad-news framework, mistake table, and cadence logic. These are internally coherent, operationally executable, and their worked examples are arithmetically verified (the source's ARR waterfall reconciles: 1,970 + 480 + 120 − 90 − 35 = 2,445, and NRR = (2,445 − 480)/1,970 = 99.7%, both correct).
- **Medium confidence — attributed, not verified.** The benchmark table in `references/deck-frameworks.md` (MoM growth, NRR, gross margin, CAC payback, burn multiple, logo churn bands) is presented as a Point Nine / Christoph Janz-style early-stage SaaS board-pack convention. The Sequoia 10-slide structure is presented as Sequoia's canonical format, with the source's own variation noted (the source lists competition/product within slide 6; widely circulated versions split competition and product). An attempt to verify both against primary sources during consolidation **failed — the web search service returned no citable results**. Treat both as widely-followed industry conventions, not as authoritative or current figures. Never enter them into a deck's Target column (C8); use them only for attributed commentary.
- **Low confidence / unverified.** The specific numeric bands in the benchmark table (e.g. "burn multiple <2x is good, >3x is a problem", "MoM growth >20% is great") are rule-of-thumb heuristics with no primary source located. They shift by stage, sector, and vintage. Present them with attribution and a caveat, or omit them. Do not present them as targets or as facts about what a board expects.
- **Verified by construction.** Every placeholder rule, slide budget, and decision rule in this document was checked against the sibling skills listed above for contradiction. None found. The arithmetic helper in `scripts/arr_waterfall.py` is verified by the worked example in the reference file.

## References

- `references/deck-frameworks.md` — SaaS board pack metrics and benchmark table, ARR waterfall worked example, Sequoia fundraising structure, investor tailoring matrix, bad-news scenario table, appendix contents, cadence and meeting logistics.
- `templates/board-deck-template.md` — fill-in template for a complete quarterly board deck (sections 1-11 + appendix), with monthly and fundraising variants noted inline.
- `scripts/arr_waterfall.py` — computes the ARR waterfall, NRR, burn multiple, and runway from supplied figures; returns `[TBD]` for anything not provided rather than inventing it.
