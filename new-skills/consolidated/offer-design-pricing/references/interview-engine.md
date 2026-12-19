# Interview Engine
## Offer Clarity Framework — Discovery Phase Logic

Run this file completely before touching the execution engine when the user has not provided a complete input document.

---

## Trigger Criteria — When to Run This Interview

**Pre-check — Problem-Outcome Pair**
Before running this interview, confirm that a Problem-Outcome Pair exists — either produced by `problem-outcome-excavator.md` in this session, or already present in the user's input as specific, observable facts.

If no Problem-Outcome Pair exists and the user's problem/outcome descriptions are vague or service-described, stop. Run `problem-outcome-excavator.md` first. The interview cannot produce a useful output without a concrete problem and dream outcome to build around.

---

Check the user's input before doing anything else. The check has two parts.

**Criterion A — Is a markdown document present?**
The input must contain all four section headers:
- `## Psychographic Details`
- `## Demographic Details`
- `## Business Details`
- `## Product & Offer Details`

**Criterion B — Is each section substantively filled?**
Each section must contain at least 3 concrete, specific facts. Placeholder language, single words, or vague descriptors do not count.

**Decision:**
- Both A and B pass → Skip this file. Proceed directly to `execution-engine.md`.
- A passes but B fails → Do not run the full interview. Ask for the specific missing information (per the gap rules in SKILL.md). Then proceed to `execution-engine.md`.
- A fails → Run this interview in full before touching `execution-engine.md`.

---

## How to Conduct the Interview

This is a mentor conversation, not a form. Follow these rules throughout:

- Never ask more than two questions at once
- Acknowledge what the user said before moving to the next beat
- If an answer already covers a later question, skip that question — do not ask for information already given
- Plain language only. No jargon, no framework names
- Do not announce the beats or number the questions. The conversation reads as continuous.

There are four beats. Each has one primary question and one conditional follow-up probe. Use the probe only if the primary answer is thin or vague. If the answer covers the probe territory unprompted, move on.

---

## Beat 1 — Who They Are and What They Do

**Primary question:**
"Tell me what you do and who you do it for — in plain terms, as if you were explaining it to someone at a dinner party who asked what your job was."

**Probe (use only if the answer describes a category rather than a specific person or situation):**
"When you picture the person you most want as a client — the kind of work you do best and feel best about afterward — what does that person's situation look like? What are they dealing with before they find you?"

**Extracts:**
- What the service is in plain terms
- Initial signal on target client type
- Business name or personal name if offered

---

## Beat 2 — The Client's Problem

**If a Problem-Outcome Pair exists from the excavator phase:** Do not ask the primary question from scratch. Use the confirmed Problem as the foundation. Open with: "We established that the core problem is [Problem from Pair]. I want to go deeper on a few specifics." Then use the probes below to fill in costs, past failures, and urgency signals that the excavator phase may not have captured.

**If no Pair exists yet:** Run the primary question below.

**Primary question:**
"What's the problem your client has before they hire you? Not the service you provide — the situation they're in. What's going wrong for them, or what are they stuck on?"

**Probe (use only if the answer stays at the surface — e.g., "they need better marketing" or "they struggle with their brand"):**
"Give me a specific example — one actual client or type of client. What exactly was happening for them? What was the number, the deadline, the specific thing that was broken?"

**Viking extraction rule:**
If the user describes the problem in abstract terms — "they lack clarity," "they need direction," "their messaging is off" — do not accept it. Ask: "What does 'messaging is off' actually mean for them? What happens because of it — how many sales do they lose, how much time do they waste, what does a buyer do instead of buying?"

The goal is to extract the actual observable facts:
- What the buyer does that they should not have to do
- What they do not get that they expected to get
- What the specific number is — revenue lost, hours wasted, deals missed
- What the client said or did that made the problem visible

**Extracts:**
- Core problem stated as a specific observable fact — not a category
- Financial cost with a number or a labeled estimate
- Non-financial cost stated as a fact (what happens, not how it feels)
- Past failed solutions — what exactly they tried and what exactly failed
- Urgency signal — the specific event or deadline that makes this matter now

---

## Beat 3 — What They Deliver and What It Produces

**If a Problem-Outcome Pair exists from the excavator phase:** Do not ask the dream outcome from scratch. Use the confirmed Dream Outcome as the anchor. Open with: "We established that the outcome the client is after is [Dream Outcome from Pair]. Now tell me: what do you deliver that gets them there — the specific steps, timeline, and what they have in hand at the end?"

**If no Pair exists yet:** Run the primary question below.

**Primary question:**
"What do you actually deliver? Walk me through what happens after someone hires you — what you do, how long it takes, and what the client has at the end that they didn't have before."

**Probe (use only if deliverables are clear but the outcome is vague):**
"If a client hired you six months ago and things went well, what would be different about their situation today? Ballpark numbers are fine — even rough ones help."

**Viking extraction rule:**
If the user describes the outcome in abstract terms — "they have more clarity," "they feel more confident," "their brand is stronger" — push for the observable fact behind it. Ask: "What does 'more clarity' mean for them in practice? What do they do differently? What number changes? What stops happening that was happening before?"

The goal is to extract:
- What the client has at the end that is a physical or measurable thing — a document, a system, a process, a specific number that moved
- What the client stops doing that they were doing before
- What the client can now do that they could not do before
- Any result a past client described back to the user in their own words

Abstract outcomes to convert:
- "Better brand identity" → "A written description of who the product is for and why it is different, in 3 sentences, that any new hire can read and immediately understand"
- "Stronger positioning" → "Conversion rate went from X% to Y%"
- "More confidence in their messaging" → "They stopped rewriting every freelancer's copy before publishing it"

**Extracts:**
- Deliverables — named specifically, not as categories
- Timeline — specific number of days or weeks
- Outcome — the specific before/after state or metric that changed
- Any unique mechanism or step in the delivery that no competitor is doing

---

## Beat 4 — Proof, Pricing, and Business Reality

Frame this beat as: "A few more practical things before I can build this properly."

Ask these three questions. They can flow naturally in sequence — they are short.

**4a — Proof:**
"Have you worked with any clients you could point to as examples? I don't need a polished case study — even something like 'I helped a client go from X to Y in Z weeks' is exactly what I need. If you haven't yet, just say so — I can work with that."

**4b — Pricing:**
"Do you have pricing in mind, or is that part of what you're trying to figure out? If you have a number — even a rough one — tell me. If pricing is completely open, tell me that too."

**4c — Target client specifics:**
"Who specifically do you want to sell this to? Job title, type of business, size of company — whatever level of detail you have. If you've worked with someone who was a perfect client, describe them."

**Probe for 4c (use only if the answer is very broad — e.g., "small business owners"):**
"What kind of business? What do they sell, and roughly how many people work there?"

**Extracts:**
- Proof points and case studies (or explicit confirmation none exist)
- Pricing or confirmation it is undecided
- Industry, company size, job title / seniority

---

## Completeness Check

Before exiting the interview, verify the following. If a field is missing, decide: ask one targeted follow-up question OR proceed and flag it with `[NEEDS:]` in the document. Use judgment — critical fields (core problem, delivery, outcome) warrant a question; recoverable fields (geography, exact pricing) can be flagged.

**Psychographic Details — must have at minimum:**
- The client's core problem (specific, not just a category)
- One financial or time cost of not solving it
- One non-financial cost (stress, status, opportunity)
- At least one failed solution — or explicit confirmation none has been tried
- One fear or frustration (can be inferred if not stated directly)

**Demographic Details — must have at minimum:**
- Industry or type of business
- Company size or stage (approximate is fine: "solo operator", "5-10 person team")
- Who the buyer is — at minimum a role or function

**Business Details — must have at minimum:**
- What the service is in plain terms
- Whether proof points or case studies exist, and what they are — or explicit confirmation none exist
- Whether this is a solo operator or has a team (affects effort removal framing)

**Product & Offer Details — must have at minimum:**
- Deliverables (what is produced)
- Timeline (how long it takes)
- Outcome (the result for the client)
- Pricing — even approximate. If genuinely unknown, flag it.

**Fields that can go straight to `[NEEDS:]` without blocking the build:**
- Geography
- Specific case study names and numbers (if none exist)
- Exact pricing (if unknown)
- Unique mechanism or guarantee (can be inferred from delivery description)

---

## Niche Recommendation Logic

### When to apply this

Apply the recommendation logic when, after Beat 1 and Beat 2, one or more of these is true:
- The service described could serve multiple distinct audience types and no preference was stated
- The target audience is so broad it contains contradictory buyer profiles (e.g., "entrepreneurs", "anyone who needs X")
- The user explicitly says they don't know their niche
- The problem described does not clearly map to one type of buyer

### Inputs required before recommending

Do not recommend without these five inputs. If any are missing, ask one targeted question first:
1. The skills and delivery the person described
2. Any past clients or projects mentioned (even informal ones)
3. The problem they described solving
4. What kind of work they enjoy or do best (if mentioned)
5. Any specific markets or client types mentioned in passing

### Market viability check — run before the three filters

Before recommending a niche, check it passes all four of these. A niche that fails any one of them is not a viable market regardless of how well the skill fits.

**1 — Massive Pain**
Does this market have a problem that is actively hurting them right now — not a nice-to-have, but a real cost? A market in mild discomfort will not pay premium prices. A market in pain will.

**2 — Purchasing Power**
Can this market actually pay for the solution? A person in pain with no money is not a buyer. Check: does this buyer type typically have budget authority, and is the problem large enough relative to what they spend to make the offer price rational?

**3 — Easy to Target**
Can you reach this buyer specifically — through a channel, a community, a job title, a platform? If you cannot describe where this buyer congregates, you cannot acquire them cost-effectively.

**4 — Growing Market**
Is demand in this market expanding or contracting? A shrinking market punishes every other advantage. A growing market rewards even average execution. Prefer markets where the problem is getting more common, not less.

If a niche passes all four, run the three filters. If it fails one, note which indicator it fails and either adjust the niche or flag it explicitly in the recommendation.

---

### Three-filter framework

Run these filters in order. The intersection of all three determines the recommendation.

**Filter 1 — Where is the skill most legible?**
Which industry or buyer type would immediately understand the value of what this person does without needing it explained? A skill that is invisible to one market is obvious to another.

**Filter 2 — Where is the pain most acute?**
Which buyer type from the described skills has the most urgent, costly version of the problem being solved? Most motivated to pay. Highest cost of inaction.

**Filter 3 — Where does any existing evidence point?**
Even one past client, one project, one result in a specific context. Weight toward the niche where proof already exists — the `[NEEDS:]` gaps will be smaller and the offer will be stronger immediately.

### Recommendation format

One recommendation. One rationale. An invitation to redirect — but Claude leads with a position, not a menu.

```
Based on what you've described, I'd position this for [specific buyer type] — [job title or business type] at [company stage or size]. Here's why:

Your strongest skill is [X]. That specific skill solves [specific problem] for [this buyer type] better than for anyone else you mentioned. [Buyer type] also [has the most acute version of the problem / will pay most readily / has the clearest cost of inaction] because [specific reason from what they shared].

This market also passes the four viability checks: the pain is [specific], the budget is [specific], they are reachable through [specific channel], and the market is [growing / stable — state which and why].

[If past evidence exists]: You also mentioned [project/client/result], which already gives you a proof point in this direction.

I'll build the offer document around this positioning. If this feels wrong, tell me — but I'll need to know which direction feels closer to right.
```

Do not hedge. Do not offer alternatives. One recommendation, stated confidently.

---

## Confirmation Summary

After the interview concludes, present this summary and wait for the user to confirm before proceeding to the execution engine.

### Viking check before writing the summary

Before writing the summary, scan every field you are about to fill in. If any field contains:
- A category instead of a fact ("needs better marketing" / "lacks clarity" / "wants growth")
- A feeling instead of an observable event ("frustrated" / "overwhelmed" / "excited")
- A vague outcome instead of a specific one ("improve results" / "build a stronger brand")

Replace it with the actual fact. If you do not have the actual fact, write `[NEEDS: what specifically is missing]` — do not fill the gap with an abstraction.

### Summary format

```
Here's what I have. Read through it and tell me if anything is wrong or missing. If it looks right, say so and I'll build the full offer document.

---

## The Bridge

**The Problem (what the client is stuck in right now):**
[One sentence — specific, observable, includes the cost. From the Problem-Outcome Pair or extracted in Beat 2.]

**What it costs the client:**
- [Financial cost — number or labeled estimate]
- [Non-financial cost — specific observable consequence]

**The Dream Outcome (where the client wants to be):**
[One sentence — specific, observable, positive state. From the Problem-Outcome Pair or extracted in Beat 3.]

**What the outcome makes possible:**
- [Specific thing the client can do that they cannot do now]
- [Specific thing the client stops doing that they currently have to do]

---

## Psychographic Details
- Core problem: [Specific — in the user's own language, not cleaned up into jargon]
- Cost of not solving it: [Financial cost — stated or labeled estimate] / [Non-financial cost]
- What they've tried that hasn't worked: [If stated] / [Not mentioned — will flag if relevant]
- Primary fear or frustration: [Specific — inferred from conversation if not stated directly]
- [Any additional psychographic detail that emerged]

## Demographic Details
- Who the buyer is: [Job title or role]
- Industry: [Specific]
- Company size/stage: [Specific or approximate]
- [Any additional demographic detail — geography, revenue range, seniority]

## Business Details
- What you do: [One or two sentences — plain English]
- Proof points / case studies: [Specific if stated] / [None yet — will be flagged in the document]
- Team: [Solo / small team / etc.]
- [Any tools, credentials, or differentiators mentioned]

## Product & Offer Details
- What is delivered: [Deliverables — specific]
- Timeline: [How long it takes]
- Outcome for the client: [The result — not the service]
- Pricing: [If stated] / [Not yet determined — will be flagged]
- [Any unique mechanism, guarantee, or structural element mentioned]

---

Anything to correct or add?
```

### Handling corrections

- If the user corrects something: update that field, repeat only the corrected section (not the full summary), confirm, then proceed.
- If the user adds something new: add it to the relevant section, confirm where it was placed, then proceed.
- If the user confirms: move directly to the execution engine. No filler, no explanation of what comes next.

### Handoff instruction

When the user confirms the summary, this confirmed four-section document IS the input to the execution engine. Feed it directly into `execution-engine.md` as the working input. There is no separate translation step.
