---
name: presales-rfp
description: >-
  Pre-sales engineering for live opportunities: score RFP/RFI/bid requirements for
  coverage and produce a bid/no-bid recommendation, build competitive feature
  comparison matrices with differentiators and vulnerabilities, and plan or score a
  proof-of-concept (POC) or technical demo. Use when the user says "RFP response",
  "bid response", "proposal response", "RFI", "bid or no-bid", "requirement coverage",
  "compliance matrix", "competitor comparison", "feature matrix", "battlecard",
  "competitive positioning", "POC plan", "POC scorecard", "go/no-go", "sales demo prep",
  "demo script", "technical proposal", or "win/loss analysis" for a specific deal.
  Also use when the user drops an RFP/RFI document, a vendor questionnaire, a POC scope,
  or a competitor feature list and expects a scored, decision-ready artifact.
version: 1.0.0
metadata:
  source_member: sales-engineer
  consolidation: merged from /root/.claude/skills/sales-engineer/
  tools: 3 Python scripts
  references: 3 knowledge bases
  assets: 7 files (3 templates, 4 data/expected-output fixtures)
---

# Pre-Sales & RFP Response

Everything in this skill is deal-scoped: it assumes a named opportunity with a buyer, a
deadline, and a decision. It is not market-level strategy work.

## Modes

Three tool-driven modes, plus a proposal mode that assembles their output. The five-phase
workflow and all three tools are credited to the source member `sales-engineer`.

| Mode | Tool | Reference | Output |
|------|------|-----------|--------|
| **A. RFP / Bid qualification** | `scripts/rfp_response_analyzer.py` | `references/rfp-response-guide.md` | Coverage score, category breakdown, gap analysis, risk assessment, effort estimate, bid/no-bid |
| **B. Competitive positioning** | `scripts/competitive_matrix_builder.py` | `references/competitive-positioning-framework.md` | Weighted comparison matrix, differentiators, vulnerabilities, win themes |
| **C. POC / evaluation planning** | `scripts/poc_planner.py` | `references/poc-best-practices.md` | Phased timeline, resource allocation, success criteria, evaluation scorecard, risk register, go/no-go framework |
| **D. Proposal & demo assembly** | templates only | — | `assets/technical_proposal_template.md`, `assets/demo_script_template.md`, `assets/poc_scorecard_template.md` |

The member's original sequence (Discovery → Solution Design → Demo → POC → Proposal) is
preserved as the step-by-step procedure below.

## When to use

- Responding to an RFP, RFI, RFP-Q, vendor questionnaire, security questionnaire, or any
  formal bid where requirements are enumerable and scored.
- Deciding whether to bid at all — the analyzer exists to kill bad deals early, not to
  inflate good ones.
- Comparing your product against named competitors for a specific opportunity, and turning
  that comparison into differentiators, vulnerabilities, and win themes.
- Planning, running, or scoring a POC, pilot, proof of value, or technical evaluation,
  including the go/no-go decision at the end.
- Building a demo script or technical proposal tied to a specific opportunity's must-haves.

## When NOT to use

- **Cold outreach and prospecting.** No live RFP, no enumerable requirements? That is
  `cold-email-outbound` — this skill has nothing to score.
- **Reusable sales enablement collateral** — pitch decks, one-pagers, leave-behinds,
  generic talk tracks, playbooks, persona cards. That is `sales-collateral`, which is
  audience-level, not deal-level. Exception: a deal-specific demo script or proposal built
  from this skill's templates *is* here.
- **Market-level competitive intelligence and battlecards as standing assets.** Use
  `competitive-intelligence` / `product-marketing-gtm` for the durable battlecard. This
  skill only consumes that intelligence for one deal.
- **Revenue and pipeline analytics** — win rates, forecast accuracy, deal-stage
  conversion, cohort analysis across many deals. That is `revops-analysis`. This skill
  produces the per-deal data that revops later aggregates; it does not do the aggregation.
- **GTM planning, positioning, ICP, pricing/packaging.** That is `product-marketing-gtm`.
- **Writing or editing long-form marketing content** — articles, guides, pillar pages,
  case studies for publication. That is `longform-content-production`; polish-only is
  `copy-editing`; new web page copy is `page-copywriting`. A technical proposal is an
  internal sales document, not published content, so it stays here.
- **Contract redlining, MSA/SOW negotiation, or legal terms.** That is
  `contract-proposal-writing`. This skill produces the *technical* proposal that the
  commercial one attaches to.
- **No requirements artifact exists yet.** If the user has only a company name and a
  vibe, run customer-research or discovery work first; this skill's inputs are structured.

## Conflict resolutions (explicit decision rules)

These are ordered. Evaluate top-down; the first rule that matches wins.

**R1 — Deal-scoped vs. audience-scoped.**
If the request names a specific opportunity, buyer, and deadline → **here**. If it names a
buyer persona, segment, or "our reps generally" → `sales-collateral` or
`product-marketing-gtm`.

**R2 — Analysis vs. prose.**
If the user needs a *score, a matrix, or a decision* → here (run a script). If the user
needs *paragraphs of copy* → the copy skills. Say "score the RFP" and "write the response
narrative" as separate steps; do not blur them.

**R3 — Demo script ownership.**
Deal-specific demo script built from this opportunity's must-haves → **here**. Generic
demo script or talk track for the whole sales team → `sales-collateral`.

**R4 — Competitive work, one-off vs. standing.**
One-off comparison for a live deal → **here**. Maintained battlecard the whole org reuses
→ `competitive-intelligence` / `product-marketing-gtm`. Feed this skill's output back into
those so the standing asset improves.

**R5 — Win/loss.**
Post-decision analysis *of the evaluation itself* (why the POC scored the way it did,
which competitor feature beat us) → **here**, then hand the finding to revops and
competitive-intelligence. Win/loss *program metrics across the book* → `revops-analysis`.

**R6 — Per-deal ROI math.**
A ROI calculator sized for one specific deal's numbers → **here** as proposal support
(kept simple, sourced). A reusable ROI calculator template for the whole team →
`sales-collateral`.

**R7 — Proposal: technical vs. commercial.**
Technical solution, architecture, implementation plan, effort → **here**. Pricing,
contract terms, legal → `contract-proposal-writing`. Deliver the technical proposal first;
it is the input the commercial one prices.

## Step-by-step procedure

All commands assume the working directory is the skill root. Every script was verified to
run clean (exit 0) against the checked-in sample data on 2026-09-21.

### Phase 1 — Discovery & RFP qualification

```bash
python3 scripts/rfp_response_analyzer.py assets/sample_rfp_data.json --format json > phase1_rfp.json
python3 scripts/rfp_response_analyzer.py assets/sample_rfp_data.json            # human-readable
```

Gate to Phase 2 — **both** must hold:
- `bid_recommendation.decision` is `BID` or `CONDITIONAL BID` (not `NO-BID`)
- `coverage_summary.must_have_gaps <= 3`

```bash
python3 -c "import json; r=json.load(open('phase1_rfp.json')); print('PROCEED' if r['bid_recommendation']['decision']!='NO-BID' and r['coverage_summary']['must_have_gaps']<=3 else 'STOP')"
```

If the gate fails, do not proceed. Report the gaps and the no-bid rationale instead — a
clean no-bid is a correct outcome, not a failure.

Bid/no-bid thresholds, as implemented by the tool (strings verbatim):
- **`BID`** — coverage > 70% AND must-have gaps ≤ 3
- **`CONDITIONAL BID`** — coverage 50–70% OR must-have gaps 2–3
- **`NO-BID`** — coverage < 50% OR must-have gaps > 3

Two strategic overrides the tool applies after that: a `CONDITIONAL BID` on a
`high` strategic-value deal is escalated rather than downgraded, while a
`CONDITIONAL BID` on a `low` strategic-value deal is flipped to `NO-BID`. Read
`bid_recommendation.decision` and `bid_recommendation.reasons` as the source of truth and
quote them rather than recomputing.

Coverage categories: Full 100%, Partial 50%, Planned 25%, Gap 0%. Priority weights:
must-have 3×, should-have 2×, nice-to-have 1×.

### Phase 2 — Solution design & competitive positioning

```bash
python3 scripts/competitive_matrix_builder.py assets/sample_competitive_data.json --format json > phase2_competitive.json
```

Gate to Phase 3 — at least one entry in `differentiators` must exist. If `differentiators`
is empty, there is no technical reason to win on merit: escalate to product marketing
before spending demo effort.

Do **not** treat `differentiators` as per-priority. The tool reports them globally. If you
need "one differentiator per customer priority", cross-reference `differentiators` against
`phase1_rfp.json` `requirements_detail` yourself and say plainly when a priority has no
differentiator — that absence is the finding.

### Phase 3 — Demo preparation

Use `assets/demo_script_template.md`. Coverage gate before delivery — every must-have
requirement must be covered:

```bash
python3 -c "import json; r=json.load(open('phase1_rfp.json')); print([x['id'] for x in r['requirements_detail'] if x['priority']=='must-have' and x['coverage_status'] in ('gap','planned')])"
```

An empty list means the demo is safe to deliver. Any id printed is a must-have you cannot
show — either remove it from the demo's claims or escalate.

### Phase 4 — POC & evaluation

```bash
python3 scripts/poc_planner.py assets/sample_poc_data.json --format json > phase4_poc.json
```

Default phases as generated: Week 1 Setup · Weeks 2–3 Core Testing · Week 4 Advanced
Testing · Week 5 Evaluation. The sample run yields 5 weeks total, 231 hours (SE 125,
engineering 66, customer 40) at `medium` complexity.

POC pass/fail uses the scorecard's **5-point weighted scale**, not a percentage:
- **Go** — overall ≥ 3.5, 100% of must-have success criteria pass, champion and
  decision-maker both positive, no unresolved critical blockers
- **Conditional** — 3.0–3.5, or 80–99% of must-haves with a mitigation plan, or 1–2
  blockers with a clear resolution path
- **No-Go** — < 3.0, < 80% of must-have criteria, decision-maker negative, or more than 2
  unresolved critical blockers

Read `go_no_go_framework.decision_criteria` and
`go_no_go_framework.recommendation_logic` from the JSON rather than re-deriving the rule.

### Phase 5 — Proposal & closing

Assemble with `assets/technical_proposal_template.md`, carrying forward: coverage summary
and category scores from Phase 1; differentiators, vulnerabilities, and win themes from
Phase 2; POC results, effort estimate, and risk register from Phase 4. Then hand the
technical proposal to whoever owns commercial terms.

Post-decision, run the win/loss review from `references/competitive-positioning-framework.md`
and feed the result back to competitive-intelligence (rule R5).

## Output format

Every mode returns either human-readable text (default) or machine-readable JSON
(`--format json`). Prefer JSON to a file, then quote from it, so that every number in your
prose traces to a script output rather than to recollection.

Key output shapes, verified against the sample data:

**rfp_response_analyzer.py** — `rfp_info`, `coverage_summary` (`overall_coverage_percentage`,
`total_requirements`, `full`/`partial`/`planned`/`gap`, `must_have_gaps`), `category_scores`
(per category: coverage percentage, counts, `effort_hours`), `bid_recommendation`
(`decision`, `confidence`, `reasons`), `gap_analysis` (per gap: `id`, `requirement`,
`severity`, `effort_hours`, `mitigation`), `risk_assessment`, `effort_estimate`
(`total_hours`, `gap_closure_hours`, `full_coverage_hours`), `requirements_detail` (one row
per requirement: `id`, `requirement`, `category`, `priority`, `coverage_status`,
`coverage_score`, `effort_hours`, `notes`, `mitigation`).

**competitive_matrix_builder.py** — `analysis_info`, `competitive_scores` (per product:
`weighted_score`, `unweighted_score`, `weighted_total`, `max_weighted`), `category_breakdown`,
`comparison_matrix` (per feature: `scores`, `leaders`, `our_score`, `we_lead`, `we_trail`),
`differentiators`, `vulnerabilities`, `win_themes`.

**poc_planner.py** — `poc_info`, `timeline` (per phase: `start_week`, `end_week`,
`duration_weeks`, `activities`), `resource_allocation` (`total_duration_weeks`, `totals`,
`phase_breakdown`, `additional_resources`), `success_criteria`, `evaluation_scorecard`
(`scoring_scale`, `categories`, `pass_threshold` 3.5, `strong_pass_threshold` 4.0),
`risk_register`, `go_no_go_framework`, `stakeholder_plan`.

Input schemas: `assets/sample_rfp_data.json`, `assets/sample_competitive_data.json`,
`assets/sample_poc_data.json`. `assets/expected_output.json` is the regression fixture for
the analyzer — it matches current output field-for-field; if you change the script, keep
them in sync.

## Confidence & unverified claims

**This is the most important section.** An RFP response is a document the buyer may treat
as a contractual representation. Inventing a capability, a date, or a certification is a
defect with legal exposure, not a wording problem. The scripts cannot enforce this — they
carry **no date, owner, or certification validation whatsoever** — so the discipline is
procedural.

Absolute rules:

- **Never invent a capability.** Every `coverage_status` must come from a source you can
  name: product documentation, a verified demo, an engineering confirmation, or an
  authoritative internal record. If you cannot name the source, the status is not `full`.
  Downgrade it. Never upgrade a status to make the score look better — the score exists to
  surface weakness, and a manufactured score destroys the whole point of the gate.
- **Never invent a date.** Dates come from the RFP document or from a confirmed internal
  commitment. If a due date, go-live date, or roadmap date is not stated in the source,
  write *"date not stated in the RFP — confirm with the buyer"* rather than estimating one.
  An estimated date stated as fact in a proposal is a fabrication.
- **Never invent a compliance certification.** Assert a certification **only** when you can
  state the certification name, the issuing body, and the validity period, sourced from
  whoever owns compliance. Absent all three, the honest answer is *"not currently certified
  for X"* plus a route to the compliance owner for confirmation. "We are HIPAA/SOC2/ISO27001
  certified" is the single highest-risk sentence in any proposal — if it is not sourced, it
  does not get written.
- **A `planned` status is a disclosure obligation, not a strength.** It scores 25% precisely
  because it does not exist yet. Every `planned` item you repeat to the buyer must be
  labelled as roadmap, and must carry the source of the roadmap claim or the internal owner
  who confirmed it. If neither is available, treat it as a gap for disclosure purposes.
- **Mitigation text must not imply capability.** A workaround must read as a workaround.
  "Non-standard CDC sources require a configuration guide" is honest; "we support all CDC
  sources" is a fabrication of the same fact.
- **Effort hours are internal estimates, not commitments.** `effort_estimate` and
  `category_scores[].effort_hours` come from rate assumptions in the input data. Quote them
  as estimates with the basis stated, never as a fixed-price promise.
- **Competitor scoring needs provenance.** Score competitors from evidence — public docs,
  analyst reports, recorded demos, win/loss notes — and record which. Unverified competitor
  claims in a battlecard become unforced legal and credibility risks. Where evidence is
  thin, score conservatively and mark it low-confidence rather than guessing.

Confidence labelling — tag every substantive claim you surface as one of:

- **High** — sourced from the RFP document itself, or from a named authoritative internal
  record (compliance, engineering, certified demo).
- **Medium** — corroborated but not authored by the authority (e.g. product marketing
  description, documented roadmap).
- **Low** — inference, single-source, or best estimate. Must be labelled as such and never
  presented in a way the buyer could read as verified.

State confidence the same way the tool does: `bid_recommendation.confidence` is reported as
`high`/`medium`/`low` with `reasons` attached — mirror that pattern in your own prose so a
reader always knows the basis. When in doubt, default to the lower label.

If the honest answer is that you do not know: say so, name who would know, and stop. A
flagged unknown is a recoverable finding; a fabricated certainty is not.

## Inventory

**Scripts** (3) — `scripts/rfp_response_analyzer.py`,
`scripts/competitive_matrix_builder.py`, `scripts/poc_planner.py`. Each takes a JSON
input file and `--format {json,text}`.

**References** (3) — `references/rfp-response-guide.md` (response best practices, bid/no-bid
matrix, compliance matrix structure, common pitfalls including the "wired RFP"),
`references/competitive-positioning-framework.md` (intelligence gathering, differentiator
and vulnerability methods, objection handling, battlecards, win/loss),
`references/poc-best-practices.md` (qualification, scope, success criteria, weighted
scorecard, seven failure modes, required artifacts).

**Assets** (7) — `assets/technical_proposal_template.md`, `assets/demo_script_template.md`,
`assets/poc_scorecard_template.md`, `assets/sample_rfp_data.json`,
`assets/sample_competitive_data.json`, `assets/sample_poc_data.json`,
`assets/expected_output.json`.

**Adjacent skills** — `product-marketing-gtm` and `competitive-intelligence` for durable
positioning and battlecards; `sales-collateral` for enablement assets; `cold-email-outbound`
for prospecting; `revops-analysis` for pipeline metrics; `contract-proposal-writing` for
commercial terms; `copy-editing` / `page-copywriting` / `longform-content-production` for
prose work.

Handoffs that have **no target skill installed here**: post-sale POC handoff to Customer
Success, and executive escalation for strategic deals. Perform those as a written handoff
to the human owner instead of pointing at a skill directory that does not exist.

---

*Consolidated from member skill `sales-engineer`.*

## Corrections applied during consolidation

The member's original SKILL.md drifted from the tools it documents. These were fixed in this
copy only; the member skill under `/root/.claude/skills/` is untouched.

1. **Phase 3 gate key was wrong.** The member read `rfp['must_have_requirements']` with a
   `coverage` field. Neither exists. The real key is `requirements_detail`, and the field is
   `coverage_status` (values `full`/`partial`/`planned`/`gap`). The command above uses the
   real key.
2. **Sample-data paths were wrong.** The member's Phase 2 and Phase 4 examples invoked
   `competitive_data.json` and `poc_data.json`, which do not exist. The checked-in fixtures
   are `assets/sample_competitive_data.json` and `assets/sample_poc_data.json`.
3. **Phase 4 scoring scale contradicted the tool.** The member gated POC conversion on
   "scorecard score > 60%". The `poc_planner.py` scorecard is a 5-point weighted scale with
   `pass_threshold` 3.5 (i.e. 70%) and `strong_pass_threshold` 4.0. The procedure above uses
   the tool's real scale and its 3.0 / 3.5 / no-go bands.
4. **Decision strings were mangled.** The tool emits `BID`, `CONDITIONAL BID`, and `NO-BID`.
   Underscored variants would silently break any script parsing the gate.
5. **Phase 2 gate overstated.** The member required "one strong differentiator per customer
   priority"; the tool emits differentiators globally, not per-priority. The gate is now the
   honest one (at least one differentiator exists), with the per-priority cross-reference as
   an explicit manual step that must report absences rather than assume coverage.
6. **Stale integration paths removed.** The member pointed at `../../marketing-skill/`,
   `../../product-team/`, `../../c-level-advisor/`, and `../customer-success-manager/`. None
   of these exist as installed skills here. They are replaced by real sibling names, and the
   two handoffs with no installed target are stated as human handoffs rather than dead links.
