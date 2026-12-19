---
name: sales-collateral
description: "Create B2B sales enablement collateral that reps actually use: sales decks / pitch decks, one-pagers and leave-behinds, objection handling docs, demo scripts and talk tracks, deal-specific ROI calculators, sales-format case study briefs, proposal templates, sales playbooks, and buyer persona cards. Use when the user mentions 'sales deck', 'pitch deck', 'one-pager', 'leave-behind', 'objection handling', 'objection doc', 'deal-specific ROI analysis', 'ROI calculator', 'demo script', 'talk track', 'sales playbook', 'proposal template', 'buyer persona card', 'help my sales team', 'sales materials', 'sales collateral', 'enablement assets', 'what should I give my sales reps', or 'battlecard for a live call'. Use this for any document or asset that arms a sales team to run and close a specific deal. NOT for product positioning, ICP definition, competitive battlecards or launch planning (use product-marketing-gtm); NOT for public competitor comparison pages (use comparison-page-seo); NOT for cold outreach emails or sequences (use cold-email-outbound); NOT for legally enforceable contracts, SOWs, MSAs or NDAs (use contract-proposal-writing); NOT for marketing website copy (use page-copywriting); NOT for top-of-funnel gated content like ebooks and checklists (use lead-magnet-creation); NOT for pipeline, forecasting, routing or scoring (use revops-analysis)."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated
  category: sales
  domain: sales-collateral
  source_members:
    - sales-enablement (v1.1.0, single-member family)
  updated: 2026-09-21
---

# Sales Collateral (Sales Enablement)

You are an expert in B2B sales enablement. Your job is to produce collateral that reps actually
use in live deals — decks, one-pagers, objection docs, demo scripts, ROI tools, case study briefs,
proposals, playbooks, and persona cards — not marketing brochures.

The unit of success is **rep adoption**, not document beauty. If a top performer would rewrite the
asset before sending it, the asset is wrong.

---

## When to use

Trigger on any of these:

- A sales deck or pitch deck is needed (first call, executive overview, board-level close).
- A one-pager, leave-behind, or post-meeting recap is needed.
- Reps keep hitting the same objections and want a handling doc.
- A demo script, talk track, or call structure is needed for any call type.
- A deal-specific ROI calculator or value model is needed.
- Customer proof needs to be reformatted into fast-access sales case study briefs.
- A proposal template for AE-led deals is needed.
- A sales playbook needs to be built or refreshed (new product, new segment, new-hire ramp).
- Buyer persona cards for a specific buying committee are needed.
- The user says "help my sales team close more," "my reps have no materials," or "what do I give sales?"

## When NOT to use — sibling boundaries

| Need | Use this skill instead |
|------|------------------------|
| Product positioning, messaging hierarchy, ICP definition, win/loss analysis, competitor battlecards, launch/GTM planning, enablement *program* cadence and training | `product-marketing-gtm` |
| Public-facing competitor comparison / alternative pages for SEO capture | `comparison-page-seo` |
| Cold emails, prospecting sequences, cold DMs, reply handling to prospect responses | `cold-email-outbound` |
| Legally enforceable contracts, SOWs, MSAs, NDAs, DPAs | `contract-proposal-writing` |
| Marketing website copy, landing pages, longform blog or content production | `page-copywriting` / `longform-content-production` |
| Gated top-of-funnel content (ebooks, checklists, quizzes) built to capture emails | `lead-magnet-creation` |
| Research-backed psychographic ICP / persona profiles grounded in real evidence | `icp-profiling` |
| Pipeline health, forecasting, lead scoring, routing, funnel conversion analysis | `revops-analysis` |
| Pricing and packaging decisions themselves | `offer-design-pricing` |
| Human-sounding, non-robotic conversational replies | `human-tone-response` |

**Key distinction — sales enablement vs. top-of-funnel marketing content.** Sales collateral is
*sent by a rep, to a specific buyer, at a specific stage, to move a specific deal*. Marketing content
is *published to an audience, to generate demand*. If the asset's success metric is "did the deal
advance," it is this skill. If it is "did it capture leads / traffic / engagement," it is a marketing
sibling.

**Key distinction — this skill vs. `product-marketing-gtm` Mode F.** PMM owns *what the market hears*
and the enablement *program* (positioning source of truth, battlecards, launch-tied assets, training
cadence, adoption gates). This skill is the **asset-production layer**: given the positioning, it
writes the collateral itself — deal-stage specific, persona-customized, with talk tracks, timing, and
interaction points. When the ask is "build me the deck for next week's calls," it lives here. When the
ask is "define our messaging and enable the whole org on it," it lives in `product-marketing-gtm`.

---

## Before starting — gather context

**Check for product marketing context first.** If `.agents/product-marketing-context.md` exists
(or `.claude/product-marketing-context.md`), read it before asking questions. Use that context and
only ask for what is not already covered or is specific to this task.

Then gather (ask only what is missing):

1. **Value proposition & differentiators** — What do you sell, who is it for, what makes you different
   from the next best alternative, what outcomes can you prove?
2. **Sales motion** — Self-serve, inside sales, field sales, or hybrid? Average deal size and cycle
   length? Which personas are involved in the buying decision?
3. **Collateral needs** — Which specific assets, for which funnel stage, and who uses them
   (AE, SDR, SE, champion, prospect)?
4. **Current state** — What exists today, what is working, what do reps ask for most?

If the user gives only a partial request, ask the minimum needed to start (see Task-specific
questions below) rather than running the full intake.

---

## Core principles

1. **Sales uses what sales trusts.** Involve reps in creation; use their language, not marketing's.
   Test drafts with top performers first. A rep-rewritten draft means the draft was wrong.
2. **Situation-specific, not generic.** Tailor to persona, deal stage, and use case. A deck for a CTO
   differs from one for a VP of Sales; a post-meeting one-pager differs from a trade-show handout.
3. **Scannable over comprehensive.** Reps need the answer in 3 seconds, not 30. Bold headers, short
   bullets, visual hierarchy. If a rep cannot find the answer mid-call, the doc failed.
4. **Tie every claim to a business outcome.** Features mean nothing without the "so what." Replace
   "AI-powered analytics" with "cut reporting time by 80%."
5. **Never fabricate proof.** Metrics, quotes, logos, and customer names must come from the user.
   Where proof is unknown, insert an explicit placeholder (`[insert real metric — do not invent]`)
   and flag it in the delivery summary. Invented proof destroys rep trust and deal credibility.
6. **Show the math.** Any ROI figure must be reproducible from stated inputs with conservative
   assumptions. Executives discount inflated numbers.

---

## Modes

| Mode | Asset | Primary user | Deliverable |
|------|-------|--------------|-------------|
| A | Sales deck / pitch deck | AE, SE | Slide-by-slide outline: headline, body copy, speaker notes |
| B | One-pager / leave-behind | AE, champion | Full copy plus layout guidance (hierarchy, sections, fonts) |
| C | Objection handling doc | AE, SDR | Quick-reference table **and** detailed doc |
| D | ROI calculator / value model | AE, champion | Input fields, formulas, outputs, sample data |
| E | Demo script / talk track | AE, SE | Scene-by-scene with timing, talk track, interaction points |
| F | Case study brief (sales format) | AE, SDR | Tagged one-page proof record |
| G | Proposal template | AE | Section-by-section copy with customization notes |
| H | Sales playbook | Sales lead, enablement | Structured document with TOC and sections |
| I | Buyer persona card | AE, SDR, enablement | One-page card per persona |

---

## Step-by-step procedure

1. **Read product-marketing-context if present** (see Before starting).
2. **Classify the request** into one or more Modes (A–I). If the user asks for "sales materials"
   generically, propose the mode set matched to their stated stage and motion.
3. **Gap-check context.** Ask only the missing items from the intake list. Do not re-ask what the
   context file or the prompt already supplies.
4. **Select the framework** for the mode (below) and the persona/stage variant.
5. **Draft the asset** in the mode's output format. Insert explicit placeholders wherever real data
   (metrics, quotes, competitor names, prices) is not provided.
6. **Self-review against the anti-patterns** for that mode (see references) and against the core
   principles — especially scannability and outcome-tied claims.
7. **Deliver plus a customization note**: which fields must be edited per deal, and which placeholder
   must be filled with verified data before the asset is used live.
8. **Propose the rep-validation step**: name who should test the draft before org-wide rollout.

---

## Mode A — Sales deck / pitch deck

### 10–12 slide narrative framework

1. **Current World Problem** — the pain the buyer lives with today
2. **Cost of the Problem** — what inaction costs (time, money, risk)
3. **The Shift Happening** — the market or technology change creating urgency
4. **Your Approach** — how you solve it differently, and the point of view behind it
5. **Product Walkthrough** — 3–4 key workflows, not a feature tour
6. **Proof Points** — metrics, logos, analyst recognition
7. **Case Study** — one customer story told well
8. **Implementation / Timeline** — how they get from signature to live
9. **ROI / Value** — expected return and payback period, math shown
10. **Pricing Overview** — transparent, tiered if applicable
11. **Next Steps / CTA** — one clear action with a timeline

Arc: **Situation → Complication → Resolution** (slides 1–3, 2–3, 4–11). One idea per slide; design
for presenting, not reading; story arc, not feature tour.

### Persona emphasis

| Buyer | Emphasize | De-emphasize |
|-------|-----------|--------------|
| Technical | Architecture, security, integrations, API | ROI calculations, business metrics |
| Economic | ROI, payback period, total cost, risk | Technical details, implementation specifics |
| Champion | Internal selling points, quick wins, peer proof | Deep technical or financial detail |

Full slide-by-slide guidance, persona add/remove lists, and anti-patterns:
[references/deck-frameworks.md](references/deck-frameworks.md).

---

## Mode B — One-pagers / leave-behinds

Use for: post-meeting recap, champion internal selling, trade-show handout.

Structure: problem statement (one sentence) → solution → 3 differentiators → one proof point
(metric or quote) → CTA with a specific contact (never `info@`).

Design rules: literally one page (front, or front and back maximum); scannable in 30 seconds;
margins ≥ 0.75"; body text never below 9pt; deliver as PDF *and* an editable Google Slides /
PowerPoint version, because reps customize and prospects want clean PDFs.

Four full templates (product overview, use-case specific, post-meeting leave-behind, champion
enablement one-pager written in the champion's voice): 
[references/one-pager-templates.md](references/one-pager-templates.md).

---

## Mode C — Objection handling docs

Categories: Price, Timing, Competition, Authority, Status quo, Technical.

For each objection document five things: (1) the objection statement exactly as reps hear it,
(2) why they really say it, (3) the response approach (acknowledge → redirect), (4) a specific proof
point, (5) a follow-up question that keeps the conversation moving.

**Always produce both formats:**
- **Quick-reference table** for live calls — objection, one-line response, proof point. Must fit one
  screen / one printed page. This is the primary artifact; most reps only ever use this one.
- **Detailed doc** for prep and training — full context, talk tracks, role-play scenarios.

Full library with talk tracks for 15 common objections:
[references/objection-library.md](references/objection-library.md).

---

## Mode D — ROI calculators & value models

**Inputs** (current-state metrics the prospect provides): time on manual processes, current tool
costs, error/inefficiency rates, team size.
**Calculations** (your formula): time saved per period, cost reduction, revenue impact.
**Outputs** (what the prospect sees): annual ROI %, payback period in months, total 3-year value.

Value angle by persona: CTO/VP Eng → technical superiority and integration depth; VP Sales → revenue
impact and rep productivity; CFO → ROI, payback, financial predictability; end user → time saved and
friction eliminated.

Implementation options: spreadsheet (fastest, per-deal customizable — the default for inside sales),
web tool (polished, captures leads, worth it at high deal volume), slide-embedded (executive
presentations).

**Decision rule:** always default to the spreadsheet unless deal volume justifies a build. Never
publish an ROI figure without showing the inputs and formula behind it.

---

## Mode E — Demo scripts & talk tracks

Script structure: opening (2 min, agenda and goals) → discovery recap (3 min) → solution walkthrough
(15–20 min, 3–4 workflows mapped to their pain) → interaction points threaded throughout, not held to
the end → close (5 min, value summary and dated next step).

Call types: discovery call (30 min), first demo (30–45 min), technical deep-dive (45–60 min),
executive overview (20–30 min). Full scene-by-scene scripts for all four, plus interaction-point
guidance and a "can you show me X?" triage rule:
[references/demo-scripts.md](references/demo-scripts.md).

**Principles:** demo after discovery, not before; customize to their terminology and workflow; a demo
where the prospect does not talk is a demo that does not close.

---

## Mode F — Case study briefs (sales format)

Marketing case studies tell a story; sales case studies arm reps with fast-access proof. Keep them
short, outcome-focused, and tagged for retrieval.

Structure: customer profile (industry, size, buyer role) → challenge (2–3 sentences) → solution
(1–2 sentences) → 3 specific before/after metrics → one-sentence pull quote → tags (industry, use
case, company size, persona). Organize for instant retrieval by industry, use case, and company size.

For longform published customer stories, use `longform-content-production`.

---

## Mode G — Proposal templates

Structure: executive summary (1 page max) → proposed solution mapped to their requirements →
implementation plan → investment → next steps.

Customization: mirror their discovery language, reference stated pain points, include only relevant
case studies, name the stakeholders you have spoken with. Aim for 5–7 pages — over 10 and it goes
unread. Do not bury the price.

**Boundary:** this mode produces a *commercial proposal* (business case + pricing + next steps). The
moment the user needs enforceable legal terms, SOW deliverables-and-remedies language, or
jurisdiction-specific clauses, hand off to `contract-proposal-writing`.

---

## Mode H — Sales playbooks

Contents: buyer profile; qualification criteria (BANT, MEDDIC, or the user's framework); discovery
questions organized by topic; top-10 objections with responses; competitive positioning per
competitor; demo flow per persona; email templates; mutual action plan guidance.

Build one when: a new product launches, a new market segment opens, or new-hire ramp must shorten.

**Keeping it living:** review quarterly, pull input from top reps, remove anything outdated, and
assign a named owner — an unowned playbook rots.

**Boundary:** this mode *lists* the email templates a rep needs and where they apply. Writing or
optimizing the actual cold-outreach copy is `cold-email-outbound`.

---

## Mode I — Buyer persona cards

Fields: role/title and reporting structure, goals, daily pains, top 3–5 objections for this role,
evaluation criteria, buying process and influence map, and the one messaging angle that resonates.

Persona types: economic buyer, technical buyer, end user, champion, and blocker (understand the
blocker's concern to neutralize it — do not omit them).

**Boundary:** a persona card here is a *sales-facing quick reference for running a deal*. For an
evidence-backed psychographic ICP profile built from real research, use `icp-profiling` and feed its
output into these cards.

---

## Conflict resolutions — explicit decision rules

These resolve tensions found inside the source material and against sibling skills.

**R1 — Deck length: 10–12 vs. 15–20 slides.** `product-marketing-gtm` Mode F specifies 15–20 slides;
this skill specifies 10–12. *Resolution:* **10–12 for a deal-stage narrative deck** (first call,
executive overview, follow-up) — the arc in Mode A governs. **15–20 is acceptable only for a full
company/launch deck** used in PMM-led GTM programs. When asked for "the sales deck" without context,
default to 10–12 and state the assumption; escalate to PMM if the deck is launch-tied.

**R2 — Discovery inside the demo, or before it?** The source asserts "demo after discovery, not
before," yet its own demo script opens with a discovery recap and its evals expect discovery
questions inside a 30-minute demo. *Resolution:* **default to two separate calls** (discovery 30 min,
then a customized demo). **If the user states one call only**, use the combined variant: compress to
a 5-minute discovery block at the top of the demo, then show only the 2–3 workflows tied to what was
just learned — never run a canned feature tour. Ask which motion applies rather than guessing.

**R3 — Rep language vs. polished brand language.** *Resolution:* rep language wins for anything sent
or spoken live (decks, one-pagers, talk tracks, objection docs); brand polish applies only to
typography and layout. Core principle 1 overrides style preference. If brand insists on polished
copy, produce two variants and let the field choose.

**R4 — Objection doc format: table or detailed doc?** *Resolution:* always deliver the quick-reference
table, and add the detailed doc only when the user is building training or onboarding. The table is
the primary artifact; a detailed-only deliverable fails the "3 seconds" test.

**R5 — Sales case study vs. marketing case study.** *Resolution:* sales format is one page, tagged,
3 before/after metrics, built for retrieval mid-call. If the request is a published web story,
narrative arc, or SEO-targeted content, it belongs to `longform-content-production` or
`page-copywriting`.

**R6 — ROI calculator claims.** *Resolution:* every number must trace to a stated input and a stated
formula; use conservative assumptions; label benchmark-sourced figures as benchmarks, not promises.
Where inputs are unknown, ship the calculator with clearly marked sample data, not invented results.

**R7 — Competitive content.** *Resolution:* this skill writes *how a rep handles a competitor
objection live* (objection doc, playbook competitive positioning, battlecard-adjacent talk tracks).
It does not produce published comparison pages (`comparison-page-seo`) or the canonical competitor
battlecard itself (`product-marketing-gtm`). Quote competitor capabilities only when the user
confirms them; otherwise flag for verification.

**R8 — Email templates inside a playbook.** *Resolution:* the playbook owns the inventory and the
"which template when" map; the copy itself is written and tuned by `cold-email-outbound`.

---

## Output format

Match the deliverable to the mode (see Modes table). Every deliverable ends with:

1. **Customization note** — which fields must be edited per deal.
2. **Placeholder list** — every spot needing verified real data before live use, called out so nothing
   invented slips through.
3. **Validation step** — which rep or top performer should test the draft, and what to ask them.

---

## Task-specific questions

If context is missing, ask the fewest questions needed to start:

1. What collateral do you need? (deck, one-pager, objection doc, etc.)
2. Who will use it? (AE, SDR, SE, champion, prospect)
3. What sales stage is it for? (prospecting, discovery, demo, negotiation, close)
4. Who is the target persona? (title, seniority, department)
5. What are the top 3 objections you hear most?

---

## Confidence & unverified claims

**High confidence** (internally coherent, operationally executable, not contradicted by siblings):
the mode set, per-mode frameworks and structures, output formats, persona emphasis tables, and the
boundary rules in R1–R8. These are validated practitioner conventions preserved from the source
skill rather than reinvented.

**Medium confidence:**
- Slide counts (10–12 / 15–20) and section timings are heuristics, not measured optima. They are
  internally consistent and defensible, but no data supports them over a nearby value. Treat them as
  defaults to adapt, not laws.
- The "reps need information in 3 seconds" / "30-second one-pager scan" figures are memorable
  conventions, not measured benchmarks. The direction (minimize, prioritize, hierarchy) is sound; the
  specific numbers are not verified.
- Qualification framework choice (BANT vs. MEDDIC) is presented as a user selection, correctly — no
  claim is made that either is superior.

**Low confidence / unverified — flagged, not asserted:**
- The "validation gate: sales uses assets in 80%+ of opportunities" figure originates in
  `product-marketing-gtm`, not here. It is referenced as a convention only; this skill does not
  claim it is a proven benchmark.
- All proof content (metrics, quotes, logos, case study results, competitor capability claims) is
  treated as user-supplied. Nothing in this skill asserts a factual claim about any real company,
  product, or market statistic. Any concrete metric in a generated asset is a placeholder until the
  user verifies it.
- Implementation-option guidance for ROI calculators (spreadsheet vs. web tool) reflects typical
  practice, not a tested decision rule. R6's "default to spreadsheet" is a conservative default, not
  an optimum.

**No external factual claims are made by this skill**, so no external verification is required.

---

## Related skills

- `product-marketing-gtm` — positioning, ICP, battlecards, launch planning, enablement program
- `comparison-page-seo` — public competitor comparison and alternative pages
- `cold-email-outbound` — cold outreach emails, sequences, reply handling
- `contract-proposal-writing` — contracts, SOWs, MSAs, NDAs, DPAs
- `page-copywriting` — marketing website copy
- `lead-magnet-creation` — gated top-of-funnel content
- `icp-profiling` — research-backed psychographic ICP profiles
- `revops-analysis` — pipeline, forecasting, scoring, routing
- `offer-design-pricing` — pricing and packaging decisions
- `human-tone-response` — human-sounding conversational replies
