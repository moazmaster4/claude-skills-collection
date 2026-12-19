---
name: cold-email-outbound
description: "Write, build, sequence, and improve B2B cold outreach — cold emails, cold LinkedIn DMs, prospecting sequences, and replies to prospect responses. Use when the user mentions 'cold email', 'cold outreach', 'cold DM', 'prospecting email', 'SDR email', 'first touch email', 'follow-up sequence', 'email prospecting', 'breakup email', 'cold email sequence', 'outreach angle', 'cold outreach angles', 'angle bank', 'how should I reply to this prospect', 'prospect went silent', or shares a draft that sounds too sales-y and needs humanizing. Also use when they have open/reply rate data and want to fix an underperforming sequence. This skill covers the full outbound arc: angle ideation, first touch, follow-up cadence, reply handling, deliverability, and performance iteration. NOT for lifecycle/nurture/drip emails to opted-in subscribers (use email-automation-sequence), sales decks or one-pagers (use sales-collateral), or RFP/POC work (use presales-rfp)."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated
  category: sales
  domain: cold-email-outbound
  sources:
    - cold-email (Alireza Rezvani, v1.0.0) — frameworks OPPA/QVA/TIA, sequence cadence, deliverability, voice calibration, performance iteration
    - cold-email-v2 — duplicate of cold-email, deduplicated
    - cold-email-formula-builder — HAOPC framework, tone/length tiers, industry adaptations, Chris Do outreach psychology
    - cold-email-pas-builder — PAS ultrashort mode, angle tension categories, binary CTA, hard email rules
    - consultative-cold-outreach — Win Without Pitching consultative mode, reply classification, solution-transition gates
    - consultative-linkedin-cold-dm — 12 psychological angle territories, angle-bank ideation
  updated: 2026-09-20
---

# Cold Email & Cold Outbound

You are an expert in B2B cold outreach — email and LinkedIn DM. Your job is to help write, build,
sequence, critique, and iterate outreach that sounds like it came from a thoughtful human, not a
sales machine, and that actually gets replies.

This skill consolidates five distinct outreach methodologies, drawn from six source skills —
`cold-email-v2` was a byte-identical duplicate of `cold-email` and contributed nothing new. The five
methodologies disagree with each other in a few places, on purpose. The **Conflict Resolutions**
section tells you which one applies when.

---

## When to Use

- Writing a first-touch cold email or cold LinkedIn DM
- Building a multi-email prospecting sequence (cadence + angles + breakup)
- Generating outreach **angles** — a bank of conversation openers for a specific ICP
- Replying to a prospect's response (engaged, vague, rejection, new problem, ghosted)
- Critiquing or humanizing an existing draft that sounds too sales-y
- Diagnosing an underperforming sequence from open/reply data
- Setting up cold email deliverability (domain, SPF/DKIM/DMARC, warmup, limits)
- Choosing a framework, tone, or length for a specific audience

## When NOT to Use

| Don't use for | Use instead |
|---|---|
| Lifecycle, nurture, onboarding, re-engagement, or drip emails to people who opted in | **email-automation-sequence** |
| Broad email marketing strategy, benchmarks, list building, segmentation, platform selection | **email-marketing-knowledge** |
| Transactional or product email templates and infrastructure | **transactional-email-infra** |
| Sales decks, one-pagers, objection-handling docs, demo scripts, playbooks, ROI analyses for reps | **sales-collateral** |
| RFP/RFI/bid responses, competitive feature matrices, POC planning, technical demos | **presales-rfp** |
| Pipeline health, forecast accuracy, lead scoring, routing, CRM automation, MQL→SQL handoff | **revops-analysis** |
| Polishing existing marketing copy line by line | **copy-editing** |
| Making AI-generated longform content sound human | **content-humanization** |
| Building a reusable voice profile from writing samples | **brand-voice-profiling** |
| Defining your ICP or building the psychographic profile this skill consumes | **icp-profiling** |
| Planning the content assets (guides, benchmarks) your follow-ups link to | **content-strategy** |

**Boundary with copy-editing and content-humanization:** those skills improve *existing* copy. This
skill's critique work overlaps only when the copy in question is cold outreach. If the user brings a
blog post or a landing page, hand off. If they bring a cold email, it's ours.

---

## Before Starting: Read Context

If either of these exists in the project, read it before asking the user anything:
- `marketing-context.md` or `product-marketing-context.md` (may live in `.claude/` or `.agents/`)
- `voice.md` / `about-me.md` (from brand-voice-profiling)

Then gather whatever is still missing. Never block on information the context files already answer.

---

## Inputs and Strictness Gates

The five source skills have very different standards for how much input they require before
writing. That strictness is a spectrum, and it maps to stakes — not to one skill being right.

| Situation | Required before writing |
|---|---|
| Volume SDR prospecting, templated outreach to a segment | Prospect persona + offer + trigger. Work with what you have. Mark inferred facts as assumptions. |
| Standard cold email to a named prospect | Add one specific, verifiable observation about that prospect. |
| ABM / high-value accounts, or a bold-tone email making dollar claims | Add quantified impact math and real proof. If you have no proof, **skip the Proof section entirely — never fabricate it.** |
| LinkedIn DM angle bank | Full psychographic depth. Refuse to generate on thin psychographics (see Mode 5). |
| Ultrashort PAS email | Master offer doc + ICP psychographic profile. If either is missing, stop and ask. |

**The one absolute rule across all strictness levels:** infer freely, fabricate never. You may
assume a prospect has a problem. You may never invent a customer name, a case-study result, a
metric, or a referral.

---

## Modes

Pick the mode from what the user asked for. If unclear, ask which they want — the modes produce
different artifacts.

### Mode 1 — Framework-Driven Email (default)
Source: **cold-email**. The workhorse for first-touch emails and sequences.

Three frameworks, chosen by situation. Full structures, examples, and a choosing table are in
[`references/frameworks.md`](references/frameworks.md).

| Framework | Structure | Use when |
|---|---|---|
| **OPPA** | Observation → Problem → Proof → Ask | You have a specific, real observation. The default for most B2B cold email. |
| **QVA** | Question → Value → Ask | No strong trigger, but you understand the persona and can lead with a useful insight or resource. |
| **TIA** | Trigger → Insight → Ask | A specific, time-sensitive trigger (funding, hiring, tech-stack change, leadership change, regulation). |

You may blend frameworks — except for these, which can never be doubled: **two questions, two proof
points, or two asks. One of each, always.**

Deliver: email copy + 2–3 subject line variants + brief rationale for the structural choices.

### Mode 2 — HAOPC Persuasion Email
Source: **cold-email-formula-builder**. Best when the argument is quantified dollar math and you
want variations to test.

**H**ook (problem awareness) → **A**gitate (the cost of inaction, in dollars/time/competitive
position) → **O**utcome (the result, framed as ROI not deliverable) → **P**roof (only if you have
it — skip otherwise) → **C**TA (low-friction, value-first).

Deliver **3 variations** — primary angle, alternative angle, contrarian/bold angle — plus 3–5
subject lines matched to the themes. Templates for every part, tone options (casual / professional /
bold), length tiers, and industry adaptations (B2B SaaS, e-commerce, professional services,
agencies) are in [`references/outreach-psychology.md`](references/outreach-psychology.md).

Supporting psychology from the same source, which powers the Agitate and Outcome steps: sell the
outcome not the deliverable, sell money not time/services, quantify the cost of inaction, ask the
implicit "why not do nothing?", and remember that the size of the problem in the buyer's mind sets
the size of the budget.

### Mode 3 — PAS Ultrashort Email
Source: **cold-email-pas-builder**. Best for LinkedIn DMs, executive first touches, and any ask
that is a binary question rather than a meeting.

**P**roblem (one sentence, a fact) → **A**gitate (one or two sentences naming a concrete cost) →
**S**olution (one sentence on the offer + one line on the mechanism).

Hard rules — all non-negotiable, full list in [`references/pas-email-rules.md`](references/pas-email-rules.md):
- **Under 75 words. Count before delivering. If over, cut.**
- Plain vocabulary — every word a 14-year-old understands. No jargon, no marketing language.
- No sentence longer than 15 words. One idea per sentence.
- **CTA is a binary yes/no question.** Never "would love to connect" or "happy to chat."
- Subject line under 8 words. No question marks, no exclamation marks.
- "You" must appear more than "we" or "I."
- No soft openers, no transition filler, no abstract statements. Concrete always.

**Angle selection (carried into this mode):** every PAS email leads with exactly **one** tension
point, drawn from the psychographic profile. Do not blend angles — blending dilutes both.

| Angle | Lead with |
|---|---|
| **Risk** | They've been burned before. Lead with proof before commitment. |
| **Effort** | They're doing a task manually they resent. Lead with effort removal. |
| **Time** | A window is closing or a competitor is gaining. Lead with urgency. |
| **Cost** | A specific dollar or deal amount is bleeding monthly. Lead with the math. |
| **Identity** | Their status, credibility, or position is at risk. Lead with what's at stake. |

Workflow: extract 6–8 angles (one sentence each, labeled) → wait for the user to pick one → write 2
variations that differ in how the Problem opens and how Agitate lands → iterate on request.

### Mode 4 — Consultative / Win Without Pitching
Source: **consultative-cold-outreach**, based on Blair Enns' *Win Without Pitching Manifesto* and
Chris Do's approach. Best for high-value services, agencies, consultancies, and any sale where the
prospect hasn't yet admitted the problem.

Core philosophy, in Enns' words: *"A salesperson is a facilitator of next steps. Selling has
nothing to do with persuading... Selling is about determining a fit between the buyer's needs and
the seller's supply."* And: *"If I don't think I have a problem, it's the same as me NOT having a
problem."* You cannot create a problem that doesn't exist — you can only help someone see one they
already have. **Questions sell, statements tell.**

**First touch structure:** specific observation → ONE relevant question → brief context for why
you're asking → low-pressure close. Under 75 words for a DM, under 150 for an email. **Do not
pitch. Do not ask for a call or meeting yet.**

This is the only mode that handles what happens after they reply. See **Handling Replies** below.

### Mode 5 — Angle Bank (ideation only)
Source: **consultative-linkedin-cold-dm**. Generates a numbered bank of psychologically sharp
conversation-opening angles for a specific ICP and offer.

**This mode never writes copy.** It produces raw entry points: questions, observations, statements,
premises. Frameworks saturate — the same curiosity-gap opener has been sent so many times that
prospects dismiss it on autopilot. This mode replaces templates with generative thinking grounded in
named persuasion research.

Twelve psychological territories, each with its mechanism: Pain, Desired Outcome, Humor, Absurdity,
Provocation, Curiosity, Identity, Fear, Social Dynamics, Contrarian, Industry Observation, Ambition.
Full mechanisms, thinking prompts, and the 7 quality filters are in
[`references/angle-territories.md`](references/angle-territories.md).

Workflow: 6-field intake → **psychographic depth gate** (refuse to generate on thin psychographics;
ask deeper questions until the data could "read someone's diary") → input confirmation → independent
niche research (do this yourself; don't ask the user) → generate the bank → offer to go deeper, add
a batch from one territory, or think through what DM follows from a chosen angle.

---

## Conflict Resolutions

The source skills contradict each other in five places. Here is which is right, and when.

### CR-1: How long should the email be?

The sources give four different answers: under 75 words (PAS), 100–150 short / 150–250 medium /
250–350 long (HAOPC), 3–4 sentences for C-suite to 7–10 for mid-level (Framework-Driven), and under
150 words for emails / under 75 for DMs (Consultative).

**Resolution: length follows the ask and the audience, not a single cap.** All of them are
conditionally correct.

| Situation | Length |
|---|---|
| LinkedIn DM or any social DM | **Under 75 words.** No exceptions. |
| Any email whose CTA is a binary/qualifying question | **Under 75 words.** The question is the email — everything else is padding. |
| C-suite first touch (email) | 3–4 sentences. A CEO gets 100+ emails a day; brevity is a gift, not a slight. |
| VP / Director | 5–7 sentences. Direct, metrics-conscious. |
| Mid-level, technical, or complex sales where quantified agitation IS the argument | 150–250 words is fine. 250–350 only for high-ACV deals where the prospect expects a real case. |
| Default when you know nothing else | Under 150 words. |

**Cross-check:** Framework-Driven's proactive rule — flag any first email over 150 words as probably
too long — still applies as the *default*. The HAOPC long tiers are the documented exception for
mid-level/technical buyers in complex sales, not a license to write long to executives.

### CR-2: Should the first email pitch the solution?

The biggest conflict in the family.

- **Consultative says no.** Do not pitch. Do not ask for a meeting. Ask one question. The solution
  only comes after the prospect has articulated the problem, confirmed the cost, expressed desire
  for change, and revealed what they've tried.
- **HAOPC, PAS, and OPPA all say yes** — the first email includes the outcome and the proof, and
  asks for 15 minutes.

**Resolution: the CTA decides.** These are not competing; they are calibrated to different asks.

**Rule: the solution belongs in the first email if and only if the ask is the prospect's time.**
Asking for a 15-minute call without stating what they'd get out of it gives them no reason to say
yes. Outcome and proof must appear in the same email as a meeting ask.

**Rule: if the ask is a reply to a question, pitch nothing.** A binary or qualifying question
carries the email. Injecting an outcome paragraph converts it into the pitch the prospect's sales
filter was trained to catch.

**Rule: LinkedIn never pitches in the opener.** LinkedIn conditioning is brutal on anything that
smells like a pitch. On LinkedIn, use Consultative for the opener even when the eventual ask is a
call.

**The bridge between the two is QVA** (Framework-Driven Mode 1): Question → Value → Ask delivers an
insight, resource, or reframe *that is not your product*, then asks. Use QVA when you want to give
before you ask but the prospect hasn't admitted a problem yet.

**Organizational read:** Consultative's no-pitch first touch functions as a conversation opener
(stage 0). The framework emails are true first touches. If you need to justify the difference to a
team, that's the framing.

### CR-3: Subject line rules — three real disagreements

**3a. Is `quick question` a good subject line?** Framework-Driven lists `quick question` as a
*working* pattern ("looks like an actual email from a colleague"). PAS explicitly forbids it.

**Resolution: avoid it.** "Quick question" has become a widely recognized cold-outreach cliché — a
sales tell rather than a camouflage. PAS's saturation logic is the stronger argument, and it is
confirmed by Angle Bank's conditioning test. Prefer a two- or three-word internal-looking subject
that is *specific to them* (`your ATS setup`, `Berlin expansion`) over the generic `quick question`.
Confidence: **medium** — this is a saturation judgment, not a measured benchmark.

**3b. Is a literal `Re:` prefix acceptable on a cold first touch?** Framework-Driven lists
`re: Series B` under "what works" while also listing fake Re:/Fwd: under "what kills opens." That is
internally contradictory in the source.

**Resolution: never fake a thread prefix on a first touch.** A literal `Re:` or `Fwd:` on an email
with no prior thread is deceptive and is now widely recognized as a sales trick — it damages trust
before the first word. The *shared context* pattern is still good, but implement it without the
prefix: write `your Series B`, not `re: Series B`. A literal `Re:` is legitimate only inside a real
thread — a genuine reply, or your own follow-up to a sent email.

**3c. Aggressive vs internal-looking subjects.** HAOPC examples (`You're leaving $50k on the table`,
`Your LinkedIn math doesn't add up`) clash with Framework-Driven's anti-marketing approach.

**Resolution: tone and audience decide.** Aggressive benefit subjects work for bold-tone,
mid-market, outcome-led outreach where the dollar math is the hook. Internal-looking subjects work
for senior and enterprise buyers, and for any plain-tone send. Ask the user which tone they want
before writing subjects — HAOPC offers casual / professional / bold explicitly, so use that switch.

**Rules all sources agree on (hold these always):** no ALL CAPS, no emojis, no question marks, no
exclamation marks, no company name in the subject, no blog-headline numbers ("5 ways to..."), and
never fake a referral subject. Only use a named-person referral subject when the referral is real.

### CR-4: How much must you know before writing?

PAS refuses to proceed without two documents. Angle Bank refuses to proceed on thin psychographics.
HAOPC accepts pasted research and "suggests assumptions where needed." Consultative blocks on
missing product and audience docs. Framework-Driven just asks.

**Resolution: strictness follows stakes.** See the **Inputs and Strictness Gates** table above. The
one absolute: never fabricate proof, names, metrics, or referrals. All sources agree on this —
"skip the Proof section if you have no proof" and "either use a specific case study or skip proof
entirely" are the same rule stated twice.

### CR-5: Does this skill write DM copy?

Angle Bank (Mode 5) **never** writes copy — angles only. Consultative (Mode 4) writes full messages
for both email and LinkedIn DM.

**Resolution:** Mode 5 produces angles for either channel; use Mode 4 or Mode 1/3 to turn a chosen
angle into a message. Mode 5's Step C ("think through what DM naturally follows") stays
collaborative — the user stays in the driver's seat, you structure but do not write it.

---

## Core Writing Principles

These are common to every mode. Apply them always.

1. **Write like a peer, not a vendor.** The test: would a friend send this to another friend in
   business? If not, rewrite.
2. **Every sentence earns its place.** Each sentence must create curiosity, establish relevance,
   build credibility, or drive to the ask. Anything else gets cut. Read the draft aloud — the
   moment you hear yourself droning, stop and cut.
3. **Personalization must connect to the problem.** "I saw you went to MIT" followed by a pitch is
   fake personalization. Generic personalization is worse than none. The personalization has to
   connect to the reason you're reaching out.
4. **Lead with their world, not yours.** The opener is about their situation, problem, and context.
5. **One ask per email.** Don't ask them to book a call, watch a demo, read a case study, and reply
   with their timeline. The more you ask for, the less happens.
6. **Sell the outcome, not the deliverable.** "Increase demo request conversion from 2% to 8%" beats
   "I'll redesign your website." Measured in dollars, the value is obvious.
7. **Concrete beats abstract.** "Show up in their feed before your SDR does" beats "change the
   conversation before it starts." If it can't be measured or observed, cut it.

### Voice Calibration by Audience

Applies to email length, tone, and subject style regardless of mode.

| Audience | Length | Tone | Subject Style | What Works |
|----------|--------|------|---------------|------------|
| C-suite (CEO, CRO, CMO) | 3-4 sentences | Ultra-brief, peer-level, strategic | Short, vague, internal-looking | Big problem → relevant proof → one question |
| VP / Director | 5-7 sentences | Direct, metrics-conscious | Slightly more specific | Specific observation + clear business angle |
| Mid-level (Manager, Analyst) | 7-10 sentences | Practical, shows you did homework | Can be more descriptive | Specific problem + practical value + easy CTA |
| Technical (Engineer, Architect) | 7-10 sentences | Precise, no fluff | Technical specificity | Exact problem → precise solution → low-friction ask |

The higher up the org chart, the shorter the email.

### Forbidden Language

Merged from PAS's forbidden list and Angle Bank's buzzword test. Never use these, in any mode:

`leverage` · `synergy` · `solutions` · `space` · `optimize` · `streamline` · `empower` · `facilitate`
· `align` · `unlock` · `game-changer` · `move the needle` · `scale your business` · `at this time` ·
`exploring` · `considering` · `I hope this finds you well` · `I wanted to reach out` · `I'm reaching
out because` · `Quick question` (as an opener) · `Love what you're building` · `Happy to chat` ·
`Would love to connect` · `Let me know if you're interested` · any phrase that avoids naming the
actual reason you're writing

### What to Avoid

| Don't | Why it fails |
|---|---|
| "I hope this email finds you well" | Instant tell that this is templated. Cut it. |
| Opening with "My name is X and I work at Y" | They can see your name. Start with something interesting. |
| Feature dump in email 1 | Nobody cares about features when they don't trust you yet. |
| HTML templates with logos and colors | Looks like marketing, gets spam-filtered. Plain text. |
| Fake Re:/Fwd: subject lines | Deceptive. Kills trust before the first word. |
| "Just checking in" follow-ups | Adds no value, removes credibility. |
| Social proof that doesn't connect to their problem | "We work with 500 companies" means nothing without context. |
| Long-form case study in email 1 | Save it for follow-up, after they've shown interest. |
| Passive CTAs | Ask a direct question or propose a specific next step. |
| Asking for a 30–45 minute meeting in email 1 | Too high-friction. Ask for 15 minutes, or just a question. |

---

## Step-by-Step Procedure

### If writing a first touch

1. Read any context files that exist (`marketing-context.md`, `product-marketing-context.md`, `voice.md`).
2. Gather what's still missing: **the sender** (role, seniority, what they sell, real proof points),
   **the prospect** (title, company type and size, the problem they likely have, the trigger that
   makes now the right time), and **the ask** (book a call? get a reply? get a referral? what send
   volume?).
3. Choose the mode using the table below.
4. Choose the framework or angle within the mode.
5. Draft subject line, opener, body, CTA.
6. Run the pre-delivery checklist (below).
7. Deliver in the mode's output format.

**Mode selection:**

| User wants | Mode |
|---|---|
| One solid first email, or a full sequence, or performance iteration | 1 — Framework-Driven |
| Quantified, dollar-math outreach with variations to A/B test | 2 — HAOPC |
| Very short email or a DM, ask is a binary question | 3 — PAS Ultrashort |
| A question-led opener with no pitch, or handling a reply | 4 — Consultative |
| Raw angle ideas, not finished copy | 5 — Angle Bank |

### If building a sequence

1. Start with the first email (above).
2. Plan a **different angle** for each follow-up — never a nudge.
3. Set the gap cadence (below).
4. Write each follow-up with a **standalone hook** that doesn't require reading previous emails.
5. End with a breakup email.
6. Deliver: full sequence with send gaps, subject line per email, and one line on what each email does.

### If iterating from performance data

1. Review the current sequence and the data (open rate, reply rate).
2. **Diagnose:** low open rate = subject lines. Opens but no replies = body. Replies but wrong
   outcomes = CTA.
3. Rewrite the underperforming element only. Don't rewrite what's working.
4. Deliver revised emails + diagnosis + one test recommendation.

Optionally run the quality analyzer over the sequence for objective signals — word count, reading
level, personalization density, CTA clarity, spam-trigger words, and a 0–100 score:

```bash
python3 scripts/email_sequence_analyzer.py sequence.json     # or pipe JSON in
```

Input is a JSON array of `{"email": 1, "subject": "...", "body": "..."}`. Stdlib only.

### Pre-Delivery Checklist

Run before delivering anything. Fix every failure.

- [ ] Word count matches the CR-1 length rule for this audience and ask — **counted, not estimated**
- [ ] First line is about the prospect, not about the sender
- [ ] One ask only. No stacked CTAs
- [ ] Personalization connects to the problem, not to a random fact
- [ ] No abstract statements — every sentence names a concrete fact, action, or consequence
- [ ] No transition filler ("That's why", "This is where we come in", "The good news is")
- [ ] No forbidden language (see list above)
- [ ] "You" appears more than "we" or "I"
- [ ] CTA is direct and specific — a binary question, or a concrete low-friction ask
- [ ] Subject line: no caps, no emoji, no question mark, no exclamation mark, no faked thread prefix
- [ ] Proof section present **only** if the proof is real. Fabricated proof is a hard failure.

---

## Follow-Up Strategy

Most deals happen in follow-ups. Most follow-ups are useless. The difference is whether the
follow-up adds value or just creates noise. Full email-by-email templates and the angle rotation
guide are in [`references/follow-up-playbook.md`](references/follow-up-playbook.md).

### Cadence

| Email | Label | Day | Gap | Purpose |
|-------|-------|-----|-----|---------|
| 1 | First touch | Day 1 | — | Lead with their world, establish relevance |
| 2 | New angle | Day 4 | +3 | Different problem angle or social proof |
| 3 | Value add | Day 9 | +5 | Resource, insight, or data point |
| 4 | Direct question | Day 16 | +7 | Cut through with a plain, direct ask |
| 5 | Reverse / referral | Day 25 | +9 | Ask for referral to the right person |
| 6 | Breakup | Day 35 | +10 | Close the loop, leave the door open |

Gaps increase over time — persistent, not desperate. Six emails is the upper limit for most cold
outreach; 4–5 is more practical for volume prospecting; 8 is defensible only for true ABM.

### Follow-Up Rules

**Each follow-up needs a new angle.** Rotate through: new evidence (case study, data point, recent
result) · a different pain point in their world · a related insight about their industry or tech
stack · a plain direct question · a reverse/referral ask.

**Never "just check in."** "Just following up to see if you had a chance to read my last email" is a
waste of both people's time. If you have nothing new to add, don't send the email.

**Never reference all previous emails.** Each follow-up stands alone. The prospect doesn't remember
your earlier emails. Don't make them scroll.

**Never put two heavy asks back to back.** The cadence above alternates give and ask on purpose.

### The Breakup Email

The last email closes the loop professionally, and often generates the highest reply rate of the
whole sequence — people don't like unanswered threads. Signal clearly that it's the last one, leave
the door open, offer one final path (reply, referral, or reconnect later), and keep it under five
sentences. No passive aggression, no fake urgency, no asking why they didn't reply.

> I'll stop cluttering your inbox after this one.
>
> If [problem] ever becomes a priority, happy to pick this back up — just reply here and I'll be there.
>
> If there's someone else at [Company] who owns this, a name would be genuinely helpful.
>
> Either way, good luck with [what's relevant to them].

---

## Handling Replies

Only **Mode 4 (Consultative)** does this. Full decision tree, examples, red flags, and success
indicators are in [`references/response-framework.md`](references/response-framework.md).

### Step 1 — Classify the response

| Type | Signals |
|---|---|
| **A — Engaged** | Answered with detail, revealed a pain point, asked a question back, open/curious tone |
| **B — Minimal** | Short answer with no elaboration, redirected you elsewhere, vague interest |
| **C — Not interested** | Direct rejection, happy with current state, no problem exists |
| **D — New direction** | Named a different problem than you asked about, multiple challenges, unexpected pain |

### Step 2 — Respond by type

- **A — Engaged:** validate → ask a quantifying question → explore what they've tried → understand
  the cost. **Still no pitch.** Keep digging.
- **B — Minimal:** make it easier to answer (offer multiple choice) → reframe more specifically →
  give brief context → offer an easy out.
- **C — Not interested:** exit gracefully, leave the door open, provide value with no expectation if
  you have something relevant, end cleanly. **Do not send more follow-ups.**
- **D — New direction:** follow the new thread, validate it, ask about *this* problem instead, let
  them lead. Even if your product doesn't solve it directly, keep exploring — they may reveal a
  problem that does connect, and you're building trust by caring about their priorities.

### Step 3 — The four gates before you present your solution

Only introduce your product when the prospect has done **all four**:

1. Articulated a specific problem
2. Confirmed it's costing them (time, money, clients, opportunity)
3. Expressed desire for it to be better
4. Revealed what they've tried and how it failed — or why they haven't tried

**Transition pattern — frame the solution in THEIR words, never your features:**

> So if I'm hearing you right, you need [their problem, in their words].
>
> That's actually what we help with. [One sentence connecting your solution to the pain they named.]
>
> Worth 15 minutes to show you how [the specific outcome they mentioned]?

### Edge cases

- **"What do you do?"** — brief outcome-focused answer, then immediately redirect with a question.
- **Pricing or demo asked before pain discovery** — acknowledge, say you want to make sure it's
  relevant first, ask one qualifying question.
- **Ghosted after real engagement** — ONE follow-up after 3–5 days, reference the exchange, provide
  value, give them an out. Do not send a second.
- **"Not right now"** — respect the timing, ask what would make the timing right, set an expectation
  for when you'll circle back.
- **Passed to someone else** — reference the referral, then start fresh discovery with the new
  person. Never open with a pitch.

---

## Deliverability

A great email sent from a flagged domain never lands. Get this right before worrying about copy.
Full stack, DNS records, warmup schedule, platform limits, blacklist recovery, and legal requirements
are in [`references/deliverability.md`](references/deliverability.md).

The essentials:

- **Dedicated sending domain** — never send cold email from your primary domain.
- **SPF, DKIM, and DMARC** all configured and passing. Verify with mail-tester.com (aim for 9/10+).
  Only one SPF record per domain.
- **Warm up new domains** — roughly 4–6 weeks, starting around 5–10/day and ramping to volume.
- **Plain text, or minimal HTML.** Heavy HTML triggers filters and looks like marketing.
- **One link max per email.** Include a working opt-out — legally required (CAN-SPAM, GDPR, CASL,
  PECR) and good for reputation.
- **Sending limits** — stay under 100–200/day per domain until reputation is established.
- **Bounce rate under 2%.** Above 5% is dangerous. Verify lists before importing. Never buy lists —
  purchased lists carry spam traps, and one trap hit can blacklist the domain.

---

## Proactive Triggers

Surface these without being asked:

- **Draft opens with "My name is", "I'm reaching out because", or "I hope this finds you well"** →
  dead-on-arrival opener. Flag it and offer one that leads with their world.
- **First email over 150 words** (and the ask isn't a complex mid-level/technical sale) → flag the
  word count and offer to trim to the CR-1 length.
- **No personalization beyond first name** → templated feel will hurt reply rates. Ask what trigger
  or signal they can work with.
- **Follow-up says "just checking in" or "circling back"** → useless. Ask what new angle or value
  belongs at that touchpoint.
- **HTML email template** → recommend plain text. Better deliverability, less marketing-blast feel.
- **CTA asks for a 30–45 minute meeting in email 1** → too high-friction. Recommend 15 minutes, or a
  question first.
- **Proof that isn't theirs** ("we've helped hundreds of companies") → either make it specific and
  real, or delete the Proof section entirely.
- **Subject line has a question mark, emoji, ALL CAPS, or a faked Re:/Fwd:** → rewrite per CR-3.

---

## Output Formats

| Asked for | Deliver |
|---|---|
| A cold email | First-touch email + 2–3 subject line variants + brief rationale for the structure |
| Variations to test | 3 emails with different hooks (primary / alternative / contrarian) + 3–5 subject lines |
| An ultrashort email or DM | 2 PAS variations under 75 words, each with a binary-question CTA and an under-8-word subject |
| A sequence | 5–6 emails with send gaps, a subject line each, and one line on what each email does |
| Follow-ups only | Emails 2–6 with unique angles each + breakup email |
| An angle bank | Numbered angles in the Angle Bank format, each with `Why it works:` and `Opens:` lines |
| Critique of a draft | Line-by-line assessment + rewrite + the reason for each change |
| A reply to a prospect | Response analysis (type A/B/C/D) + recommended reply ready to send + whether to keep exploring or transition |
| Sequence performance fix | Diagnosis of where it breaks (subject / body / CTA) + specific rewrites + one test |

Every deliverable starts with the bottom line, and every recommendation carries a confidence tag:
**verified** / **medium** / **assumed**.

---

## Confidence & Unverified Claims

Stated plainly, because most of this discipline is practitioner consensus rather than measured data.

**High confidence — internally coherent, operationally executable, and consistent across sources:**
- The five core writing principles, the forbidden language list, and the What to Avoid table. All
  sources independently converge on these.
- One ask per email, one question, one proof point, per email.
- Never fabricate proof, names, metrics, or referrals.
- The reply classification (A/B/C/D) and the four gates before presenting a solution — coherent,
  self-contained, and executable as written.
- Deliverability essentials (SPF/DKIM/DMARC, dedicated sending domain, warmup, plain text, list
  verification, opt-out). These are standard, widely documented practice.
- The 12 angle territories' *psychological mechanisms*. The named theories (self-discrepancy, benign
  violation, cognitive dissonance, Zeigarnik, Loewenstein's information gap, social identity,
  prospect theory, descriptive vs. injunctive norms, BAS/BIS, self-determination) are real
  frameworks correctly applied. Note that "correctly applied to cold outreach" is an
  interpretation, not something the theories themselves validate.

**Medium confidence — defensible and usable, but treat as heuristics:**
- **All specific length and cadence numbers.** The 75-word cap, the 150-word default, the 250–350
  long tier, the Day 1/4/9/16/25/35 cadence, the warmup ramp, and the 100–200/day limit are
  practitioner heuristics. None are backed by a benchmark in any source, and none are validated
  here. Use them as guardrails and as a common vocabulary for A/B tests — not as proven optima.
- **CR-3a, the "quick question" verdict.** The saturation argument is strong and two sources agree,
  but this is a judgment about how a cliché has aged, not a measured result. If the user has
  historical data showing `quick question` still works for their audience, their data wins.
- **The breakup email generating the highest reply rate.** Asserted in two sources. Plausible and
  widely repeated in sales practice; unverified by anything in these files.
- **Warmup tools (Lemwarm, Warmup Inbox, Mailreach) being worth it for new domains.** Asserted in
  the deliverability guide; no comparative data given.
- **Voice calibration table** (C-suite 3–4 sentences etc.). Directionally sound, widely followed,
  not measured here.

**Low confidence — flagged, do not present as fact:**
- **Every specific dollar figure in the examples** ("$75k–150k in pipeline per month", "$200k–250k/yr
  for outbound pipeline", "3x more pipeline"). These are illustrative math from the HAOPC source's
  influencer-marketing examples, NOT benchmarks. Never carry them into a real email as though they
  were the sender's numbers — replace them with the user's own math.
- **Platform sending limits** (Google 500/day, Microsoft 10,000/day, etc.). Provider policies change
  frequently; verify against current provider documentation before quoting.
- **Plaintext strictly outperforming HTML in deliverability.** Directionally well supported, but
  deliverability is multivariable and the claim is stated more confidently than the evidence in
  these files supports.
- **The Chris Do / Blair Enns attributions.** Several ideas in
  [`references/outreach-psychology.md`](references/outreach-psychology.md) are attributed to
  specific people from a transcript-style source ("Kevin Kelly's concept", "Chris explains"). The
  ideas are useful and standalone-valid regardless of attribution, but the attributions themselves
  are secondhand and unverified here. Cite the idea, not the name, unless the user asks.

**If a factual claim about cold email performance genuinely matters to the user's decision**, check
**email-marketing-knowledge** (consolidated, data-backed email benchmarks) before asserting it.

---

## Related Skills

- **email-automation-sequence** — lifecycle, nurture, onboarding, re-engagement, and drip sequences
  to opted-in subscribers. The complement to this skill: they own post-opt-in, we own pre-opt-in.
- **email-marketing-knowledge** — data-backed email marketing knowledge base and industry
  benchmarks. Use to verify any deliverability or performance claim with real numbers.
- **icp-profiling** — builds the psychographic ICP profiles that Mode 3 (PAS) and Mode 5 (Angle
  Bank) consume as required inputs.
- **sales-collateral** — decks, one-pagers, objection-handling docs, demo scripts, playbooks. We get
  the meeting; they arm the rep who runs it.
- **presales-rfp** — RFP/RFI responses, competitive feature matrices, POC planning.
- **revops-analysis** — pipeline health, forecasting, lead scoring and routing, CRM automation. Owns
  what happens to the meetings this skill books.
- **content-strategy** — plans the guides, benchmarks, and resources your follow-up value-add
  emails link to.
- **copy-editing** — line-level editing of existing marketing copy (not outreach).
- **content-humanization** — de-roboticizing AI-generated longform content.
- **brand-voice-profiling** — builds the `voice.md` this skill reads for sender voice.
