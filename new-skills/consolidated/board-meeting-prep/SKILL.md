---
name: board-meeting-prep
description: "Prepares a founder or CEO for a real, upcoming board of directors meeting — the adversarial version, not the friendly one. Drills the numbers you must know cold, generates the hard questions the board will actually ask by agenda topic, builds the honest narrative that acknowledges weakness without losing the room, runs a mock-board pressure test, maps each director's real concern, and closes the loop by feeding questions you weren't ready for into next cycle's prep. Use when a board meeting is scheduled or looming, when asked 'help me prep for my board', when preparing a board update, QBR, or investor update meeting, before a board or investor presentation, when bad news must be delivered to the board, when rehearsing answers to tough board questions, or when self-checking whether you actually know your own numbers. Not a multi-agent deliberation tool, not a deck builder."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated from skills by Alireza Rezvani
  category: business
  domain: board-meeting-prep
  updated: 2026-09-21
  consolidated_from:
    - board-prep
  original_command: "/em:board-prep"
  source_plugin: executive-mentor
triggers:
  - board prep
  - board-prep
  - prepare for board meeting
  - board meeting prep
  - board meeting tomorrow
  - board meeting this week
  - help me prep for my board
  - board update
  - board pack
  - quarterly business review
  - QBR
  - investor update meeting
  - tough board questions
  - hard questions from the board
  - what will the board ask
  - know my numbers cold
  - mock board meeting
  - rehearse board answers
  - delivering bad news to the board
  - board narrative
  - director concerns
  - pre-read for board
---

# Board Meeting Prep — For the Adversarial Version of Your Board

**Invoke:** `board-meeting-prep [agenda]` — e.g. `board-meeting-prep Q3 review, Series A timing, hiring plan`

Prepare for the adversarial version of your board, not the friendly one. Every hard question they'll ask. Every number you need cold. The narrative that acknowledges weakness without losing the room.

One member skill was consolidated here: `board-prep` (`/em:board-prep`). Its five-phase framework, adversarial question bank, checklists, and director archetypes are preserved in full below, restructured into entry-point MODEs with the gaps and tensions resolved explicitly (see "Conflict resolutions").

---

## When to use

- A board meeting is on the calendar — especially the first one after a bad quarter.
- You have been asked to prepare a board update, QBR, or investor-update meeting.
- You need to rehearse answers to tough board questions, or want a mock board run.
- Bad news has to reach the board and you want it landed well, not leaked.
- No meeting is scheduled but you want to self-check whether you actually know your own numbers.

## When NOT to use — sibling boundaries

| Skill | What it does | Boundary |
|-------|--------------|----------|
| `board-meeting` (board-meeting-protocol) | Multi-agent **simulated** board of C-suite roles deliberating a strategic decision you must make | That is an internal decision tool. This skill is for facing your **real, external** board. Do not blur them: `board-meeting` decides *with* you; `board-meeting-prep` prepares you to face *them*. |
| `board-deck-builder` (board-deck-creation) | Assembles the deck / board pack itself, section by section, with owners and metrics tables | Build the deck there. Use this skill to be *ready to defend* it. The two compose: deck first, then prep. |
| `executive-advisory` | Virtual board + adversarial executive mentor for ongoing strategic counsel | Call on it to *play* the mock director in MODE C when you have no human to do it. |
| `plan-premortem` | Stress-tests a plan's assumptions, kill switches, reversibility | Use before presenting a *specific plan* at the board meeting; it is plan-focused, not meeting-focused. |
| `meeting-coaching-analysis` | Coaching on your communication behavior from recorded transcripts | Use it *after* the meeting, on the transcript, to fix how you show up. |
| `founder-leadership-coaching` | Your own leadership development, delegation, burnout | Not board-facing; about you, not the room. |

---

## The core principle

Your board members have seen many companies. They have watched founders flinch at their own numbers, spin bad news as "learning opportunities," and present sanitized decks that hide what is actually happening. They know when you are not being straight with them.

The question is not whether they will ask the hard questions — it is whether you are ready for them.

The best board meetings are not the ones where everything looks good. They are the ones where the CEO demonstrates they see reality clearly, have a plan, and can execute under pressure.

---

## MODEs — five entry points

The original phases are preserved as five modes. They are the same substance, different doors. Pick by where you actually are.

| Mode | Use when | Original phase |
|------|----------|----------------|
| **A. Full Prep** | A real meeting is scheduled and you are starting from scratch | All five phases, in order |
| **B. Numbers-Cold Audit** | You want a fast readiness check; the deck may not even exist yet | Phase 1 only |
| **C. Mock Board** | The deck is done but you are not — rehearse under pressure | Phases 2 + 4 |
| **D. Director Map** | Stakeholder prep; also before pre-meeting one-on-ones | Phase 5 |
| **E. Post-Meeting Repair** | Within 24h of a meeting that already happened; feeds the next cycle | "After the Meeting" |

If no mode is obvious, default to **A. Full Prep**.

---

## MODE A — Full Prep

### Phase 1: Numbers Cold

Before the meeting, every number in your deck should live in your head, not just on the slide.

**The numbers you must know without looking:**
- Current MRR / ARR and month-over-month growth rate
- Burn rate (monthly) and runway (months at current burn)
- Headcount by department
- CAC and LTV by channel / segment
- Net Revenue Retention
- Pipeline: value, conversion rate, average sales cycle
- Churn: rate, top reasons, top churned accounts
- Gross margin (product), net margin (company)
- Key hiring positions open and time-to-fill

**Stress test yourself:** Can you answer "what's your burn?" without hesitation? "What's your churn rate by segment?" If you pause, you don't know it.

**Metric list rule (resolves the SaaS-bias gap):** the list above is the *default for a metrics-driven venture-stage company*. Boards differ. Pick the 6–8 metrics **your** board actually tracks, and swap out anything they have told you they do not care about. For a pre-revenue company, substitute user/engagement and burn-to-milestone numbers. For a nonprofit or public-company board, substitute mission and compliance metrics. Never pad the list past 8 — a board reads a long metrics table as a founder hiding behind volume.

### Phase 2: Anticipate the Hard Questions

For every item on the agenda, generate the adversarial version of the question.

**If no agenda was passed to the skill** (resolves a silent-fallback gap): reconstruct one from the standard board-meeting sections — executive summary, metrics vs. plan, financials/runway, product & roadmap, team, competition, asks. **Mark the reconstructed agenda as ASSUMED and confirm it with the user before generating questions.** Do not quietly generate a question bank for an agenda nobody agreed on.

**Standard adversarial questions by topic:**

*Revenue performance:*
- "You missed revenue by 20% this quarter. What specifically failed?"
- "Is this a pipeline problem, a conversion problem, or a capacity problem?"
- "If you missed because of one big deal, how dependent is your model on individual deals?"
- "When do you project recovery and what are the leading indicators you're right?"

*Runway / burn:*
- "At current burn you have N months. What's your plan if the next round takes 9 months?"
- "What would you cut first if you had to extend runway by 6 months today?"
- "Is there a scenario where you don't raise another round?"

*Product / roadmap:*
- "You shipped X. What did customers actually do with it?"
- "What did you kill this quarter and why?"
- "Where are you behind on roadmap? What's slipping?"

*Team:*
- "Who's at risk of leaving? How would that affect execution?"
- "You've had 3 VP-level hires not work out. What pattern do you see?"
- "Is the team the right team for this stage?"

*Competition:*
- "Competitor Y just raised $50M. How does that change your position?"
- "If they copy your best feature in 90 days, what's your moat?"

These are a **starting bank**, not a ceiling. The highest-value questions come from the specific numbers in *your* deck: every variance, every missed target, every slide you feel tempted to skip past is a question waiting to be asked. Generate at least three agenda-specific questions that no generic bank could contain.

### Phase 3: Build the Narrative

The board meeting isn't a status update. It's a leadership demonstration.

**The structure that works:**

1. **Where we are (honest)** — current state of the business, the real number, not the smoothed one
2. **What we learned** — what the data is telling us that we didn't know 90 days ago
3. **What we got wrong** — name it directly. Don't make them ask.
4. **What we're doing about it** — specific, dated, owned actions
5. **What we need from this room** — concrete ask. Not "support" — specific introductions, decisions, resources

**Dosage rule (resolves the over-confession risk):** name the **one or two** things that actually matter, each with its remedy and its ask attached. Never confess a failure without a fix. Pair every "what we got wrong" with enough "what is working" that the room has a basis for confidence. Leading with a litany of failures is not honesty — it is abdication, and it costs you the room you needed to make the ask.

**The rule on bad news:** never let the board be surprised. If a quarter went badly, they should know before the deck. A 5-sentence email 3 days before: "Revenue came in at $X vs $Y target. Here's what happened, here's what I'm doing, here's what I need from you." A ready template is bundled at `templates/bad-news-email.md`.

**Ethical line:** this skill teaches you to deliver hard truths to your fiduciaries clearly and early, and to be fluent rather than evasive under pressure. It does not teach spin. "Acknowledging weakness without losing the room" is achieved by *demonstrated competence in the fix*, never by softening, obscuring, or re-framing the number.

### Phase 4: Adversarial Preparation

Do a mock board meeting. Have someone play the hardest director you have.

**The simulation:**
- Present your deck as you would
- The mock director asks every uncomfortable question
- You answer without referring to the deck
- After: note every question that made you pause or feel defensive

**The questions that made you defensive = the questions you need to prepare for.**

**Solo fallback (resolves the "no one to play director" gap):** if you have no human available — solo founder, no chief of staff — do not skip this phase. Write the questions out from the Phase 2 bank, then answer them **out loud, timed, deck closed**, and record yourself. The out-loud part is load-bearing: fluency you have only in writing will fail in the room. Alternatively, delegate the mock-director role to the adversarial executive mentor in `executive-advisory`.

### Phase 5: Director-by-Director Prep

Not all board members want the same thing from a meeting.

**For each director, know:**
- Their primary concern right now (usually tied to their investment thesis)
- The metric they watch most closely
- What would make them lose confidence in you
- What they've said in the last meeting that you should address

**Common director types:**
- **The operator** — wants to know what's breaking and who owns fixing it
- **The financial investor** — focused on path to profitability or next raise
- **The strategic investor** — worried about competitive position and moat
- **The independent** — watching governance, team dynamics, and your judgment

**Archetype rule (resolves the stereotyping risk):** these are **starting** archetypes for a director you have not yet read. Real directors are hybrids and they evolve. Every meeting, re-derive the map from what each director *actually said and did* last time — that empirical row overrides the archetype. A stale mental model of a director is worse than none.

---

## Pre-Meeting Checklist

**48 hours before:**
- [ ] All numbers verified against source systems (not last week's export)
- [ ] Deck reviewed for internal consistency
- [ ] Pre-read sent to board (deck + 1-page brief on key topics)
- [ ] One-on-ones done with any director likely to have concerns
- [ ] 3 hardest questions you expect — rehearsed out loud

**Day of meeting:**
- [ ] Agenda with time allocations distributed
- [ ] Know the ask for each agenda item (decision needed, input wanted, FYI)
- [ ] Materials to leave behind prepared
- [ ] Follow-up action template ready

---

## During the Meeting

**What the board is watching:**
- Do you own the bad news or deflect it?
- Are you defending a narrative or sharing reality?
- Do you know your numbers or do you look things up?
- When challenged, do you get defensive or engage?
- Do you know what you don't know?

**The single best thing you can do:** name the hard thing before they do. "I want to address the revenue miss directly. Here's what happened, here's what I should have caught earlier, here's what changes."

---

## MODE E — After the Meeting (and the loop)

Within 24 hours:
- Send action items with owners and dates
- Send any data you promised but didn't have
- Note the questions that came up you weren't ready for
- Schedule follow-up with any director who seemed unsatisfied

**Close the loop (resolves the circularity gap):** the original skill ends with "The next board prep starts now" but routes that work nowhere. Make it structural. Append every question you were not ready for to `board-prep-loop.md` (scaffold at `scripts/prep_scaffold.sh`). That file is the **first input** to MODE A next cycle — Phase 2 seeds directly from it, so a question that once stumped you is never unanswered twice.

---

## Conflict resolutions (explicit decision rules)

1. **Pre-read vs. answer cold (Phase 3 ↔ Phase 4 tension).**
   The pre-read says "tell them before the deck"; the mock says "answer without the deck." These look contradictory and are not — they operate on different planes. **Rule:** the pre-read governs *information* (no surprises, no betrayal of trust); the mock governs *fluency* (you still must own the numbers live, in your own words, without flipping slides). Knowing the news is already out does not excuse you from owning it aloud.

2. **"Name what you got wrong" vs. keeping the room.**
   **Rule:** confess selectively — one or two material items, each with remedy and ask. Never confess without a fix. Pair with what is working. (Full rule in Phase 3, "Dosage rule.")

3. **Generic question bank vs. agenda-specific questions.**
   **Rule:** the bank is the floor, not the deliverable. At least three questions must come from variances and weak spots in *your* numbers, which no generic bank could contain.

4. **Numbers list is SaaS-shaped.**
   **Rule:** replace with the 6–8 metrics your board actually tracks; cap at 8. (Phase 1, "Metric list rule.")

5. **No agenda supplied.**
   **Rule:** reconstruct a standard agenda, label it ASSUMED, and confirm with the user before proceeding. Never silently generate a question bank.

6. **No human to play mock director.**
   **Rule:** write the questions, answer out loud, timed, deck closed, recorded — or delegate the role to `executive-advisory`. Do not skip Phase 4.

7. **Director archetypes vs. real people.**
   **Rule:** archetypes are the starting point for unread directors; last-meeting behavior overrides them every cycle. (Phase 5, "Archetype rule.")

8. **"Narrative that acknowledges weakness" could be read as spin.**
   **Rule:** competence in the fix is the only acceptable mechanism. Never soften, obscure, or re-frame a number. (Phase 3, "Ethical line.")

---

## Step-by-step procedure

1. **Scope.** Confirm the meeting date, the board's composition, and the agenda. If the agenda is missing, reconstruct it, label ASSUMED, and get confirmation.
2. **Choose mode.** A unless you are mid-cycle (B), rehearsing (C), mapping stakeholders (D), or repairing after a meeting (E).
3. **Load the loop.** Read `board-prep-loop.md` for questions you were not ready for last time. These seed Phase 2 before the generic bank does.
4. **Numbers cold (Phase 1).** Confirm the 6–8 metrics that matter to *this* board. Verify against source systems, not last week's export. Run the hesitation test out loud.
5. **Hard questions (Phase 2).** Agenda items → adversarial versions. Bank first, then ≥3 questions derived from your own variances.
6. **Narrative (Phase 3).** Fill the five-part structure. Apply the dosage rule. Draft the bad-news pre-read email if the news is bad and not already sent.
7. **Mock (Phase 4).** Present, take every uncomfortable question, answer cold, then log every question that made you pause or get defensive.
8. **Director map (Phase 5).** One row per director: primary concern, watched metric, confidence-breaker, outstanding item from last meeting.
9. **Checklists.** 48-hour and day-of.
10. **In the meeting.** Name the hard thing first.
11. **Within 24 hours.** Action items with owners and dates, promised data, unanswerable questions logged to `board-prep-loop.md`, follow-ups scheduled.

---

## Output format — Board Prep Dossier

Produce one document, sections in this order. Every claim tagged.

```
# Board Prep Dossier — [MEETING DATE]

## 0. Scope
Meeting date · Board composition · Agenda (or ASSUMED agenda, flagged) · Mode used

## 1. Numbers Cold
| Metric | Value | Verified against source? | Hesitation on recall? |
Rows = the metrics THIS board tracks (6–8 max)

## 2. Hard Questions (by agenda item)
### [Agenda item]
- Q: ... — A: ... — [VERIFIED/ASSUMED] — 🟢/🟡/🔴
Mark every answer whose number you could not produce cold.

## 3. Narrative
Where we are · What we learned · What we got wrong (1–2, with fix) ·
What we're doing about it (dated, owned) · What we need from this room (specific ask)

## 4. Mock Results
Questions that caused pause or defensiveness → prep action for each

## 5. Director Map
| Director | Primary concern | Watched metric | Confidence-breaker | Open item from last meeting |

## 6. Pre-Read Decision
Bad news already communicated? Y/N · If N: email drafted (see templates/bad-news-email.md), send date

## 7. Confidence & unverified claims
(see section below — same rules, inlined here)

## 8. Open Loop (carried to next cycle)
Questions not answerable cold · data promised · follow-ups scheduled
```

Tagging convention inherited from the sibling board-protocol family: `[VERIFIED/ASSUMED]` plus a traffic light — 🟢 sourced, 🟡 partially supported or stale, 🔴 unverified or unknown. No untagged claims.

---

## Confidence & unverified claims

Confidence in this skill overall: **high**. It is advisory prose from a single coherent member with no internal contradictions once the eight tensions above are resolved; nothing here is contradicted by a sibling skill. What follows is what is *not* fact.

- **Illustrative, not factual:** the opening "your board members have seen 50+ companies" and "3 VP-level hires not work out" are rhetorical illustrations, not claims about your board. In the original member they were stated as general facts; they are demoted here to illustration. Do not reason from them.
- **The metric list is a default, not a standard.** It reflects a venture-stage, metrics-driven company. Its fitness for your board is unverified until you confirm which numbers your board actually tracks. Low confidence that it transfers unchanged to nonprofit, public-company, or pre-revenue boards.
- **The director archetypes are heuristics, not a taxonomy.** They are unverified as descriptions of any specific person. Override from observed behavior every cycle.
- **The adversarial question bank is a floor.** It covers five topics well and does not cover governance, legal exposure, audit findings, succession, or M&A. If any of those are on your agenda, the bank is low confidence and you must generate topic-specific questions yourself.
- **Example numbers in templates** (`$2.4M ARR`, `N months runway`) are placeholders. Never let one reach a real deck.
- **Effectiveness claims are unverified.** "The best board meetings are the ones where the CEO demonstrates they see reality clearly" is a strong operating belief, not a measured result. Treat the framework as a validated practice, not an evidenced one.

---

## Bundled files

- `templates/bad-news-email.md` — the 5-sentence pre-read, with the variance and ask blocks
- `templates/board-prep-dossier.md` — clean copy of the output format above
- `scripts/prep_scaffold.sh` — creates the dossier skeleton and the `board-prep-loop.md` file the cycle depends on

---

## References

- Original member: `/root/.claude/skills/board-prep/SKILL.md` (all five phases, question bank, checklists, director types — preserved)
- Compose with `board-deck-builder` for the deck itself
- Compose with `executive-advisory` for a mock director when no human is available
- Compose with `plan-premortem` before presenting a specific plan at the meeting
- Compose with `meeting-coaching-analysis` after the meeting, on the transcript
