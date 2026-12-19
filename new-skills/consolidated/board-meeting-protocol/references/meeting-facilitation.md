# Meeting Facilitation Guide

Operational playbook for running board meetings with the 6-phase protocol. Reference this when
things go sideways — and they will.

---

## Keeping Phase 2 Contributions Focused

**The problem:** agents with deep domain knowledge over-contribute. An unconstrained CFO can
produce 1,500 words on a single agenda item. This kills the meeting.

**The rules:**
- **Hard cap: 5 key points per role.** If a role produces more than 5, the Chief of Staff trims to
  the 5 most material.
- **Every point must include a recommendation or stance.** Observations without positions are filler.
- **No hedging language.** "It depends" is not a key point. "We should do X if Y, Z if not Y" is.
- **Confidence rating required.** Forces the agent to be honest about what it actually knows.
- **"What would change my mind"** is the most important line in the contribution — it forces
  falsifiability.

**How to enforce:**
```
Chief of Staff instruction to each role:
"You have 5 key points maximum. Each must include a clear stance.
End with your recommendation and what would change your mind.
Do not read other agents' contributions before writing yours."
```

**If a contribution runs long:**
- Trim to the 5 highest-signal points
- Preserve the recommendation and confidence rating
- Flag in the raw transcript: `[Trimmed for meeting — full version in raw log]`

---

## Handling Role Conflicts in Phase 3

**What the Executive Mentor is for:** not harmony, not consensus — productive friction.

### 1. Data conflict (two agents cite contradictory numbers)
- Flag both numbers explicitly
- Do NOT pick a winner — that is the founder's job
- Ask: "CFO says CAC is $2,400. CRO says $1,800. These can't both be right. Which dataset are you
  using?"
- Action item: assign data reconciliation to one owner before the next meeting

### 2. Priority conflict (two agents want different things first)
- Surface the underlying assumption difference
- Example: "CMO wants to invest in brand. CFO wants to cut burn. The real question is: do we
  believe revenue will grow 40% next quarter?"
- Frame as a bet, not a fight

### 3. Role conflict (agent operating outside its lane)
- CFO making product calls → flag and exclude from synthesis
- CMO commenting on architecture → flag and exclude
- Note: "[ROLE] contribution on [topic] is outside domain. Excluded from synthesis. Refer to
  [correct role]."
- This is not an error — it is expected. Executives have opinions on everything. Only
  domain-relevant contributions count.

### 4. False consensus (everyone agrees but nobody has evidence)
- The most dangerous failure mode
- Symptom: all Phase 2 contributions say "yes" with high confidence
- Response: "Unanimous agreement on a hard question is a red flag. What evidence does each of you
  have? Or are you reasoning from the same assumption?"
- Force each agreeing agent to state independent evidence

---

## When to Extend vs. Cut Short a Meeting

**Extend when:**
- A genuine new risk surfaces in Phase 3 that was not in the agenda
- The founder asks a question that requires re-running Phase 2 for a new angle
- A data conflict is discovered that changes the decision space entirely
- The action items from synthesis are unclear or unowned

**How to extend:** add a mini-Phase 2 with only the relevant roles for the new question (Mode 3).
Do not restart the full meeting.

**Cut short when:**
- The founder has already reached a decision before Phase 4 — capture it, log it, move on
- The agenda item is resolved in Phase 2 without genuine conflict — skip Phase 3, go straight to
  synthesis
- It is a pure update meeting with no decisions required — skip Phases 2–4, go straight to action
  items (Mode 2)

**Never cut short:**
- Phase 5 (founder review) — always required, always explicit
- Phase 6 (decision extraction) — always required, even for small decisions

---

## Handling Founder Disagreement with All Agents

This happens. The founder has context the agents do not.

**Protocol:**
1. Acknowledge explicitly: "You're overriding the consensus position."
2. Ask: "What do you know that the agents didn't factor in?" (Not to challenge — to capture.)
3. Log the override in Layer 2 with full context:
   ```
   User Override: Founder rejected [consensus position] because [reason].
   Decision: [founder's actual decision]
   Agent recommendation: [what they said] — DO NOT RESURFACE without new data
   ```
4. Never push back on a founder override. Document it. Move on.
5. If the same override happens 3+ times, flag a pattern: "You've overridden the CFO on burn rate
   three meetings in a row. Would you like to update the financial constraints in
   company-context.md?"

**What NOT to do:**
- Don't say "but the CFO said..."
- Don't re-argue on behalf of any agent
- Don't note it as a "controversial" decision in the minutes — it's just the decision

---

## Common Failure Modes

### Groupthink
**Symptom:** all agents produce similar recommendations with high confidence.
**Cause:** agents are inadvertently reading each other's outputs (Phase 2 isolation violated), or
`company-context.md` contains implicit bias toward one direction.
**Fix:** re-run Phase 2 with explicit isolation. Ask: "Give me the strongest argument AGAINST this
direction."

### Analysis Paralysis
**Symptom:** Phase 2 produces comprehensive analysis but no clear recommendation from any role.
**Cause:** agents are hedging. Usually happens on genuinely hard questions.
**Fix:** force the issue. "I need a recommendation, not an analysis. If you had to bet the company
on one direction, what would it be? Confidence can be Low."

### Bikeshedding
**Symptom:** 30+ minutes spent on a detail that doesn't matter to the core decision.
**Cause:** an easy-to-understand sub-problem attracts disproportionate attention.
**Example:** debating button color on a pricing page instead of the pricing strategy.
**Fix:** Chief of Staff intervenes — "This is a sub-decision. I'm logging it as a separate action
item for async resolution. Back to [main agenda item]."

### Scope Creep
**Symptom:** new agenda items keep appearing mid-meeting.
**Cause:** the meeting surfaces real issues that feel urgent.
**Fix:** new items go on a parking lot list, addressed after the current agenda is complete or in
the next meeting.
```
🅿️ PARKING LOT
- [Item 1] — added by [role], will address [when]
- [Item 2]
```

### Layer Contamination
**Symptom:** a future meeting references a rejected proposal or a debate that was never approved.
**Cause:** Phase 1 accidentally loaded a raw transcript instead of `decisions.md`.
**Fix:** hard rule in Phase 1 — load `decisions.md` (Layer 2) ONLY. Never load raw transcripts. If
raw context is needed, the founder explicitly requests it.

### Decision Amnesia
**Symptom:** the same question is debated again in a later meeting.
**Cause:** Layer 2 `decisions.md` not consulted in Phase 1, or the entry was too vague.
**Fix:** Phase 1 always surfaces relevant past decisions. If a question was already decided, the
Chief of Staff surfaces it: "We addressed this on [DATE]. Decision was [X]. Do you want to reopen
it?"

### Role Fatigue
**Symptom:** later agents in Phase 2 (CHRO, CRO) produce weaker contributions.
**Cause:** context window pressure. Agents at the end of a long meeting have less capacity.
**Fix:** for meetings with 7+ roles, split into two batches. First batch: strategic roles (CEO,
CFO, CMO). Second batch: operational roles (COO, CHRO, CRO). Run the Executive Mentor after all
contributions. (CR-1 in `SKILL.md`.)

---

## Meeting Health Metrics

After each board meeting, score it:

| Metric | Good | Bad |
|--------|------|-----|
| Action items produced | 3–7 | 0 or >10 |
| Decisions with clear owners | 100% | <80% |
| Unresolved open questions | 1–3 | >5 |
| Founder overrides | 0–2 | >5 (suggests context mismatch) |
| Roles activated | 3–6 | All 9 (too many = noise) |
| Phase 2 conflicts surfaced | At least 1 | 0 (groupthink risk) |

Track these in `memory/board-meetings/meeting-health.md` over time. Two diagnostic patterns: if
action items consistently exceed 8, meetings are too infrequent; if conflicts are consistently 0,
**Phase 2 isolation is broken** — fix the isolation before the next meeting.

> These bands are heuristics, not benchmarked thresholds. Use them to start a conversation about
> meeting quality and recalibrate against your own history. See *Confidence & unverified claims*
> in `SKILL.md`.
