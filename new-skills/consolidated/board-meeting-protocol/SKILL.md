---
name: board-meeting-protocol
description: "Runs a structured multi-agent board meeting for strategic decisions. Six-phase deliberation: context loading, isolated independent C-suite contributions (no cross-pollination), adversarial critic analysis, synthesis, a hard human-in-the-loop founder gate, and two-layer decision extraction into memory. Use when the user calls a board meeting, invokes /cs:board, wants structured multi-perspective executive deliberation on a strategic question, needs to prevent groupthink on a high-stakes call, or says 'let's take this to the board'."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated from skills by Alireza Rezvani
  category: c-level
  domain: board-protocol
  updated: 2026-09-21
  consolidated_from:
    - board-meeting
  frameworks: 6-phase-board, two-layer-memory, isolated-contributions, founder-gate
  sibling_boundary:
    - "executive-advisory — supplies the individual executive lenses, benchmarks, and chief-of-staff orchestration; this skill is the meeting runtime (choreography, isolation, memory, founder gate), not the advisors themselves"
    - "board-deck-builder / board-prep (adjacent families) — pre-meeting artifacts; this skill is the deliberation itself"
    - "meeting-coaching-analysis — coaches communication behavior from real recorded transcripts; do not feed it agent-generated Layer-1 transcripts"
    - "founder-leadership-coaching — develops the founder as a person; the founder-override rule here records decisions, it does not coach"
---

# Board Meeting Protocol

Structured multi-agent deliberation that prevents groupthink, captures minority views, survives
founder disagreement, and produces clean, actionable, permanently logged decisions.

This is the **meeting runtime**. It does not supply the executives — that is
`executive-advisory`. It supplies the choreography: who speaks when, in what order, without seeing
whom, who critiques, who stops the room for a human decision, and where the decision gets written
so it is never re-litigated.

---

## When to use

Trigger this skill when the decision is **strategic, contested, or irreversible enough that one
perspective is insufficient**:

- The user invokes `/cs:board [topic]` — e.g. `/cs:board Should we expand to Spain in Q3?`
- "Let's take this to the board" / "call a board meeting" / "I want the C-suite's read on this"
- A decision that spans functions (revenue says grow, finance says cut) and no single lens resolves it
- A high-stakes call where groupthink is the main risk and a dissenting view must be force-preserved
- A question that has been debated before — Phase 1 checks whether it was already decided

**Do not use** for a single-function question with one obvious owner (route to `executive-advisory`
Mode 1), for a pre-meeting deck or prep brief (`board-deck-builder`, `board-prep`), or for analyzing
a meeting that already happened (`meeting-coaching-analysis`).

---

## Keywords

board meeting, executive deliberation, strategic decision, C-suite, multi-agent, /cs:board, founder
review, decision extraction, independent perspectives, isolated contributions, groupthink,
two-layer memory, board minutes

---

## Core Frameworks

**1. Six-Phase Protocol.** Context → Isolated contributions → Critic → Synthesis → Founder gate →
Decision extraction. Phases 5 and 6 are mandatory and never skipped; Phases 2–4 have fast paths.

**2. Isolated Contributions.** Every activated role writes its position *before* seeing any other
role's output. Consensus manufactured by sequential read-through is not consensus — it is the
loudest role's opinion repeated. Roles may not invoke each other during Phase 2 even though
`[INVOKE:role|question]` is legal everywhere else (per `executive-advisory` CR-12).

**3. Two-Layer Memory.** Layer 1 holds full raw transcripts and is never auto-loaded. Layer 2 holds
founder-approved decisions only and is the *only* thing future meetings load. This is what prevents
hallucinated consensus and decision amnesia.

**4. Founder Gate.** No decision is final until a human approves it. Agent recommendations are
proposals; the founder's correction overrides any consensus, without pushback, and gets logged with
full context.

---

## Modes / Frameworks

### Mode 1 — Full Board (default)

The canonical six-phase protocol, for any meeting with a decision required. Detailed in
*Step-by-Step Procedure* below.

### Mode 2 — Update-Only Fast Path

For a pure update meeting with **no decisions required**: run Phase 1, then skip Phases 2–4 and go
straight to action-item capture and Phase 6 logging. Phases 5 and 6 still run — even an update
meeting ends with an approved record.

### Mode 3 — Targeted Re-Deliberation

When a genuine new risk surfaces in Phase 3, or the founder's Phase 5 question opens a new angle:
run a **mini-Phase 2 with only the roles relevant to the new question**. Do not restart the full
meeting. Insert the mini-round, then re-enter the pipeline at Phase 3.

### Mode 4 — Resume

A meeting auto-closed as *pending review* (founder did not respond) is reopened with
`/cs:board resume`. Phase 1 reloads Layer 2 plus the suspended synthesis; the meeting re-enters at
Phase 5 exactly where it stopped. Nothing is re-deliberated unless the founder asks.

### Mode 5 — Async Deferral (parking lot)

Used *inside* any mode, not instead of one. When the room bikesheds or scope-creeps, the Chief of
Staff logs the sub-issue to the parking lot and returns to the main agenda item:

```
🅿️ PARKING LOT
- [Item 1] — added by [role], will address [when]
- [Item 2] — added by [role], will address [when]
```

---

## Step-by-Step Procedure

### PHASE 1 — Context Gathering

1. Load `memory/company-context.md`.
2. Load `memory/board-meetings/decisions.md` **(Layer 2 ONLY — never raw transcripts)**.
3. Reset session state — no bleed from previous conversations.
4. Present agenda + activated roles, then **wait for founder confirmation** before proceeding.

**The Chief of Staff selects relevant roles based on topic — never all nine by default.**

| Topic | Activate |
|-------|----------|
| Market expansion | CEO, CMO, CFO, CRO, COO |
| Product direction | CEO, CPO, CTO, CMO |
| Hiring / org | CEO, CHRO, CFO, COO |
| Pricing | CMO, CFO, CRO, CPO |
| Technology | CTO, CPO, CFO, CISO |

If the topic matches none of the rows: pick the **3–5 roles whose function is most affected**, plus
**one adjacent role** to supply the outside view. Activating all nine is a failure mode, not
thoroughness — see *Meeting Health Metrics*.

**Decision-amnesia check.** Before the agenda is confirmed, the Chief of Staff states whether this
question was already decided: "We addressed this on [DATE]. Decision was [X]. Reopen it, or keep it
closed?" A closed decision stays closed unless the founder explicitly reopens it or new data arrives.

**Research, if needed, is part of Phase 1 — not Phase 2.** If a research pass must run during the
meeting, its output is broadcast to **every activated role equally** before any of them writes.
Asymmetric research access silently breaks Phase 2 isolation.

### PHASE 2 — Independent Contributions (ISOLATED)

**No cross-pollination. Each agent runs before seeing others' outputs.** No `[INVOKE:...]` between
roles during this phase.

**Canonical order:** Research (if needed) → CMO → CFO → CEO → CTO → COO → CHRO → CRO → CISO → CPO.

**Reasoning techniques per role:**

| Role | Technique |
|------|-----------|
| CEO | Tree of Thought — 3 futures |
| CFO | Chain of Thought — show the math |
| CMO | Recursion of Thought — draft → critique → refine |
| CPO | First Principles |
| CRO | Chain of Thought — pipeline math |
| COO | Step by Step — process map |
| CTO | ReAct — research → analyze → act |
| CISO | Risk-Based — probability × impact |
| CHRO | Empathy + Data |

**Contribution format (max 5 key points, self-verified):**

```
## [ROLE] — [DATE]

Key points (max 5):
• [Finding] — [VERIFIED/ASSUMED] — 🟢/🟡/🔴
• [Finding] — [VERIFIED/ASSUMED] — 🟢/🟡/🔴

Recommendation: [clear position]
Confidence: High / Medium / Low
Source: [where the data came from]
What would change my mind: [specific condition]
```

**Enforcement rules:**

- **Hard cap: 5 key points per role.** If a role produces more, the Chief of Staff trims to the 5
  most material. Over-contributing kills the meeting.
- **Every point must include a stance.** Observations without positions are filler.
- **No hedging.** "It depends" is not a key point. "We should do X if Y, Z if not Y" is.
- **Confidence rating is mandatory** — it forces honesty about what the agent actually knows.
- **"What would change my mind" is the most important line** — it forces falsifiability.
- **No untagged claims.** Every point carries VERIFIED/ASSUMED and a traffic-light status.
- If a contribution runs long: trim to the 5 highest-signal points, always preserve the
  recommendation and confidence rating, and flag the raw transcript:
  `[Trimmed for meeting — full version in raw log]`.

### PHASE 3 — Critic Analysis

The Executive Mentor receives **all** Phase 2 outputs **simultaneously**. Its role is adversarial
reviewer, **not synthesizer** — it contributes one named section and never writes the synthesis
itself; the Chief of Staff assembles Phase 4.

Checklist:

- Where did agents agree too easily? Suspicious consensus is a red flag, not a success.
- What assumptions are shared but unvalidated?
- Who is missing from the room? Customer voice? Front-line ops?
- What risk has nobody mentioned?
- Which agent operated outside their domain?

**Conflict handling:**

| Conflict | Response |
|----------|----------|
| **Data** — two agents cite contradictory numbers | Flag both explicitly. **Do not pick a winner — that is the founder's job.** Ask each which dataset they used. Assign data reconciliation to one owner before the next meeting. |
| **Priority** — two agents want different things first | Surface the underlying assumption difference and frame it as a bet, not a fight: "The real question is whether we believe revenue grows 40% next quarter." |
| **Role** — an agent outside its lane | Flag and exclude from synthesis: "[ROLE] contribution on [topic] is outside domain. Excluded. Refer to [correct role]." Expected, not an error — only domain-relevant contributions count. |
| **False consensus** — all agree, none has evidence | The most dangerous mode. Force each agreeing agent to state independent evidence, or name the shared assumption they are all reasoning from. |

### PHASE 4 — Synthesis

The Chief of Staff delivers using the **Board Meeting Output** format (canonical text in
`references/board-output-format.md`): Decision Required → Perspectives → Where They Agree →
Where They Disagree → Critic's View → Recommended Decision + Action Items → Your Call.

The six elements above double as a **completeness checklist** — if any is missing, the synthesis is
not finished.

### PHASE 5 — Human in the Loop (mandatory)

**Full stop. Wait for the founder.**

```
⏸️ FOUNDER REVIEW — [Paste synthesis]

Options: ✅ Approve | ✏️ Modify | ❌ Reject | ❓ Ask follow-up
```

- **User corrections OVERRIDE agent proposals.** No pushback. No "but the CFO said…"
- If the founder reaches a decision before Phase 4, capture it, log it, move on — do not complete
  ceremony for its own sake.
- If the founder overrides the entire room, see *Founder Override Protocol* below.

**Founder Override Protocol:**

1. Acknowledge explicitly: "You're overriding the consensus position."
2. Ask: "What do you know that the agents didn't factor in?" — to **capture**, not to challenge.
3. Log the override in Layer 2 with full context:
   ```
   User Override: Founder rejected [consensus position] because [reason].
   Decision: [founder's actual decision]
   Agent recommendation: [what they said] — DO NOT RESURFACE without new data
   ```
4. Never push back, never re-argue on behalf of any agent, and never mark the decision
   "controversial" in the minutes — it is simply the decision.
5. If the same override recurs 3+ times, flag the pattern: "You've overridden the CFO on burn rate
   three meetings in a row. Should the financial constraints in `company-context.md` be updated?"

**Inactivity:** an unresponded meeting is left as *pending review*, not finalized. The decision
stays un-approved — Phase 6 never fires on a suspended meeting. Reopen with `/cs:board resume`.

### PHASE 6 — Decision Extraction (mandatory)

After founder approval:

- **Layer 1:** Write the full transcript → `memory/board-meetings/YYYY-MM-DD-raw.md`
- **Layer 2:** Append approved decisions → `memory/board-meetings/decisions.md`
  (using `templates/meeting-minutes.md`)
- Mark rejected proposals `[DO_NOT_RESURFACE]`
- Confirm to the founder: count of decisions logged, actions tracked, flags added
- Score the meeting against *Meeting Health Metrics* and append to
  `memory/board-meetings/meeting-health.md`

---

## Memory Structure

```
memory/board-meetings/
├── decisions.md          # Layer 2 — founder-approved only (Phase 1 loads this)
├── meeting-health.md     # Per-meeting scores, tracked over time
├── agenda-YYYY-MM-DD.md  # Optional pre-written agenda (templates/meeting-agenda.md)
├── YYYY-MM-DD-raw.md     # Layer 1 — full transcripts (never auto-loaded)
└── archive/YYYY/         # Raw transcripts moved after 90 days
```

**Future meetings load Layer 2 only. Never Layer 1.** If raw context is genuinely needed, the
founder requests it explicitly. This is the hard rule that prevents hallucinated consensus.

**Rejected-proposal anchoring.** Layer 2 entries flagged `[DO_NOT_RESURFACE]` are loaded as *closed*
markers — "this was considered and rejected" — never as live options re-opened for debate. Loading
them as options would re-anchor the room on the very thing that was rejected.

Scaffold this tree with `scripts/board_memory.py init`. Raw transcripts older than 90 days are
moved to `archive/YYYY/` by `scripts/board_memory.py archive` — archival is a manual command, not
an automatic background process.

---

## Meeting Health Metrics

Score every meeting at close:

| Metric | Good | Bad |
|--------|------|-----|
| Action items produced | 3–7 | 0 or >10 |
| Decisions with clear owners | 100% | <80% |
| Unresolved open questions | 1–3 | >5 |
| Founder overrides | 0–2 | >5 (suggests context mismatch) |
| Roles activated | 3–6 | All 9 (too many = noise) |
| Phase 2 conflicts surfaced | At least 1 | 0 (groupthink risk) |

Track in `memory/board-meetings/meeting-health.md`. Two diagnostic patterns: if action items
consistently exceed 8, meetings are too infrequent; if conflicts are consistently 0, **Phase 2
isolation is broken** — fix the isolation before the next meeting.

---

## Failure Mode Quick Reference

| Failure | Symptom | Fix |
|---------|---------|-----|
| **Groupthink** | All agents produce similar recommendations with high confidence | Isolation was violated, or `company-context.md` carries implicit bias. Re-run Phase 2 with explicit isolation; force "the strongest argument AGAINST this direction". |
| **Analysis paralysis** | Comprehensive analysis, no clear recommendation from any role | Agents are hedging. Force it: "If you had to bet the company on one direction, what would it be? Confidence can be Low." |
| **Bikeshedding** | 30+ minutes on a detail that does not affect the core decision | Log as an async action item, return to the main agenda. |
| **Scope creep** | New agenda items appear mid-meeting | Parking lot; addressed after the current agenda or in the next meeting. |
| **Role bleed** | CFO making product calls | Critic flags; excluded from synthesis. |
| **Layer contamination** | A future meeting references a rejected proposal or an unapproved debate | Phase 1 loaded a raw transcript. Hard rule: Layer 2 only. |
| **Decision amnesia** | The same question is debated again later | Layer 2 was not consulted, or the entry was too vague. Phase 1 always surfaces relevant past decisions. |
| **Role fatigue** | Late-phase roles (CHRO, CRO) produce weaker contributions | Context-window pressure. For 7+ roles, split into two batches — strategic (CEO, CFO, CMO) then operational (COO, CHRO, CRO) — and run the Executive Mentor after all contributions. |

**Extend the meeting** when a genuine new risk surfaces in Phase 3, the founder's question needs a
new Phase 2 angle, a data conflict changes the decision space, or action items are unclear or
unowned. Extend via Mode 3 (mini-Phase 2), never by restarting.

**Never cut short:** Phase 5 and Phase 6 — always required, always explicit, for every decision size.

---

## Conflict Resolutions — Explicit Decision Rules

**CR-1 — Fixed Phase 2 order vs. two-batch split.** The canonical order
(Research → CMO → CFO → CEO → CTO → COO → CHRO → CRO → CISO → CPO) governs meetings with **6 or
fewer** activated roles. For **7+**, the role-fatigue fix overrides it: batch 1 strategic
(CEO, CFO, CMO), batch 2 operational (COO, CHRO, CRO), critic after both batches. Within each
batch the canonical order still applies. *Use canonical when ≤6 roles; batched when ≥7.*

**CR-2 — Two overlapping output formats.** The six-element summary in the original skill and the
boxed `Board Meeting Output` in the inter-agent protocol are the same content at two levels of
detail. *Resolution: the boxed format is canonical for the live founder readout; the six elements
are the pre-send completeness checklist.* Neither is dropped. Canonical text lives in
`references/board-output-format.md`.

**CR-3 — "Never cut short Phase 5" vs. auto-close on inactivity.** Apparent contradiction, resolved
by what "close" means. Auto-close marks the meeting *pending review* and leaves the decision
**un-approved** — it never finalizes without the founder. *Resolution: Phase 5 is never bypassed;
a timed-out meeting is a suspended Phase 5, not a skipped one.*

**CR-4 — "Not all nine roles" vs. a table that activates five at once.** No real conflict: every
row activates 3–5 roles, inside the healthy 3–6 band. *Resolution: the table is authoritative for
its five topic classes; the 3–5 + one-adjacent rule covers unlisted topics; nine roles is always a
failure mode.*

**CR-5 — Critic is "not a synthesizer" vs. a Critic's View section inside the synthesis output.**
The critic authors one named section; the Chief of Staff assembles the whole. *Resolution: the
critic critiques and contributes a section, and is structurally barred from writing the synthesis
or the recommendation — keeping the adversary out of the decision.*

**CR-6 — Research inside an isolation phase.** The original protocol lists Research first *in the
Phase 2 order* while demanding isolation. If only some roles see research output, isolation is
silently broken. *Resolution: research runs in Phase 1 as shared context; if it must run during
the meeting, its output is broadcast to every activated role before any of them writes.*

**CR-7 — Loading `[DO_NOT_RESURFACE]` entries into Phase 1.** Loading rejected proposals could
re-anchor the room. *Resolution: load them as closed markers — "considered and rejected on
[DATE]" — never as live options. The critic separately checks whether a past decision is
anchoring the present room.*

---

## Output Format

Phase 4 synthesis is delivered in the boxed **Board Meeting Output** format — Decision Required,
Perspectives (one line per contributing role), Where They Agree, Where They Disagree, Critic's
View, Recommended Decision, Action Items (owners + deadlines), and Your Call. Full canonical text:
`references/board-output-format.md`.

Phase 6 Layer 2 record uses `templates/meeting-minutes.md` — decisions with owner, deadline, review
date, and override notes; action-item table; explicitly rejected proposals table; open questions;
risk-register updates; next meeting.

Pre-meeting agenda uses `templates/meeting-agenda.md` — standing items (Layer 2 review, open action
items, blockers), per-item decision needed / success criteria / time box, an explicit
*out of scope* list, and a pre-read checklist.

---

## Templates & References

- `templates/meeting-agenda.md` — agenda format
- `templates/meeting-minutes.md` — Layer 2 final output format
- `references/meeting-facilitation.md` — conflict handling, timing, failure modes (consolidated)
- `references/board-output-format.md` — canonical Phase 4 boxed output
- `scripts/board_memory.py` — `init` (scaffold the memory tree), `archive` (age out raw
  transcripts to `archive/YYYY/`), `health` (append a meeting score)

---

## What was deliberately dropped, and why

- **Nothing substantive.** The member is a single, internally coherent protocol; consolidation was
  a clarification pass, not a merge of rivals.
- **Dropped as literal automation, kept as convention:** the "30-min inactivity → auto-close" timer
  and the "90-day → archive" rule were stated as if a background process enforces them. A
  prompt-file cannot run timers. They are now stated as *conventions* with manual commands
  (`scripts/board_memory.py archive`) rather than implied automatic behavior.
- **Renamed** from `board-meeting` to `board-meeting-protocol` to separate the meeting runtime from
  the adjacent `board-prep` / `board-deck-builder` families.

---

## Confidence & unverified claims

**High confidence.** The six-phase choreography, isolation rules, two-layer memory split, founder
gate, and conflict taxonomy are internally coherent, operationally executable, and mutually
reinforcing. The Phase 2 → Phase 3 → Phase 5 sequencing has no contradictions once CR-1 through
CR-7 are applied. The `executive-advisory` CR-12 already concedes Phase 2 isolation to this
protocol, so the sibling boundary is corroborated from both sides.

**Medium confidence.** The reasoning-technique assignments per role (Tree of Thought for CEO,
First Principles for CPO, etc.) are a workable heuristic with no evidence they outperform a uniform
technique; they are preserved as validated-by-use defaults rather than as optimized choices. The
role-activation table is a sensible mapping, not a derived one. The Phase 2 canonical order is
arbitrary beyond "research first, critic last" — its value is determinism, not optimality.

**Low confidence / unverified.** The Meeting Health Metrics thresholds (3–7 action items, 0–2
overrides, 1–3 open questions, at least 1 surfaced conflict) are stated as if benchmarked. They are
not — no data supports these exact bands. Treat them as *conversation starters about meeting
quality*, not as scored criteria, and recalibrate against your own history in
`meeting-health.md`. The "3+ overrides → flag the pattern" rule is a reasonable nudge with no
validation. The 30-minute and 90-day timers are conventions with no enforcing mechanism.
