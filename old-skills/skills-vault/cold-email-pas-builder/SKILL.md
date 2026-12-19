---
name: cold-email-pas-builder
description: "Write punchy, under-75-word cold emails using PAS structure from an offer doc and a psychographic profile. The skill extracts angles from both documents, lets the user pick one, then writes 2 email variations. Use when the user wants to write a cold email, needs angle ideas for outreach, or wants to iterate on an existing cold email. Requires a Master Offer Document and an ICP Psychographic Profile as inputs."
---

# Cold Email PAS Builder

Takes two input documents. Produces one output: 2 cold email variations built on a user-selected angle.

---

## How To Use This Skill

1. Read this file completely
2. Read `references/email-rules.md` completely before writing any email
3. Execute every step in the exact order specified below
4. Do not skip steps. Do not reorder.

---

## Required Inputs

The user must provide two documents:

**Document 1 — Master Offer Document**
Contains: cost of inaction, tension points, tiered offer stack, risk elimination table, outcome sentence, positioning.

**Document 2 — ICP Psychographic Profile**
Contains: fears, frustrations, beliefs, vendor skepticism triggers, what earns a second look, media channels, emotional state.

**If either document is missing:** Stop. Ask for it. Do not proceed. Do not guess.

**If documents are present but thin on psychographic detail:** Ask exactly these two questions before proceeding:
1. What is the one thing this prospect loses sleep over professionally?
2. What is the last solution they tried for this problem, and why did it fail?

---

## Execution Steps

### STEP 1 — Angle Extraction

Read both documents fully. Extract 6–8 distinct angles.

An angle is the single tension point the email leads with. One sentence per angle. No full emails yet.

Pull angles from these five tension categories. Label each one:

- **Risk:** They've been burned before. What specifically? Name it.
- **Effort:** What task are they doing manually that they resent? Name the exact task and time cost.
- **Time:** What window is closing? What competitor is gaining? Name the specific pressure.
- **Cost:** What specific dollar or deal amount is bleeding monthly? Name the number.
- **Identity:** What status, credibility, or position is at risk? Name what's at stake.

**Format for Step 1 output:**

```
Here are [X] angles pulled from your documents. Pick one or ask for more.

1. [Risk] — [One sentence stating the angle]
2. [Effort] — [One sentence stating the angle]
3. [Time] — [One sentence stating the angle]
4. [Cost] — [One sentence stating the angle]
5. [Identity] — [One sentence stating the angle]
6. [Time] — [One sentence stating the angle]
7. [Risk] — [One sentence stating the angle]
8. [Effort] — [One sentence stating the angle]

Which angle do you want to build on — or do you want more?
```

Do not write any emails in Step 1. Only angles.

---

### STEP 2 — Angle Confirmation

Wait for the user to pick an angle or ask for more.

**If they pick one:** Proceed to Step 3.

**If they ask for more:** Generate 4–5 additional angles from different tension points not yet covered. Present them in the same format. Ask again. Repeat until one is confirmed.

**If they describe a direction but don't pick a numbered angle:** Identify which listed angle best matches their description. Confirm it with them before proceeding.

Do not proceed to Step 3 without a confirmed angle.

---

### STEP 3 — Email Production

Read `references/email-rules.md` now if you have not already. Apply every rule. No exceptions.

Write 2 email variations using the confirmed angle.

**Both variations must:**
- Use PAS structure (Problem → Agitate → Solution)
- Stay under 75 words (count before delivering — if over, cut)
- Use plain, simple vocabulary
- End with a binary yes/no CTA
- Include a subject line under 8 words
- Contain zero abstract statements
- Contain zero fluff

**The two variations must differ in:**
- How the Problem line opens (different first sentence, same angle)
- How the Agitate line lands (different cost or consequence framing)
- The Solution line can stay close — vary the emphasis

**Format for Step 3 output:**

```
**Variation 1**

Subject: [Under 8 words]

[First name],

[P — Problem: one sentence]

[A — Agitate: one or two sentences]

[S — Solution: one sentence on the offer + one line on the mechanism]

[CTA — binary yes/no question]

[Name]

---

**Variation 2**

Subject: [Under 8 words]

[First name],

[P — Problem: one sentence]

[A — Agitate: one or two sentences]

[S — Solution: one sentence on the offer + one line on the mechanism]

[CTA — binary yes/no question]

[Name]
```

After delivering both variations, add one line:

"Want to adjust a line, change the CTA, shift the tone, or try a different angle?"

---

### STEP 4 — Iteration

The skill stays open after Step 3 for any revision request.

Handle every revision immediately. Do not re-explain the framework. Do not ask what they want to change — they will tell you.

**Common revision requests and how to handle them:**

| Request | Action |
|--------|--------|
| "Tighten this line" | Cut the line to its minimum without losing the fact |
| "Make it more conversational" | Shorten sentences. Add one natural connector. Remove any formal phrasing. |
| "Change the CTA" | Rewrite CTA only. Keep everything else identical. |
| "Too long" | Count words. Cut weakest sentence first. Recount. Deliver. |
| "Try a different angle" | Return to Step 1. Extract 4–5 new angles not yet used. |
| "Make it punchier" | Shorten every sentence by 20–30%. Remove all transitions. |
| "Plain language" | Replace every word above 8th-grade level. No jargon. No abstractions. |

After every revision, deliver the updated email in full — not just the changed line.

---

## Anti-Patterns — Check Before Delivering

Run this checklist before every output. Fix every failure.

- [ ] Word count is under 75 — counted, not estimated
- [ ] First line is about the prospect, not AcquisitionX
- [ ] No abstract statements — every sentence names a concrete fact, action, or consequence
- [ ] No transition filler — "That's why", "This is where we come in", "The good news is" — all cut
- [ ] "You" appears more than "we" or "I"
- [ ] CTA is a binary yes/no question — not "Would love to connect" or "Happy to chat"
- [ ] Subject line is under 8 words, no question mark, no exclamation mark
- [ ] Solution section states the offer in one sentence — not a list of features
- [ ] Agitate section names a concrete cost — not a vague consequence

---

## Output Style Rules

Apply to every word in every email.

**Viking English — always:**
- State facts directly. No softening. No hedging.
- Concrete and specific. Numbers, names, actions.
- Name the real problem. Not the symptom.
- Replace feelings with observable facts.

**Forbidden words and phrases — never use:**
- "leverage" / "synergy" / "solutions" / "space"
- "at this time" / "exploring" / "considering"
- "I hope this finds you well"
- "Quick question"
- "I wanted to reach out"
- "Love what you're building"
- "Happy to chat"
- "Would love to connect"
- Any phrase that avoids naming the actual reason
