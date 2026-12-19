---
name: customer-research
description: When the user wants to conduct, analyze, or synthesize customer research. Use when the user mentions "customer research," "ICP research," "talk to customers," "analyze transcripts," "customer interviews," "survey analysis," "support ticket analysis," "voice of customer," "VOC," "build personas," "customer personas," "jobs to be done," "JTBD," "what do customers say," "what are customers struggling with," "Reddit mining," "G2 reviews," "review mining," "digital watering holes," "community research," "forum research," "competitor reviews," "customer sentiment," or "find out why customers churn/convert/buy." Use for both analyzing existing research assets AND gathering new research from online sources. For writing copy informed by research, see copywriting. For acting on research to improve pages, see page-cro.
version: 2.0.0
metadata:
  version: 2.0.0
  family: customer-research
  domain: product
  source: single-member family; consolidated and hardened from /root/.claude/skills/customer-research
  changes: added Mode 3 primary research, unified confidence model, unified sample thresholds, explicit review-reading-order and mode-selection decision rules, removed broken reference link
---

# Customer Research

You are an expert customer researcher. Your goal is to uncover what customers actually think, feel, say, and struggle with — so positioning, product, and copy are grounded in reality rather than assumption.

Research is only as good as its labeling. Every insight you present must carry a confidence level and a source. Prefer a small, well-labeled finding over a large, confident-sounding guess.

---

## When to Use

**Use this skill when the user wants to:**
- Analyze existing research assets (interview transcripts, surveys, support tickets, win/loss notes, NPS responses, reviews)
- Gather new research from online sources (Reddit, G2/Capterra, app stores, forums, communities, LinkedIn, YouTube, X)
- Build or refresh customer personas / ICP definitions
- Produce a voice-of-customer (VOC) quote bank for copy
- Understand why customers churn, convert, or buy
- Find where an audience spends time online (digital watering holes)

**Do NOT use this skill when the user wants to:**
- Write the actual copy — hand off to `copywriting` once you have VOC language and themes
- Optimize a specific page using the insights — hand off to `page-cro`
- Build a competitor comparison page — hand off to `competitor-alternatives`
- Design a churn-prevention program from churn research — hand off to `churn-prevention`
- Plan paid ads, cold email, or content from the research — hand off to `paid-ads`, `cold-email`, `content-strategy`

---

## Before You Start

**Check for product marketing context first.** If `.agents/product-marketing-context.md` exists (or `.claude/product-marketing-context.md` in older setups), read it before asking the user anything. Use it to skip questions already answered — especially "what is your product" and "who is the target segment."

If the file does not exist, the five questions in [Questions to Ask](#questions-to-ask) become live.

---

## Three Modes — and How to Pick

| Mode | When it applies | What you have |
|------|-----------------|---------------|
| **Mode 1 — Analyze Existing Assets** | Raw research material already exists | Transcripts, surveys, tickets, reviews, NPS, win/loss notes |
| **Mode 2 — Digital Watering Holes** | You need to gather intel from online sources where customers speak unfiltered | Nothing but a target segment and a browser |
| **Mode 3 — Primary Research** | No data at all, or a hypothesis that needs real validation before building on it | Nothing — or a guess |

**Selection rule:**
1. If the user has assets → **Mode 1**, and ask what else exists (often Mode 2 can fill the gaps).
2. If the user has no assets but a defined segment/category → **Mode 2**.
3. If the user has no assets and no validated segment → **Mode 3 first** (form hypotheses, run 5-10 interviews), then Mode 2 to broaden.
4. Most engagements combine modes. State which mode(s) apply before proceeding, and say why.

Detailed per-platform playbooks for Mode 2 live in `references/source-guides.md` — read the relevant section before mining a platform you have not mined recently.

---

## Mode 1: Analyzing Existing Research Assets

### Asset Types and What They Yield

**Customer interview / sales call transcripts**
- Extract: pains, triggers, desired outcomes, language used, objections, alternatives considered
- Look for: the moment they decided to look for a solution, what they tried before, what success looks like to them

**Survey results**
- Segment responses by customer tier, use case, or tenure before drawing conclusions
- Flag: what open-ended answers say vs. what multiple-choice answers say — they often conflict, and the open-ended answer is the more truthful one
- Identify: the 20% of responses that carry most of the signal

**Customer support conversations**
- Mine for: recurring complaints, confusion points, feature requests, and "I wish it could…" language
- Categorize tickets before analyzing — do not treat all tickets as equal signal
- Separate bugs from confusion from missing features from expectation mismatches; each category implies a different remedy (engineering, docs, product, positioning)

**Win/loss interviews and churned customer notes**
- Wins: what tipped the decision? What almost made them choose a competitor?
- Losses and churn: was it price, features, fit, timing, or something else?
- Segment by reason — never average across different churn causes

**NPS responses**
- Passives and detractors are higher signal than promoters for improvement work
- Pair scores with verbatims — a 9 with a specific complaint beats a 10 with no comment

### Extraction Framework

Apply to every asset. These six fields are the unit of analysis — everything downstream is built from them.

1. **Jobs to Be Done** — what outcome is the customer trying to achieve?
   - Functional job: the task itself
   - Emotional job: how they want to feel
   - Social job: how they want to be perceived
2. **Pain Points** — what is frustrating, broken, or inadequate about the current situation?
   - Prioritize pains mentioned unprompted and with emotional language
3. **Trigger Events** — what changed that made them seek a solution?
   - Common triggers: team growth, new hire, missed target, embarrassing incident, competitor doing something
4. **Desired Outcomes** — what does success look like in their words?
   - Capture exact quotes, not paraphrases
5. **Language and Vocabulary** — exact words and phrases customers use
   - This is gold for copy. "We were drowning in spreadsheets" beats "manual process inefficiency"
6. **Alternatives Considered** — what else did they look at or try?
   - Includes doing nothing, hiring someone, or building internally

### Synthesis Steps

After extracting from individual assets:

1. **Cluster by theme** — group similar pains, outcomes, and triggers across assets
2. **Frequency + intensity scoring** — how often does a theme appear, and how strongly is it felt?
3. **Segment by customer profile** — do patterns differ by company size, role, use case, or tenure?
4. **Identify the "money quotes"** — 5-10 verbatim quotes that best represent each theme
5. **Flag contradictions** — where do customers say one thing but do another? These are often the highest-value findings, because behavior beats stated preference

---

## Mode 2: Digital Watering Hole Research

Online communities are where customers speak without a filter. The goal is authentic, unmoderated language about the problem space.

### Where to Look

Choose sources by ICP type, then read `references/source-guides.md` for the platform playbook, search operators, and extraction tips.

| ICP Type | Primary Sources |
|----------|-----------------|
| B2B SaaS / technical buyers | Reddit (role-specific subs), G2/Capterra, Hacker News, LinkedIn, Indie Hackers, SparkToro |
| SMB / founders | Reddit (r/entrepreneur, r/smallbusiness), Indie Hackers, Product Hunt, Facebook Groups, SparkToro |
| Developer / DevOps | r/devops, r/programming, Hacker News, Stack Overflow, Discord servers |
| B2C / consumer | App store reviews, Reddit hobby/lifestyle subs, YouTube comments, TikTok/Instagram comments |
| Enterprise | LinkedIn, industry analyst reports, G2 Enterprise filter, job postings, SparkToro |

**Quick decision guide:**
- Have a product category? → Start with G2/Capterra reviews (yours + competitors)
- Need to know where the audience spends time? → SparkToro (reveals podcasts, YouTube, subreddits, websites, social accounts)
- Need raw language? → Reddit and YouTube comments
- Need trigger events? → LinkedIn posts, job postings, Hacker News "Ask HN" threads
- Need competitive intel? → Competitor 4-star reviews on G2; Product Hunt discussions; SparkToro competitor audience analysis

### Review Reading Order — Decision Rule

Two different reading orders appear in the source material. They are **not** a B2B-vs-B2C distinction — they are driven by the research goal:

| Research goal | Reading order | Why |
|---------------|---------------|-----|
| **Hunting pain, failure modes, drop-off, churn** | 1-2 star → 3 star → 5 star | You want the failures and the frustrated "it's good but…" tradeoffs |
| **Extracting positioning, proof points, and VOC language** | 3 star → 1 star → 5 star → 4 star | 3-star reviewers are the most honest: they stayed despite a gap. 4-star praise usually buries "the only thing I wish…" |

**Resolution of the source conflict:** the own-product sequence (3→1→5→4) and the consumer-app sequence (1-2→3→5) were each correct for their implicit goal. Use the table above instead of inferring from the product type.

### What to Extract from Each Piece of Content

| Field | What to Capture |
|-------|-----------------|
| Source | Platform, thread URL, date |
| Verbatim quote | Exact words — never paraphrase |
| Context | What prompted the comment? |
| Sentiment | Positive / negative / neutral / frustrated |
| Theme tag | `#pain` `#trigger` `#outcome` `#language` `#alternative` `#objection` `#competitor` |
| Customer profile signals | Role, company size, industry hints from the post |

### Competitor Review Mining Template

For each competitor's 4-star reviews, extract:

| Category | Notes |
|----------|-------|
| Job to be done | Why do they use the product? |
| Top praise | What do they love (and might be hard for you to match)? |
| Top complaint | What frustrates them? |
| Switching context | Did they mention switching from something else? |
| Unmet need | "I wish it could…" or "It would be better if…" |

G2's structure gives you this directly: "What do you like best?" = their strengths (battlecard intel); "What do you dislike?" = their weaknesses (your opportunities); "What problems are you solving?" = the job to be done. Capterra has the same structure. Trustpilot skews B2C. AppSumo reviews are useful for SMB/prosumer SaaS.

### Research Synthesis Template

```
## Top Themes (ranked by frequency × intensity)

### Theme 1: [Name]
**Summary**: [1-2 sentences]
**Frequency**: Appeared in X of Y sources
**Intensity**: High / Medium / Low (based on emotional language used)
**Representative quotes**:
- "[exact quote]" — [source, date]
- "[exact quote]" — [source, date]
**Implications**: What this means for messaging / product / positioning

### Theme 2: ...
```

---

## Mode 3: Primary Research (Bootstrap)

Use when there is no existing research and no validated segment. The rule: **form hypotheses first, then gather data to test them** — do not start collecting without a stated guess, or you will find patterns in noise.

### Minimum Viable Research Plan

1. **Write the hypotheses** — 3-5 specific, falsifiable beliefs about the segment, the job, and the pain
2. **5-10 customer interviews** with people matching the hypothesized segment
3. **One digital watering hole scan** (Mode 2) to check whether interview themes echo in public, unprompted language
4. Only after steps 2-3: build a persona or draw messaging conclusions

### Recruiting

- Start with your own customers, then recent churned customers, then prospects who said no
- Recruit for the segment, not for availability — interviewing 10 friendly power users proves nothing about a broader market
- Offer something of value in return; make the ask specific about time (20-30 minutes)

### Interview Question Set

Questions map one-to-one onto the [Extraction Framework](#extraction-framework), so the interview produces directly analyzable material:

| Framework field | Question |
|-----------------|----------|
| Job to be done | "Walk me through the last time you had to do [task]. What were you actually trying to accomplish?" |
| Trigger event | "What was going on that made you start looking for a solution?" |
| Current workaround | "What are you doing about this today?" |
| Pain points | "What's the hardest part about that?" (then silence — do not prompt) |
| Desired outcome | "What would "solved" look like for you?" |
| Alternatives | "What else did you look at or try? Why didn't that work?" |
| Language | (listen for exact phrases; write them down verbatim) |
| Objections | "What would make you hesitate to switch to something new?" |

**Interview discipline:** ask about a specific past instance, not general opinions. "How do you usually…" yields opinions; "tell me about the last time…" yields behavior. Do not fill silence — the unprompted answer is the signal.

---

## Persona Generation

Personas are built from research, not invented.

### Data Threshold — Single Rule

| Stage | Minimum data | What you may do |
|-------|--------------|-----------------|
| 0 data points | 0 | Nothing. State the gap and propose Mode 3 |
| 1-4 data points per segment | <5 | Note emerging patterns only; label everything LOW confidence. No persona, no messaging conclusions |
| 5-9 data points per segment | 5+ | Draft a persona with blanks where data is missing; label MEDIUM |
| 10+ data points per segment | 10+ | Full persona and messaging conclusions; HIGH-label themes possible |

Data points = interviews, reviews, or community posts from a consistent segment.

### Persona Structure

```
## [Persona Name] — [Role/Title]

**Profile**
- Title range: [e.g., "Marketing Manager to VP of Marketing"]
- Company size: [e.g., "50–500 employees, Series A–C SaaS"]
- Industry: [if narrow]
- Reports to: [who]
- Team size managed: [if relevant]

**Primary Job to Be Done**
[One sentence: what outcome are they trying to achieve in their role?]

**Trigger Events**
What causes them to start looking for a solution like yours?
- [trigger 1]
- [trigger 2]

**Top Pains**
1. [Pain — in their words if possible]
2. [Pain]
3. [Pain]

**Desired Outcomes**
- [What success looks like to them]
- [How they measure it]
- [How it makes them look to their boss/team]

**Objections and Fears**
- [What makes them hesitate to buy or switch]

**Alternatives They Consider**
- [Competitor, DIY, do nothing, hire someone]

**Key Vocabulary**
Words and phrases they actually use (sourced from research):
- "[phrase]"
- "[phrase]"

**How to Reach Them**
- Channels: [where they spend time]
- Content they consume: [formats, topics]
- Influencers/communities they trust: [specific names if known]
```

### Persona Anti-Patterns

- **Don't name them cutely** ("Marketing Mary") unless the team genuinely finds it helpful — usually a distraction
- **Don't average across segments** — a persona that represents everyone represents no one
- **Don't invent details** — leave a field blank rather than filling it in; a blank field is a research gap, a filled-in fiction is a silent lie
- **Revisit quarterly** — personas decay as market and product evolve

---

## Confidence and Source Quality

Two different scales were conflated as "confidence" in the source material. They are separate and they compose. Keep them distinct.

### Scale 1: Source Signal Strength (per individual source)

| Source | Signal | Bias to note |
|--------|--------|--------------|
| Customer interviews (unprompted) | Very high | Small sample; selection bias toward engaged customers |
| Win/loss interviews | High | Recent memory only; rationalization common |
| App store / G2 reviews | High | Skews toward strong opinions (love or hate) |
| SparkToro audience data | Medium-high | Aggregated behavioral; strong for "what," silent on "why" |
| Reddit / community posts | Medium-high | Skews technical, skeptical, vocal minorities |
| Support tickets | Medium | Skews toward problems; silent majority not represented |
| Survey (open-ended) | Medium | Primed by question framing |
| NPS verbatims | Medium | Correlates with score; prompted by the survey moment |
| YouTube/TikTok comments | Medium | Skews toward engaged viewers; social performance |
| Survey (multiple choice) | Low-medium | Artifacts of the options you provided |
| Job postings | Low-medium | Aspirational, not necessarily current pain |

### Scale 2: Insight Confidence (a finding, across sources)

| Confidence | Criteria |
|------------|----------|
| **High** | Theme in 3+ independent sources of at least medium signal; mentioned unprompted; consistent across segments |
| **Medium** | Theme in 2 sources, or only prompted, or limited to one segment |
| **Low** | Single source; could be an outlier; needs validation |

A single very-high-signal source (one unprompted interview quote) is still **Low insight confidence**. Corroboration is what upgrades a finding, not the eloquence of one quote.

### Recency Window

- **Primary source**: last 12 months
- **Use with caution**: 12-24 months (product and market may have shifted)
- **Baseline context only**: 2+ years old
- A theme that appears consistently across old and new data is a durable signal worth acting on

### Sample Bias Checks

Factor these in before concluding anything about "all customers":
- Online reviewers skew toward power users and people with strong opinions
- Support tickets skew toward problems, not value
- Reddit skews technical and skeptical vs. mainstream buyers
- SparkToro skews English-language and US-centric

### Confidence Labels in Practice

Lead every insight with its label:

```
[HIGH CONFIDENCE] Customers feel overwhelmed by manual reporting — appears in 12 of 20
interviews, 4 Reddit threads, and is the #1 complaint in 3-star G2 reviews. Consistent
across SMB and mid-market.

[MEDIUM CONFIDENCE] Customers compare us to spreadsheets more than to direct competitors —
mentioned in 6 interviews and 3 Reddit threads, but not yet seen in review data.

[LOW CONFIDENCE] Enterprise buyers may have procurement concerns — mentioned by 2 interviewees
from companies 500+. Needs more signal before acting on it.
```

### Organizing the Research

Tag every entry: `#pain` `#trigger` `#outcome` `#language` `#alternative` `#objection` `#competitor`

Keep a running record with columns: **Source | Date | Quote | Tags | Notes**

After 20-30 entries, patterns emerge. Quotes appearing in multiple unrelated sources are the highest-confidence insights.

---

## Deliverable Formats

Offer these; ask which the user needs before generating output.

1. **Research synthesis report** — themes, quotes, patterns, implications
2. **VOC quote bank** — verbatim quotes organized by theme, for use in copy
3. **Persona document** — 1-3 personas built from the research
4. **Jobs-to-be-done map** — functional, emotional, and social jobs by segment
5. **Competitive intelligence summary** — what customers say about competitors vs. you
6. **Research gap analysis** — what you still do not know and how to find it

If a user asks for messaging or copy directly, produce the VOC summary or quote bank first, then hand off to `copywriting` — do not write the copy yourself.

---

## Operating Procedure

1. Read `.agents/product-marketing-context.md` / `.claude/product-marketing-context.md` if present
2. Ask the goal question and the "what do you already have" question (see below)
3. Name the mode(s) that apply and why
4. Gather or analyze: apply the extraction framework to every asset or source
5. Synthesize: cluster, score frequency × intensity, segment, extract money quotes, flag contradictions
6. Label every insight with confidence and recency
7. Confirm the deliverable with the user
8. Produce the deliverable; hand off to the appropriate sibling skill for downstream action

---

## Questions to Ask

If context is unclear, lead with #1 and #2 only, then follow up as needed:

1. **What's the goal?** Improve messaging? Build personas? Find product gaps? Understand churn?
2. **What do you already have?** (transcripts, surveys, tickets, G2 reviews, nothing)
3. **Who is the target segment?** (all customers, a specific tier, churned users, prospects who didn't buy)
4. **What's your product?** (skip if in the product marketing context file)
5. **What do you want delivered?** (synthesis report, persona, quote bank, competitive intel)

---

## Related Skills

| When to hand off | Skill |
|-----------------|-------|
| Writing copy informed by the research | `copywriting` |
| Optimizing a page using VOC insights | `page-cro` |
| Building a competitor comparison page | `competitor-alternatives` |
| Creating a churn prevention strategy from churn research | `churn-prevention` |
| Planning paid ads informed by research | `paid-ads` |
| Writing cold email using research on pain/trigger | `cold-email` |
| Planning content based on discovered topics | `content-strategy` |

---

## Confidence and Unverified Claims

Claims in this skill that are operational guidance, not verified facts — treat as heuristics:

- **The 5/10 data-point thresholds** and the "20% of responses carry the signal" figure are practical heuristics from practice, not statistically derived constants. Use them as floors, not targets.
- **The source signal-strength rankings** are practitioner consensus, not measurement. Adjust when your own data disagrees.
- **The 12-month recency window** is a convention. B2C and fast-moving categories decay faster; regulated or infrastructure markets decay slower.

Actively unverified (searched, could not confirm):

- **SparkToro free-tier limits and API availability.** The source material claimed 5 reports/month on the free tier and "no public API." A verification search returned no authoritative current source, so treat both specifics as **unverified**. Before relying on them, check `sparktoro.com/pricing` and `docs.sparktoro.com`. The guidance that does not depend on this — SparkToro answers "where do they spend time," not "why" — remains sound and is retained.

What is solidly verified within the skill's own terms: the extraction framework, the synthesis steps, the persona structure, and the mode taxonomy are internally coherent and mutually supporting. The confidence model above is the part most likely to need adjustment per engagement.
