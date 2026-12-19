---
name: offer-clarity-framework
description: "Build a clear, structured offer document from psychographic, demographic, business, and product inputs. Use this skill when the user wants to define their offer clearly, build a tiered offer stack (entry/core/premium), map their proof points to buyer objections, or produce a complete offer document they can reference in any sales conversation. Designed for freelancers and beginners. Trigger on phrases like help me define my offer, build me a clear offer, create an offer document, what should I charge, how should I structure my service, or any request to clarify an offer for a specific audience. Requires a markdown input with four sections: Psychographic Details, Demographic Details, Business Details, Product and Offer Details."
---

# Offer Clarity Framework

Takes one input document. Produces one output.

**Offer Clarity Document**
The strategic layer. Every barrier identified, every tier built, every objection mapped to a proof point. Ends with a plain-English summary you can use in any conversation.

---

## How To Use This Skill

1. Read this file completely.
2. Check whether the user can describe their client's problem and dream outcome as specific, observable facts — not categories, not feelings, not service descriptions. If they cannot, read `Reference/problem-outcome-excavator.md` and run that phase first. It produces the Problem-Outcome Pair that everything else is built on.
3. Check the user's input against the trigger criteria in `Reference/interview-engine.md`.
   - If the user provided a complete markdown document with all four sections substantively filled: skip to Step 4.
   - If the user did not: read `Reference/interview-engine.md` completely and run the interview phase before Step 4.
4. Read `Reference/execution-engine.md` completely. Execute every stage in order.

---

## Required Input Format

The user must provide a markdown document with these four sections:

```
## Psychographic Details
[Beliefs, fears, frustrations, desires, status drivers, past failures, worldview]

## Demographic Details
[Job title, industry, company size, revenue range, geography, seniority]

## Business Details
[Company name, what they do, track record, case studies, tools, proof points, team size]

## Product & Offer Details
[What the product/service is, deliverables, timeline, pricing, unique mechanism, guarantees]
```

**If any section is missing or too thin:** Stop. Ask for the specific missing information. Do not proceed. Do not guess.

**If psychographic details are thin:** Ask exactly these two questions:
1. What is the one thing this prospect loses sleep over professionally?
2. What is the last solution they tried for this problem, and why did it fail?

---

## Output Style Rules

Apply to every word in the document. No exceptions.

---

### Viking English — The Core Rule

Every sentence must state the actual thing. Not a category. Not a metaphor. Not a description of a feeling. The actual fact.

Before writing any sentence, ask: **"What is the real thing I am trying to say?"** Write that. Cut everything else.

**The test:** Read the sentence back. If it could describe any business in any industry without changing a word, rewrite it. It must be specific to this exact person, this exact problem, this exact outcome.

---

### How to write Viking sentences

**Identify the core fact. State it. Stop.**

- ❌ "We help brands find their voice" → ✅ "We write the 3-sentence description of who your product is for and why they should buy it over the cheaper alternative — the thing you paste into every ad brief"
- ❌ "Build a stronger brand presence" → ✅ "More people click your ad and buy without needing a discount code"
- ❌ "Improve your positioning" → ✅ "Change the one sentence that explains why your product exists so buyers stop comparing it on price"
- ❌ "Drive business growth" → ✅ "Increase monthly revenue by [X amount] within [Y months]"
- ❌ "Enhance customer experience" → ✅ "Reduce the number of support tickets about [specific issue] from [X] to [Y]"
- ❌ "Strategic brand clarity" → ✅ "A document that tells your copywriter exactly what to say, so you stop rewriting ads"
- ❌ "Establish thought leadership" → ✅ "Publish two pieces per month that your target buyers share with their team"
- ❌ "Transform your marketing" → ✅ "Replace the three campaigns that are not converting with ones built on a tested message"

---

### Forbidden words and phrases — never use

- "leverage" / "synergy" / "solutions" / "space"
- "at this time" / "exploring" / "considering"
- "not quite right" / "not aligned" / "not a fit"
- "vibe" / "feeling" / "sense"
- "going in a different direction"
- "I hope this finds you well"
- "We're the leading provider of"
- "brand building" / "brand presence" / "brand awareness" — replace with what changes: clicks, purchases, recognition, recall
- "growth" without a number — replace with the specific metric that grows
- "impact" — replace with what specifically changes for whom
- "visibility" — replace with who specifically sees what, and what they do as a result
- "elevate" / "transform" / "empower" / "unlock"
- "holistic" / "comprehensive" / "end-to-end"
- Any phrase that describes the category of the outcome instead of the outcome itself

---

### When you catch an abstraction

Stop. Ask: what does this actually mean? What number changes? What does the person stop doing or start doing? What gets produced that did not exist before?

Write that instead.

---

### Formatting rules

- No paragraph longer than 3 lines
- Bullet points for all lists
- Bold for critical facts only — sparingly
- Headers for every section with clear hierarchy
- Tables for comparisons and mappings
- No filler transitions

---

## Anti-Patterns — Check Before Delivering

- **Service description as offer**: "We do X for Y" is not an offer. An offer states outcome, timeframe, effort removed, and proof.
- **Pricing without anchoring**: A price without a cost-of-inaction comparison means nothing.
- **Vague proof**: "We have a proven process" kills no objection. A named client with a specific result kills objections.
- **Generic prospect descriptions**: "Growing companies" is not a prospect description.
- **Tiering by quantity**: Tier 2 is not "more of Tier 1." Each tier solves a different problem for a different buyer.
- **Abstract outcomes**: "Better positioning" is not an outcome. "Conversion rate moves from 1.2% to 2.4% within 60 days" is an outcome. If the outcome sentence does not contain a specific number or a specific before/after state, it is abstract. Rewrite it.
- **Category language masquerading as differentiation**: "We take a holistic approach" means nothing. "We run paid traffic against three positioning variants before you commit to one" means something. Every differentiator must describe a specific action or mechanism, not a category of value.
- **Effort removal that is actually effort transfer**: "We collaborate closely with your team" is not effort removal — it is effort redirection. Effort removal means the buyer does not have to do the thing at all. If they still have to brief, review, approve, or manage, say so honestly and do not frame it as a benefit.

---

## Gap Flagging Protocol

When inputs are missing proof points, case studies, or pricing:
- Do not fabricate
- Do not skip
- Insert `[NEEDS: specific description of what is missing]` at every gap
- Note at the top of the document how many gaps exist

---

## Validation Checklist

Run before delivering. Fix every failure before output.

- [ ] Cost of inaction has specific numbers or labeled estimates
- [ ] Buying barrier is prospect-specific, not generic — AI-era barriers checked (DIY AI, obsolescence fear, commoditization)
- [ ] Outcome sentence has: specific prospect, result, timeframe, effort removed, proof
- [ ] Value Equation applied with AI-era adjustment: offer cannot be built around deliverables alone — judgment, accountability, or irreversibility must be explicit
- [ ] 10x / 10÷ ideation used — Tier 3 elements came from the 10x exercise, Tier 1 is scalable not just smaller
- [ ] Delivery vehicle quadrant checked — no High Cost / Low Value elements remain in any tier
- [ ] Each tier solves a different problem for a different buyer profile
- [ ] Grand Slam elements addressed in every tier: Scarcity, Urgency, Bonus, Guarantee, Name
- [ ] Niche recommendation (if made) passed all four market viability checks: Pain, Purchasing Power, Targetability, Growth
- [ ] Objection map includes applicable AI-era objections with specific eliminators — not generic "we're better than AI" claims
- [ ] Positioning section includes "Why AI alone does not replace this" — one specific sentence, not a list of adjectives
- [ ] Positioning names who this is NOT for
- [ ] One-paragraph offer summary is plain English, standalone, and traces to document facts
- [ ] No tier is built around a deliverable that AI can produce in minutes without human judgment layered on top
