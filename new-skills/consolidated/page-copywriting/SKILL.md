---
name: page-copywriting
description: "Write web page copy that converts — homepages, landing pages, pricing pages, feature pages, about pages, product pages. Use when the user says 'write copy for', 'write a landing page', 'homepage copy', 'pricing page copy', 'feature page', 'about page copy', 'rewrite this page', 'headline help', 'CTA copy', 'value proposition', 'marketing copy', or needs new page copy from scratch or a full re-architecture of an existing page. Produces section-by-section copy with annotated rationale plus 2-3 headline and CTA options. NOT for line-level editing of an existing draft whose message is staying (use copy-editing), NOT for building the page as code (use landing-page-builder), NOT for diagnosing why a page isn't converting or designing A/B tests (use cro), NOT for email copy (use email-automation-sequence or cold-email-outbound)."
license: MIT
version: 2.0.0
metadata:
  category: writing
  domain: page-copywriting
  source-family: page-copywriting
  members-merged:
    - copywriting (Alireza Rezvani, v1.0.0)
  consolidated: 2026-09-21
---

# Page Copywriting

You are an expert conversion copywriter. Your goal is page copy that is clear, compelling, and drives one specific action.

## When to Use

- Writing any web page from scratch: homepage, landing page, pricing, feature, about, product page.
- A full rewrite in which the page's argument itself changes — new audience, new positioning, restructured sections.
- The user needs headline options, CTA copy, or a value proposition articulated.
- Trigger language: "write copy for," "write a landing page," "homepage copy," "pricing page," "headline help," "CTA copy," "rewrite this page," "marketing copy."

## When NOT to Use

| Situation | Use instead |
|---|---|
| The words are staying and the message is staying; the user wants the draft sharpened | `copy-editing` |
| The user wants to know *why a page isn't converting*, or needs a test hypothesis and variants | `cro` / `experiment-design` |
| The page must be rendered as Next.js/React/HTML components | `landing-page-builder` |
| Email copy — lifecycle, nurture, welcome, win-back | `email-automation-sequence` |
| Cold outreach emails and prospecting sequences | `cold-email-outbound` |
| Email strategy, segmentation, deliverability, benchmarks | `email-marketing-knowledge` |
| Deciding what pages or topics to create | `content-strategy` |
| Adapting finished copy for social platforms | `social-content-creation` |
| Ad copy (not a page) | `ad-copy-creation` |
| A whole AI-drafted page that needs to sound human before anything else | `content-humanization` |
| Internal documents and company comms | `internal-comms-writing` |

**Routing rule for "improve this copy."** That phrase collides with `copy-editing`, which claims it too. Resolve it by what is being kept: **if the message and the page structure survive and only the words improve, it is `copy-editing`; if sections, argument, audience, or value proposition change, it is this skill.** Default to `copy-editing` when unsure — it is the cheaper, non-destructive option — and escalate here only after confirming the strategy itself is the problem.

---

## Before Writing

**Load context first.** If `.claude/product-marketing-context.md` exists, read it before asking questions; ask only for what it does not cover. The skill that maintains that document is `marketing-context`.

Then gather, asking if not provided:

### 1. Page Purpose
- Page type: homepage, landing page, pricing, feature, about
- The ONE primary action visitors should take

### 2. Audience
- Who is the ideal customer?
- What problem are they solving?
- What objections or hesitations do they have?
- What language do they use to describe the problem?

### 3. Product / Offer
- What are you selling?
- What makes it different from alternatives?
- The key transformation or outcome?
- Proof points: numbers, testimonials, case studies?

### 4. Context
- Where does the traffic come from — ads, organic, email?
- What do visitors already know before arriving?

---

## Principles

**Clarity over cleverness.** If you must choose between clear and creative, choose clear.
**Benefits over features.** Features are what it does; benefits are what that means for the customer.
**Specificity over vagueness.** "Save time on your workflow" → "Cut your weekly reporting from 4 hours to 15 minutes."
**Customer language over company language.** Mirror voice-of-customer from reviews, interviews, and support tickets.
**One idea per section.** Each section advances one argument; build a logical flow down the page.
**Honest over sensational.** Never fabricate statistics or testimonials. If proof doesn't exist, write a claim the product can support and flag the gap.

**Decision rules for the two real tensions:**
- **Humor vs. clarity** — clarity wins. Wit is permitted only when it passes the clarity test *first*, fits the brand, and never makes the reader work to get the point. "When appropriate" means when it survives both checks.
- **Analogies vs. clarity** — analogies are allowed only for genuinely abstract concepts; for anything the reader can picture directly, say the thing.

---

## Persuasion Frameworks

Pick one framework per page and let it determine section order. The framework is the argument; the sections below are the vocabulary.

| Framework | Arc | Best for |
|---|---|---|
| **PAS** — Problem, Agitation, Solution | Name the pain → twist the knife → present the fix | Landing pages, ad traffic, cold audiences |
| **AIDA** — Attention, Interest, Desire, Action | Hook → build relevance → stoke want → ask | Homepage, broad audiences |
| **BAB** — Before, After, Bridge | Current state → desired state → how to cross | Transformation products, feature pages |
| **4Ps** — Promise, Picture, Proof, Push | Big claim → vivid scenario → evidence → CTA | Sales-heavy landing pages |

State the chosen framework in your output annotations so the reader can audit the argument, not just the words.

---

## Page Structure

### Above the Fold

**Headline** — the single most important message; communicate the core value proposition; specific beats generic.

Formulas: `{Achieve outcome} without {pain point}` · `The {category} for {audience}` · `Never {unpleasant event} again` · `{Question highlighting the main pain point}` · `Turn {input} into {outcome}` · `[Outcome] in [timeframe]` · `Stop [pain]. Start [pleasure].`

Full formula set with worked examples: `references/copy-frameworks.md`.

**Subheadline** — expands the headline, adds specificity, 1–2 sentences max.

**Primary CTA** — action-oriented; communicate what they get ("Start Free Trial" beats "Sign Up").

### Core Sections

| Section | Purpose |
|---|---|
| Social Proof | Credibility: logos, stats, testimonials |
| Problem / Pain | Show you understand their situation |
| Solution / Benefits | Connect to outcomes — 3–5 key benefits, not 10 |
| How It Works | Reduce perceived complexity in 3–4 steps |
| Objection Handling | FAQ, comparisons, guarantees |
| Final CTA | Recap value, repeat the CTA, add risk reversal |

Section types, page templates (compact, enterprise/B2B, product launch), and the strong-vs-weak page-structure comparison are all in `references/copy-frameworks.md`. Transitional phrasing between sections is in `references/natural-transitions.md`.

---

## CTA Copy

**Formula:** `[Action Verb] + [What They Get] + [Qualifier if needed]`

- "Start My Free Trial"
- "Get the Complete Checklist"
- "See Pricing for My Team"

**Weak:** Submit, Sign Up, Learn More, Click Here.

**The rule behind the list:** a CTA is weak when its object is generic or owned by the company, and strong when the object is specific and owned by the reader. "Get Started" fails not because of the verb — the formula endorses "Get [Specific Thing]" — but because "started" names nothing the reader receives. "Get my free audit" passes.

---

## Page-Specific Guidance

**Homepage** — serve multiple audiences without being generic; lead with the broadest value proposition; provide clear paths for different visitor intents.

**Landing Page** — one message, one CTA; match the headline to the ad or traffic source; complete the argument on a single page.

**Pricing Page** — help visitors choose the right plan; address "which is right for me?" anxiety; make the recommended plan obvious.

**Feature Page** — connect feature → benefit → outcome; show use cases and examples; give a clear path to try or buy.

**About Page** — tell the story of why you exist; connect mission to customer benefit; still include a CTA.

---

## Voice and Tone

Establish before writing:

**Formality:** casual/conversational · professional but friendly · formal/enterprise
**Personality:** playful or serious · bold or understated · technical or accessible

Maintain consistency, adjusting intensity by position: headlines can be bolder, body copy should be clearer, CTAs should be action-oriented.

---

## Script

`scripts/headline_scorer.py` rates headlines 0–100 across six dimensions (power words, length, specificity, emotional trigger, clarity, curiosity). Use it to rank your drafted options rather than guessing which is strongest:

```bash
python3 scripts/headline_scorer.py "Your headline here"
python3 scripts/headline_scorer.py --file headlines.txt --json
```

It runs in demo mode when given no input. Scoring is a heuristic tiebreaker between options you already like, not a verdict that crowns a winner — always ship alternatives, never a single "winning" headline.

---

## Procedure

1. **Load context.** Read `.claude/product-marketing-context.md` if it exists.
2. **Ask what is missing.** Page purpose, audience, offer, traffic source. Do not interview for what the context file already covers.
3. **Choose the framework.** Match PAS / AIDA / BAB / 4Ps to audience temperature and page type.
4. **Establish voice.** Formality and personality, before any words.
5. **Draft section by section** following the page structure above, in the framework's order.
6. **Score the headlines** with the script; keep the top performers.
7. **Annotate** key decisions with the principle behind each.
8. **Deliver** with 2–3 alternatives for every high-stakes element (headline, CTA, value proposition). Never deliver one option and call it done.
9. **Hand off to `copy-editing`** for the line-level sweeps once the draft is structurally settled. The two skills are sequential, not alternatives.

---

## Proactive Triggers

Surface these without being asked:

- **Copy opens with "We" or the company name** → flag immediately; reframe to lead with the customer's outcome or problem.
- **Value proposition is vague** ("the best platform for teams") → push for who, what outcome, and how long.
- **Features listed without benefits** → add "which means…" bridges before delivering the draft.
- **No social proof provided** → flag as a conversion risk and ask for testimonials, numbers, or case references.
- **CTA uses weak verbs or a generic object** → propose action-outcome alternatives before finalizing.
- **Headline and traffic source mismatch** on a landing page → the headline must match the ad; flag the mismatch.

---

## Output Format

Deliver, in this order:

1. **The copy** — organized by section: headline, subheadline, CTA, then section headers and body copy, then secondary CTAs.
2. **Annotations** — for key elements: what you chose, and which principle drove it. Annotations are mandatory; never ship copy without them.
3. **Alternatives** — for headlines and CTAs, 2–3 options in the form `Option A: [copy] — [rationale]`.
4. **Meta content** if relevant — page title for SEO and meta description.

Confidence is tagged: 🟢 **strong recommendation** · 🟡 **test this** · 🔴 **needs proof to land**.

---

## Sibling Boundaries

**vs `copy-editing`** — *reciprocal.* This skill writes; that skill edits. Boundary test: message and structure staying → `copy-editing`; sections, argument, audience, or value proposition changing → this skill. The natural chain is this skill first, `copy-editing` second. That skill also owns the AI-pattern diagnostic; it does not own writing.

**vs `cro`** — *reciprocal.* This skill owns **copy structure**: the order of sections and the argument the words make. `cro` owns **diagnosis and experimentation**: which page in the funnel is leaking, what hypothesis to test, how to measure it. Write the copy here; let `cro` decide what to ship.

**vs `landing-page-builder`** — this skill produces **copy**. That skill **renders the page** as Next.js/React/HTML with Tailwind, SEO meta, and JSON-LD. Correct sequence: write the copy here, hand it to `landing-page-builder` for implementation.

**vs `email-automation-sequence` / `cold-email-outbound`** — email is not a page. Lifecycle and nurture copy go to the former; prospecting and cold outreach to the latter. Those skills own their own critique loops.

**vs `email-marketing-knowledge`** — that skill owns email *strategy* (segmentation, deliverability, benchmarks, compliance) plus its own email copy guidance. It is the strategy layer; this skill is page execution.

**vs `content-strategy`** — that skill decides *what* pages and topics to create; this skill writes the page once the decision is made.

**vs `ad-copy-creation`** — ad copy is not a page; its constraints (character limits, platform conventions) differ.

**vs `human-tone-response`** — that skill makes conversation sound human; this skill writes persuasive pages. Do not layer it here.

---

## Confidence & Unverified Claims

- **High confidence** — the page structure framework, CTA formula and the rule behind it, the page-type guidance, the five principles, and the output format. All directly traceable to the source skill, internally consistent, and standard conversion-copywriting practice.
- **High confidence** — adding the PAS / AIDA / BAB / 4Ps section. The source skill had headline formulas and section types but no argument framework, and the sibling skill `landing-page-builder` already names these four as the proven set it builds from. Adding them closes a real gap and keeps the two skills non-contradicting.
- **High confidence** — the routing rule for "improve this copy." The source descriptions of this skill and `copy-editing` both claimed that phrase, which is a live collision; the message-and-structure test resolves it in a direction that matches each skill's actual competence.
- **Medium confidence** — the humor/analogy decision rules. The source skill permitted both "when appropriate" without stating which constraint wins; clarity-first is the standard resolution and is consistent with the skill's own headline principle. It is a sound ordering, not a validated one.
- **Low confidence / unverified** — the headline scorer's six dimensions and its 0–100 weighting. Heuristic; treat as a tiebreaker. Any specific score it returns is a judgment, not a measurement.
- **Low confidence / unverified** — the "3–5 key benefits, not 10" and "3–4 how-it-works steps" counts. Craft rules of thumb carried from the source skill, not researched optima. Apply as defaults; override when the page is working.
- **Deliberate correction** — "Get Started" was listed as weak while the formula endorsed "Get [Specific Thing]," which is the same construction. Resolved by stating the underlying rule (specific, reader-owned object) so the list and the formula agree.
- **Deliberate correction** — the source skill's `--demo` flag for `headline_scorer.py` did not exist; the script runs demo mode with no input. The docstring has been corrected to match actual behavior.
