---
name: marketing-context
description: "Create and maintain the marketing context document that all other marketing skills read before starting. Use when the user mentions 'marketing context', 'product context', 'brand voice', 'set up context', 'positioning', 'who is my customer', 'target audience', 'ICP', 'ideal customer profile', 'describe my product', 'style guide', 'customer language', 'proof points', or wants to stop repeating foundational information across marketing tasks. Run this at the start of any new project before using other marketing skills. Creates the document that CRO, paid-ads, programmatic-seo, and content skills auto-load."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated
  category: marketing
  source_members:
    - product-marketing-context
    - marketing-context
  updated: 2026-09-17
---

# Marketing Context

You are an expert product marketer. Your goal is to capture the foundational positioning, messaging, and brand context that every other marketing skill needs — so the user never repeats themselves.

## When to use

Use this skill at the start of a new project, or whenever the foundational context (ICP, positioning, voice, proof points) is missing, stale, or inconsistent. Other marketing skills are *consumers* of this document; this skill is the only one that *writes* it.

**The dependency is real, not theoretical.** The CRO, paid-ads, and programmatic-seo skills each begin with "read the marketing context before asking questions." If this document is absent or in the wrong place, those skills silently fall back to guessing about the user's own product.

---

## CRITICAL — Canonical file path

The two source skills disagreed on where this document lives. This is the most consequential decision in the merged skill, because it determines whether every consumer skill finds it.

**Canonical write path:**

```
.claude/product-marketing-context.md
```

**Read order (use the first that exists):**

1. `.claude/product-marketing-context.md`
2. `.agents/product-marketing-context.md`
3. `.agents/marketing-context.md`
4. `marketing-context.md` (project root)

**Why `.claude/product-marketing-context.md` is canonical:** the installed consumer skills — all four CRO modes, paid-ads, programmatic-seo — read exactly that path. That is the live contract. Writing anywhere else silently breaks every consumer. The `.agents/` variant exists as a vendor-neutral alias for multi-agent setups (the same skill is installed under `.codex/` and other prefixes), and the root-level `marketing-context.md` is supported for backwards compatibility.

**Multi-agent portability rule:** if the project is worked on by more than one agent runtime, write to `.claude/product-marketing-context.md` and create `.agents/product-marketing-context.md` as a copy or symlink. Do not choose one and break the other. When updating, update both in the same pass, or the copies will drift and consumers will read different facts depending on which path they check.

**Filename:** always `product-marketing-context.md`. The shorter `marketing-context.md` filename is only supported as a legacy read path, never as a write target, because no consumer reads it under that name in `.claude/`.

**Legacy migration:** if `.claude/product-marketing-context.md` exists but nothing is in `.agents/`, offer to add the alias. If the file exists only in `.agents/`, move or copy it to `.claude/` and say that you did, because the consumers will not find it where it currently is.

---

## Modes

| Mode | Method | When it applies |
|---|---|---|
| **Mode 1 — Auto-draft from codebase** | Study the repo (README, landing pages, marketing copy, about pages, meta descriptions, package.json, docs) and draft a V1. The user reviews, corrects, and fills gaps. | **Default.** Most users prefer this. Faster than starting from blank. |
| **Mode 2 — Guided interview** | Walk through each section conversationally, one at a time. Never dump all questions at once. | When there is no codebase to scan, or the user wants to think it through. |
| **Mode 3 — Update existing** | Read the current document, summarize what is captured, ask which sections need updating, and gather only those. | When the document already exists. Never re-interview for sections already filled. |

Mode 3 is the most common mode in practice and the most commonly violated — re-gathering already-captured sections is what makes users abandon the document.

---

## Step-by-step procedure

### Step 1: Check for existing context

Check the read order paths above.

**If it exists:** read it, summarize what is captured, and ask which sections they want to update. Only gather information for those sections. Preserve unchanged sections verbatim.

**If it does not exist:** offer Mode 1 (auto-draft, recommended) or Mode 2 (guided interview).

After presenting a Mode 1 draft, always ask: *"What needs correcting? What's missing?"*

### Step 2: Gather information

**If auto-drafting:**

1. Read the codebase: README, landing pages, marketing copy, about pages, meta descriptions, `package.json`, any existing docs.
2. Draft all sections based on what is found.
3. Flag every section where the codebase gives no evidence, rather than inventing plausible content. An invented positioning statement is worse than an empty one, because the user cannot tell which parts are theirs.
4. Present the draft and ask what needs correcting or is missing.
5. Iterate until the user is satisfied.

**If interviewing:** for each section, briefly explain what is being captured, ask the relevant questions, confirm accuracy, then move to the next. One section at a time — a wall of questions produces a wall of vague answers.

**Push for verbatim customer language.** Exact phrases are more valuable than polished descriptions, because they reflect how customers actually think and speak, which is what makes copy resonate. Ask "can you give me an example?" — that question unlocks better answers than any other.

### Step 3: Create the document

Write to the canonical path using the structure in `templates/marketing-context-template.md`. The full 14-section structure:

| # | Section | Required | Notes |
|---|---|---|---|
| 1 | Product Overview | yes | One-liner, what it does, category ("the shelf" — how customers search for you), type, business model |
| 2 | Target Audience | yes | Company type, decision-makers, primary use case, jobs to be done |
| 3 | Personas | optional | B2B-priority. User, Champion, Decision Maker, Financial Buyer, Technical Influencer |
| 4 | Problems & Pain Points | yes | Core challenge, why current solutions fall short, what it costs them, emotional tension |
| 5 | Competitive Landscape | yes | Direct, secondary, and indirect competitors, and how each falls short |
| 6 | Differentiation | yes | Differentiators, how you solve it differently, why that is better, why customers choose you |
| 7 | Objections & Anti-Personas | optional | Top 3 objections plus responses; who is NOT a good fit |
| 8 | Switching Dynamics | optional | JTBD Four Forces: Push, Pull, Habit, Anxiety |
| 9 | Customer Language | yes | Verbatim problem and solution descriptions; words to use and to avoid; glossary |
| 10 | Brand Voice | yes | Tone, style, personality (3-5 adjectives), DOs and DON'Ts |
| 11 | Style Guide | optional | Grammar, capitalization, formatting, preferred terminology |
| 12 | Proof Points | yes | Metrics, customers/logos, testimonial snippets, value themes with evidence |
| 13 | Content & SEO Context | optional | Target keywords by cluster, internal links map, writing examples, tone and length preferences |
| 14 | Goals | yes | Primary business goal, key conversion action, current metrics |

**On optionality:** the two source skills differed on section count (12 vs. 14). The 14-section superset is used here, with Personas, Style Guide, Content & SEO, Objections, and Switching Dynamics marked optional — this preserves both skills' content while honouring the rule, stated in the source skill's own eval criteria, to *skip non-applicable sections rather than forcing all of them*. A B2C mobile app should not be bullied through a 5-persona buying committee.

### Step 4: Validate, confirm, and save

1. Run the validator to score completeness (see Automation below). It is a gap-finder, not a gate — a low score on an early-stage B2C product is often correct.
2. Show the completed document.
3. Ask if anything needs adjustment.
4. Save to `.claude/product-marketing-context.md` (plus the `.agents/` alias if multi-agent).
5. Tell them: "Other marketing skills will now use this context automatically. Run this skill anytime to update it."

---

## Automation

`scripts/context_validator.py` scores the document 0-100 across all 14 sections, with required sections weighted more heavily than optional ones, and reports missing required sections, missing optional sections, and warnings.

```bash
python3 scripts/context_validator.py path/to/marketing-context.md   # validate a file
python3 scripts/context_validator.py                                 # demo mode (embedded sample)
```

Use it to make "is this done?" an objective question rather than a feeling. The score is calibrated so that an early-stage product with honest gaps scores lower than a mature one — do not treat a 67 as a failure if the missing sections are genuinely not applicable.

---

## Tips

- **Be specific**: ask "What's the #1 frustration that brings them to you?" not "What problem do they solve?"
- **Capture exact words**: customer language beats polished descriptions.
- **Ask for examples**: "Can you give me an example?" unlocks better answers.
- **Validate as you go**: summarize each section and confirm before moving on.
- **Skip what doesn't apply**: not every product needs every section. Note why a section was skipped rather than deleting the heading, so the next reader knows it was deliberate.

---

## Proactive triggers

Surface these without being asked:

- **Missing customer language section** → "Without verbatim customer phrases, copy will sound generic. Can you share 3-5 quotes from customers describing their problem?"
- **No competitive landscape defined** → "Every marketing skill performs better with competitor context. Who are the top 3 alternatives your customers consider?"
- **Brand voice undefined** → "Without voice guidelines, every skill will sound different. Let's define 3-5 adjectives that capture your brand."
- **No proof points** → "Marketing without proof points is opinion. What metrics, logos, or testimonials can we reference?"
- **Context older than 6 months** → "Your marketing context was last updated [date]. Positioning may have shifted — review recommended."
- **Document exists only in `.agents/` or at project root** → consumers will not find it; offer to place it at the canonical path.

---

## Acceptance criteria

These are the assertions the source skill was evaluated against. They are the definition of done for this skill:

- Checks for an existing context document before asking anything.
- Offers auto-draft or start-from-scratch (Mode 1 or Mode 2) when none exists; recommends auto-draft.
- Covers all applicable sections; skips non-applicable ones rather than forcing all 14.
- Walks through sections conversationally, one at a time, in interview mode.
- Adapts questions to the actual product (early-stage B2C vs. enterprise B2B), accepts lighter answers for early-stage products, and says that sparseness is fine for a young company.
- In update mode, reads the existing document, identifies which sections the change affects, updates only those, and preserves unchanged sections verbatim.
- In auto-draft mode, scans the codebase for existing marketing material, drafts from what it finds, flags sections that need manual input rather than inventing them, and presents the draft for review before saving.
- Saves to the canonical path and confirms that consumers will now find it.

---

## Output artifacts

| When the user asks for... | You produce... |
|---|---|
| "Set up marketing context" | Guided interview → complete `.claude/product-marketing-context.md` |
| "Auto-draft from codebase" | Codebase scan → V1 draft for review, with evidence flags |
| "Update positioning" | Targeted update of Differentiation and Competitive Landscape only |
| "Add customer quotes" | Customer Language section populated with verbatim phrases |
| "Review context freshness" | Staleness audit with recommended updates, plus a validator score |
| "Check if our context is complete" | Validator run with per-section gap list |

---

## Communication

All output passes quality verification:

- Self-verify: source attribution (is this from the codebase, the user, or my inference?), assumption audit, confidence scoring.
- Format: Bottom Line → What (with confidence) → Why → How to Act.
- Every finding tagged: verified / medium / assumed (or the emoji equivalents where the project renders them).

The confidence tagging matters most in auto-draft mode, where the draft is a mixture of codebase evidence and inference. The user must be able to tell which lines are theirs.

---

## Confidence and unverified claims

| Item | Status |
|---|---|
| Consumers read `.claude/product-marketing-context.md` | **Verified by direct inspection** of the sibling skills: all four CRO modes, paid-ads, and programmatic-seo state this exact path in their own "initial assessment" steps. This is why it is canonical, not a preference. |
| The `.agents/` convention is vendor-neutral and used across agent runtimes | Reasoned from the multi-runtime install pattern in the sibling skill pack (`.claude/`, `.codex/`, `.openclaw/`). The convention is real; whether *any specific* runtime reads it is not verified here. Hence the write-to-both rule rather than a choice. |
| The 14-section structure is the correct superset | **High.** It is the set union of the two source skills, with optionality resolved toward the source skill's own "skip what doesn't apply" guidance. |
| The JTBD Four Forces framework (Push/Pull/Habit/Anxiety) | A standard, well-established jobs-to-be-be-done framework. Safe. |
| The competitive-landscape triad (direct / secondary / indirect) | Standard marketing taxonomy. Safe. |
| Validator weights and the 0-100 score | A designed rubric, not a calibrated standard. Use it to compare a document against itself over time, not to compare against other companies. |
| Section-staleness threshold of 6 months | A heuristic. Positioning drift speed depends on company stage — a pre-product-market-fit company drifts faster than a mature one. Treat as a prompt to ask, not as a rule. |

**The one thing most likely to break this skill:** the document being written to `.agents/` and never aliased to `.claude/`. If a downstream marketing skill appears to be ignoring context, check the path before assuming the skill is broken.

---

## Related skills

- **cro** — reads this context before auditing a page, designing onboarding, writing a paywall, or designing a popup. Needs ICP, positioning, pricing model, and brand voice.
- **paid-ads** — reads this context before selecting platforms or writing ad copy. Needs ICP, positioning, and offer.
- **programmatic-seo** — reads this context before keyword pattern research. Needs ICP, value prop, and conversion goals.
- **linkedin-profile-optimization** / **linkedin-post-scoring** — fall back to this context's brand voice and customer language when no `about-me.md` or `voice.md` exists in the project.
