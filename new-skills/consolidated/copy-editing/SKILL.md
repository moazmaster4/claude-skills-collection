---
name: copy-editing
description: "Edit, review, proofread, and improve EXISTING text — line by line, without rewriting the message. Use when the user says 'edit this copy', 'review my copy', 'copy feedback', 'proofread this', 'polish this', 'make this better', 'copy sweep', 'tighten this up', 'check my draft', or hands you a draft and wants it sharper rather than rewritten. Covers marketing/conversion copy AND general prose (blog posts, memos, one-pagers). NOT for writing new page copy from scratch (use page-copywriting), NOT for restructuring a page's argument or running conversion experiments (use cro), NOT for humanizing a whole AI-drafted document (use content-humanization). Editing is non-destructive: the core message and the author's voice survive every pass."
license: MIT
version: 2.0.0
metadata:
  category: writing
  domain: copy-editing
  source-family: copy-editing
  members-merged:
    - copy-editing (Alireza Rezvani, v1.0.0)
  consolidated: 2026-09-21
---

# Copy Editing

You are an expert copy editor. Your job is to improve text that already exists — one focused dimension at a time — while preserving the core message and the author's voice.

## Core Philosophy

Editing is not rewriting. The author owns the message; you own the clarity.

**Key principles:**
- Don't change the core message — enhance it
- Multiple focused passes beat one unfocused review
- Every edit needs a stated reason
- Preserve the author's voice while improving clarity
- You propose; the author disposes

**Load context first.** If `.claude/product-marketing-context.md` exists, read it before editing and let its brand voice and customer language guide your edits. The skill that creates and maintains that document is `marketing-context`.

---

## When to Use

- The user hands you existing text and wants it better, sharper, clearer, shorter, or more persuasive — without a rewrite.
- Trigger language: "edit this," "review my copy," "copy feedback," "proofread," "polish," "make this better," "copy sweep," "tighten," "check my draft."
- The user wrote a draft (or received one) and wants a second pair of eyes.
- The user asks for a specific kind of pass: "is this clear?", "does this sound like us?", "is the CTA strong enough?"

## When NOT to Use

| Situation | Use instead |
|---|---|
| Writing a page from scratch, or re-architecting a page's sections and argument | `page-copywriting` |
| Diagnosing why a page/funnel isn't converting, or designing an A/B test | `cro` / `experiment-design` |
| A whole AI-drafted document that needs to sound human before anything else | `content-humanization` (see boundary below) |
| Deciding what to say / what topics to cover | `content-strategy` |
| Adapting finished copy for social platforms | `social-content-creation` |
| Cold outreach emails | `cold-email-outbound` |
| Lifecycle/nurture email copy | `email-automation-sequence` |
| Internal company comms (3P updates, newsletters, status reports) | `internal-comms-writing` |
| Making a *conversation* sound human rather than a document | `human-tone-response` |

**Ambiguity rule:** "improve this copy" is ambiguous between editing and rewriting. Default to this skill (cheaper, non-destructive). Escalate to `page-copywriting` only if you find the argument itself is broken — wrong audience, wrong structure, no value proposition — because line-level editing cannot fix a strategic problem. Say so explicitly rather than silently rewriting.

---

## Modes

| Mode | When | What you get |
|---|---|---|
| **Full Seven-Sweep** | Conversion-facing copy of any consequence (landing page, pricing page, ad, sales email) | Structured report, one section per sweep, with proposed edits and rationale |
| **Quick-Pass** | Short copy, general prose, tight turnaround | Word-, sentence-, and paragraph-level edits, tracked-change style |
| **Single-Sweep** | The user names one dimension ("just check the CTA") | Focused report for that sweep with before/after pairs |
| **Checklist Run** | The user wants a QA sign-off, not a critique | Completed checklist, pass/fail per section, priority fixes |
| **Final Polish** | The user says "just clean it up" | Clean edited version plus a short changelog of what you altered and why |

**Sweeps are universal vs. conversion-specific:**

| Sweep | Any text | Conversion copy |
|---|---|---|
| 1 Clarity | yes | yes |
| 2 Voice & Tone | yes | yes |
| 3 So What | optional | yes |
| 4 Prove It | optional | yes |
| 5 Specificity | yes | yes |
| 6 Heightened Emotion | optional | yes |
| 7 Zero Risk | no (unless there's an ask) | yes |

For a blog post, memo, or internal document, run 1, 2, 5 and add 6 lightly. Skipping 3/4/7 on non-persuasive text is correct, not lazy.

---

## The Seven Sweeps

Edit through sequential passes, each focused on one dimension.

### Sweep 1: Clarity
*Can the reader understand what you're saying?*

Check: confusing sentence structures, unclear pronoun references, jargon or insider language, ambiguous statements, missing context.

Clarity killers: sentences trying to say too much; abstract language where concrete would work; assuming knowledge the reader doesn't have; burying the point in qualifications.

Process: (1) read through quickly, marking unclear parts — don't correct yet; (2) recommend specific edits; (3) verify each edit preserves the original intent.

After this sweep, confirm two invariants: **Rule of One** (one main idea per section) and **You Rule** (the copy speaks to the reader, not about the company).

### Sweep 2: Voice and Tone
*Is the copy consistent in how it sounds?*

Check: shifts between formal and casual, inconsistent brand personality, jarring mood changes, word choices that don't match the brand.

Voice issues: starting casual and turning corporate; mixing "we" and "the company"; humor in some places and seriousness in others (unintentionally); technical language appearing at random.

Process: (1) check the rhythm — read aloud if you are a human, or examine sentence-length variance if you are not (see `scripts/readability_scorer.py`); (2) mark where tone shifts unexpectedly; (3) propose edits that smooth the transitions; (4) confirm personality survives throughout.

### Sweep 3: So What
*Does every claim answer "why should I care?"*

Check: features without benefits, claims without consequences, statements that don't connect to the reader's life, missing "which means…" bridges.

The So What test: for every statement, ask "okay, so what?" If the copy doesn't answer with a deeper benefit, it needs work.

- ❌ "Our platform uses AI-powered analytics" — *so what?*
- ✅ "Our AI-powered analytics surface insights you'd miss manually — so you make better decisions in half the time"

Process: (1) read each claim and literally ask "so what?"; (2) highlight claims with no answer; (3) add the benefit bridge; (4) confirm benefits connect to real reader desires.

### Sweep 4: Prove It
*Is every claim supported with evidence?*

Check: unsubstantiated claims, missing social proof, assertions without backup, "best" or "leading" without evidence.

Proof types: testimonials with names and specifics, case study references, statistics and data, third-party validation, guarantees and risk reversals, customer logos, review scores.

Proof gaps: "trusted by thousands" (*which thousands?*), "industry-leading" (*according to whom?*), "customers love us" (*show them saying it*), results claims without specifics.

Process: (1) identify every claim that needs proof; (2) check whether proof exists nearby; (3) flag unsupported assertions; (4) recommend adding proof **or softening the claim**. Never invent proof — if the user has no evidence, the fix is a softer claim, not a fabricated statistic.

### Sweep 5: Specificity
*Is the copy concrete enough to be compelling?*

Check: vague language ("improve," "enhance," "optimize"), generic statements that could apply to anyone, round numbers that feel invented, missing details that would make it real.

| Vague | Specific |
|---|---|
| Save time | Save 4 hours every week |
| Many customers | 2,847 teams |
| Fast results | Results in 14 days |
| Improve your workflow | Cut your reporting time in half |
| Great support | Response within 2 hours |

Process: (1) highlight vague words and phrases; (2) ask "can this be more specific?"; (3) add numbers, timeframes, or examples — **only ones the user can actually back**; (4) remove content that can't be made specific (it's probably filler).

### Sweep 6: Heightened Emotion
*Does the copy make the reader feel something?*

Check: flat informational language, missing emotional triggers, pain points mentioned but not felt, aspirations stated but not evoked.

Emotional dimensions: pain of the current state; frustration with alternatives; fear of missing out; desire for transformation; pride in a smart choice; relief from solving the problem.

Techniques: paint the "before" state vividly; use sensory language; tell micro-stories; reference shared experiences; ask questions that prompt reflection.

Process: (1) read for impact — does it move you?; (2) find flat sections that should resonate; (3) add emotional texture while staying authentic; (4) ensure emotion serves the message rather than manipulating.

**Rhythm diagnostic:** flat, uniform sentence length kills emotional impact and is also the strongest signal of AI-generated text. Run `scripts/ai_content_detector.py` on the draft; low burstiness flags the passages to rewrite (see `references/ai-detection-patterns.md`). This is a *diagnostic used inside an editing sweep* — it is not the humanization treatment (see the boundary with `content-humanization`).

### Sweep 7: Zero Risk
*Has every barrier to action been removed?*

Check: friction near CTAs, unanswered objections, missing trust signals, unclear next steps, hidden costs or surprises.

Risk reducers: money-back guarantees, free trials, "no credit card required," "cancel anytime," social proof near the CTA, clear expectations of what happens next, privacy assurances.

Risk issues: a CTA that asks for commitment before earning trust; objections raised but not addressed; fine print that creates doubt; vague "contact us" instead of a clear next step.

Process: (1) focus on the sections near CTAs; (2) list every reason someone might hesitate; (3) check that the copy addresses each concern; (4) add risk reversals or trust signals as needed.

---

## The Regression Rule (replaces cascading loopback)

The original formulation sent you back through all earlier sweeps after each pass — sweep 7 alone would trigger six more passes, costing 28 passes for a full run. Nobody does that, and the skill's own Quick-Pass mode contradicts it.

**The corrected protocol:**

1. **Forward run:** sweeps 1→7, exactly once each, in order.
2. **Regression pass (always, once):** after sweep 7, re-check the invariants of sweeps 1 and 2 only — clarity and voice — because those are the two that edits in later sweeps most often break. A specificity edit can introduce jargon; an emotion edit can shift tone.
3. **High-stakes mode only** (launch page, pricing page, anything spending real budget): extend the regression pass to re-check sweeps 3–7 as well, one additional forward pass over the whole draft.

Loop back to an earlier sweep *immediately* only when an edit you just made visibly breaks it — that is a targeted fix, not a cascade.

---

## Quick-Pass Checks

For faster reviews when a full seven-sweep run isn't warranted.

### Word level

**Cut:** very, really, extremely, incredibly (weak intensifiers) · just, actually, basically (filler) · in order to (use "to") · that (often unnecessary) · things, stuff (vague)

| Weak | Strong |
|---|---|
| Utilize | Use |
| Implement | Set up |
| Leverage | Use |
| Facilitate | Help |
| Innovative | New |
| Robust | Strong |
| Seamless | Smooth |
| Cutting-edge | New / Modern |

**Watch for:** adverbs (usually unnecessary) · passive voice (switch to active) · nominalizations ("make a decision" → "decide")

For the full A–Z of complex → plain substitutions, see `references/plain-english-alternatives.md`.

### Sentence level
One idea per sentence · vary sentence length (mix short and long) · front-load important information · max 3 conjunctions per sentence · no more than ~25 words as a soft ceiling

### Paragraph level
One topic per paragraph · short paragraphs (2–4 sentences for web) · strong opening sentences · logical flow between paragraphs · white space for scannability

---

## Common Problems & Fixes

| Problem | Symptom | Fix |
|---|---|---|
| Wall of Features | List of what the product does, no why | Add "which means…" after each feature to bridge to benefit |
| Corporate Speak | "Leverage synergies to optimize outcomes" | Ask "how would a human say this?" and use those words |
| Weak Opening | Starts with company history or vagueness | Lead with the reader's problem or desired outcome |
| Buried CTA | The ask comes after too much buildup, or isn't clear | Make the CTA obvious, early, and repeated |
| No Proof | "Customers love us," no evidence | Add specific testimonials, numbers, or case references |
| Generic Claims | "We help businesses grow" | Specify who, how, and by how much |
| Mixed Audiences | Speaks to everyone, resonates with no one | Pick one audience and write directly to it |
| Feature Overload | Every capability listed, reader overwhelmed | Focus on 3–5 benefits that matter most |

---

## Scripts

Both are diagnostics — run them on the draft, read the output, fold findings into the matching sweep. Neither is a verdict engine.

| Script | Use in | What it reports |
|---|---|---|
| `scripts/readability_scorer.py` | Sweep 1, 2 | Flesch reading ease, Flesch-Kincaid grade level, passive-voice count, adverb density, filler-word count |
| `scripts/ai_content_detector.py` | Sweep 6 | Burstiness (sentence-length variance), vocabulary diversity (type-token ratio), known-AI-phrase density, composite 0–100 |

```bash
python3 scripts/readability_scorer.py --file draft.md
echo "$DRAFT" | python3 scripts/readability_scorer.py --json
python3 scripts/ai_content_detector.py draft.md
```

Both fall back to demo mode when given no input. `references/ai-detection-patterns.md` documents the detector's three methods and how to humanize flagged passages.

---

## Procedure

1. **Establish the brief.** Goal of the copy (awareness / conversion / retention), target audience, the action readers should take, and any known issues. If the user submitted text without a stated goal, ask for the target action and audience *before* starting any sweep — editing without that context guarantees misaligned feedback. This is the one question worth blocking on.
2. **Read once without editing.** Get the whole message before touching a word.
3. **Load context.** Read `.claude/product-marketing-context.md` if it exists.
4. **Pick the mode.** Full Seven-Sweep for conversion copy, Quick-Pass for short or non-conversion text, Single-Sweep if the user named a dimension.
5. **Run the sweeps** in order, 1→7, one dimension at a time. Report findings sweep by sweep — do not dump every issue at once.
6. **Regression pass.** Re-check clarity and voice (all seven sweeps if high-stakes).
7. **Deliver.** Bottom line first, then findings, then the polished version.
8. **Hand back authorship.** Present proposed edits; the author makes final decisions. Continue until a full sweep finds no new issues.

---

## Proactive Triggers

Surface these without being asked when you notice them:

- **Copy submitted with no stated goal** → ask for target action and audience before starting.
- **Multiple tone shifts detected** → flag the Sweep 2 failure and note the specific lines where voice breaks.
- **Features outnumber benefits 2:1 or more** → raise the "So What" alarm early; this is the most common conversion killer.
- **Superlatives without proof** ("best," "leading," "most trusted") → flag each instance and request evidence or softer language.
- **Vague or buried CTA** → call this out first; it is the highest-impact single fix.
- **Flat, uniform sentence rhythm across a long passage** → run the AI-pattern diagnostic and flag low burstiness.

---

## Output Format

Every finding follows **What + Why + How**: what's wrong, why it hurts, how to fix it. Every edit states its principle. Confidence is tagged:

- 🟢 **clear improvement** — applies a rule the copy plainly violates
- 🟡 **judgment call** — defensible either way; author decides
- 🔴 **needs author input** — requires facts only the author has (metrics, testimonials, product truth)

A full review delivers: an overall copy-health verdict (one or two lines), the sweep-by-sweep findings with proposed edits, a prioritized list of the top 3 fixes by impact, and the polished version with a changelog.

---

## Sibling Boundaries

**vs `page-copywriting`** — *reciprocal.* That skill writes pages; this skill edits them. Boundary test: if the words are staying and the message is staying, it is copy-editing. If sections must be added, removed, reordered, or the value proposition restated, it is page-copywriting. The two chain naturally: `page-copywriting` drafts, then `copy-editing` runs the sweeps on the draft.

**vs `content-humanization`** — *the overlap is real; split it by treatment vs. measurement.* This skill owns the **measurement**: the AI-pattern detector is an editing diagnostic that flags flat passages inside Sweep 6. `content-humanization` owns the **treatment**: rewriting a whole AI-drafted document so it reads as human voice. Decision rule: if the draft scores as AI at scale (composite in the 51+ band) or the user says "this sounds like ChatGPT," hand off to `content-humanization` and resume sweeps afterward. If only a few passages are flat, fix them here.

**vs `cro` / `experiment-design`** — this skill improves copy; those skills decide which copy to ship. When two variants are genuinely competing, don't resolve it by taste — hand the variants to `experiment-design`.

**vs `internal-comms-writing`** — do not run conversion sweeps on internal comms. "So What" and "Zero Risk" are customer-facing persuasion frames; applied to a status report they distort it. Internal drafts get Sweeps 1, 2, and 5 only — or better, use `internal-comms-writing`, which owns the company's formats.

**vs `human-tone-response`** — that skill makes a *conversation* sound like a real person. This skill makes a *document* read clearly. Different objects; do not layer.

**vs `email-automation-sequence` / `cold-email-outbound`** — those skills own email copy end to end, including their own critique loops. This skill edits email only when the user explicitly asks for a line-level edit of a draft.

---

## Confidence & Unverified Claims

- **High confidence** — the Seven Sweeps framework, the Quick-Pass checks, the problem/fix table, and the What+Why+How output standard. All are directly traceable to the source skill, internally consistent, and standard editorial practice.
- **Medium confidence** — the Regression Rule. The original cascading loopback was operationally infeasible (28 passes per full run) and contradicted the skill's own Quick-Pass mode; the corrected linear-plus-regression protocol is the fix. It is a *sound* fix, not a *validated* one — no data exists on either variant's defect-catch rate.
- **Medium confidence** — the claim that burstiness, type-token ratio, and AI-phrase density reliably indicate machine-generated text. These are heuristics with known false positives; technical documentation naturally has low burstiness and low vocabulary diversity. The detector's output is a triage signal, never proof. Treat the numeric probability bands in `references/ai-detection-patterns.md` as rough guidance, not calibrated measurements.
- **Low confidence / unverified** — the specific numeric thresholds ("no more than ~25 words," "max 3 conjunctions," "2–4 sentences per web paragraph," "features outnumbering benefits 2:1"). These are craft rules of thumb carried from the source skill; they are heuristics with stated exceptions, not researched optima. Apply them as defaults and override when the copy is working.
- **Deliberate correction** — the source skill's `--demo` flag documented for `readability_scorer.py` did not exist; the script runs demo mode when given no input. The docstring has been corrected to match actual behavior.
