---
name: linkedin-post-scoring
description: "Score a LinkedIn post against the author's own real performance data. Use whenever the user says 'score my post', 'review my post', 'rate this post', 'how good is this post', 'give me feedback on this post', 'critique my post', 'will this post perform', or pastes a LinkedIn post and asks for an opinion. Scores against actual post history, not generic best-practice advice. Designed for live scoring at events and everyday post review."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated
  category: marketing
  source_member: post-scorer
  updated: 2026-09-17
---

# LinkedIn Post Scoring

Score a LinkedIn post draft against what actually performs for this specific author, then give fixes that reference the author's own data.

The entire value proposition is that scoring is data-driven, not generic. If no data is available, the score degrades to generic advice and must be labelled as such.

## When to use

Use this skill when a user wants a judgment on a LinkedIn post draft they have written or are about to publish. Do not use it for writing a post from scratch, for profile optimization (see `linkedin-profile-optimization`), or for general content strategy.

## CRITICAL: Auto-start on load

When this skill triggers, go straight to Step 1. Do not summarise the method. Do not explain the scoring criteria. Start input gathering immediately.

---

## Modes

The skill has three scoring-data modes. They are genuinely different methods, not three qualities of the same thing:

| Mode | Method | When it applies |
|---|---|---|
| **Mode A — Author data** | Scrape or load the author's own post history, derive a scoring profile from their top 10%, then score the draft against that profile | Default. Always offer this first. |
| **Mode B — Benchmark data** | Score against a published third-party benchmark dataset | When the author has no accessible history, or wants an external reference |
| **Mode C — Voice-only / generic** | Score against the project's voice files and general best practice only, no performance data | When the user declines both, or needs an instant answer |

Mode C is weaker and must be labelled weaker in the output. A score produced without performance data carries a different meaning than one produced with it, and the scorecard says which mode produced it.

---

## Step 1. Get the post

If the user already pasted a post in the same message, use it. Otherwise say:

> Paste the LinkedIn post you want scored.

Wait for the post. Do not proceed on a paraphrase.

## Step 2. Load scoring data

The scorer needs two inputs: the author's voice system, and real performance data.

### Voice system

Read `about-me.md` and `voice.md` from the project if they exist. If missing, note it and score without voice matching. If `voice.md` has an "absence patterns" section (what the voice never does), treat it as a hard constraint list for the publish-readiness criterion.

### Performance data

Check for cached LinkedIn data in the project or outputs folder. Look for files matching `*-all-posts.json` or `*-posts.txt`.

If cached data exists, use it. If not, ask:

```json
[
  {
    "question": "To score your post against real data, I need your LinkedIn history. How should I get it?",
    "header": "Data source",
    "multiSelect": false,
    "options": [
      {"label": "Scrape my posts", "description": "Pull my last 100 posts from LinkedIn via Apify. Takes 1 to 2 minutes, costs about $0.50."},
      {"label": "Use benchmark data", "description": "Score against published benchmarks (1,872 avg engagement, 500 posts analysed). Good fallback."},
      {"label": "Skip data scoring", "description": "Score against generic best practices only. Less accurate but instant."}
    ]
  }
]
```

**If "Scrape my posts" (Mode A):**

1. Ask for the LinkedIn username.
2. Call the Apify actor `apimaestro/linkedin-profile-posts` with input `{ "username": "[their-username]", "total_posts": 100 }`.
3. Download the results. Do NOT use the `fields` parameter — it strips engagement data.
4. Save as `[username]-all-posts.json` in the project.
5. Proceed to Step 3.

**Operational requirements:** this path needs an Apify account and a configured Apify MCP connection. If neither is available in this environment, say so plainly rather than silently falling back — the user chose to pay for a scrape, and a silent downgrade to Mode C would mislead them about what the score means.

**If "Use benchmark data" (Mode B):** look for cached benchmark data at `**/linkedin-data/charlie-all-posts.json`. If found, use it. If not, use the fallback benchmarks listed below.

**If "Skip data scoring" (Mode C):** fall back to voice-system-only scoring and general best practice. Label the output as generic.

## Step 3. Analyse the top performers

When performance data is available, run this analysis **before** scoring:

1. Calculate the engagement score for every post: `total_reactions + (comments × 3)`.
2. Identify the top 10% of posts by engagement score.
3. From those top posts, extract:
   - Hook types that appear most often (contrarian, number-led, bold claim, personal story, question, news)
   - Average post length (word count)
   - Format distribution (text only, image, carousel, video)
   - CTA patterns (newsletter mention, comment gate, repost ask, question, none)
   - Topic clusters that over-index on engagement
   - Sentence rhythm (average sentence length, paragraph breaks per post)
4. Also note the bottom 10% patterns to identify what fails.

Save these patterns as a "scoring profile" and reference it explicitly for each criterion. Without this step the score is opinion.

## Step 4. Score the post

Score across 5 criteria. Each is scored 1 to 10.

### Hook strength (1 to 10)

Compare the draft's opening line to the hook types in the top 10%.

- Does it use a hook type that historically performs for this author?
- Is it specific, with a number, name, or concrete detail?
- Would it stop a scroll, based on what actually stops scrolls in this author's data?
- Score 8 or above only if the hook type matches a pattern in the top 10%.

### Voice match (1 to 10)

If `voice.md` exists:

- Does the post match the tone, rhythm, and sentence length in `voice.md`?
- Does it violate any rule in the absence-patterns section (what the voice never does)?
- Does the sentence length match the average of the author's top performers?

If no voice files exist: score against the patterns extracted from the post data instead.

### Value density (1 to 10)

Compare to the author's top-performing posts.

- Do their best posts teach, give steps, share data, or tell stories?
- Does this draft match that value pattern?
- Is the takeaway specific enough that someone would save or share it?
- Compare word count to the top 10% average. Flag if it is far over or under.

### Structure and format (1 to 10)

Based on the author's data:

- Which format (text, image, carousel) gets the most engagement for them?
- Does the draft's structure match the line-break and paragraph rhythm of their top posts?
- Is the post scannable on mobile?
- Does the CTA match patterns from their best performers?

### Publish readiness (1 to 10)

- Did the user actually write this, or does it read like unedited AI output?
- Would this post blend naturally into their feed based on their posting history?
- Any red flags: banned words from `voice.md`'s absence patterns, generic phrases, corporate tone?
- Is it the right length compared to their top performers?

## Step 5. Output the scorecard

Output in a code block:

```
LINKEDIN POST SCORE

Data source: [author posts / benchmark / generic]
Posts analysed: [number]
Top 10% avg engagement: [number]

Hook strength:         [X] / 10  [hook type detected]
Voice match:           [X] / 10
Value density:         [X] / 10
Structure and format:  [X] / 10  [format: text/image/carousel]
Publish readiness:     [X] / 10
----------------------------------------
TOTAL:                 [XX] / 50

VERDICT: [One sentence referencing specific data]

TOP PERFORMER COMPARISON:
Your top posts average [X] words, use [hook type] hooks,
and include [CTA pattern]. This draft [matches/differs] because [specific reason].

FIXES:
1. [Specific fix backed by data]
2. [Second fix backed by data]
3. [Third fix if needed]
```

Every fix must reference the author's actual data. Not "improve the hook" but:

> Your top 10% posts use number-led hooks (42% of hits). This draft uses a question hook (12% of hits). Lead with the stat instead.

A fix with no data behind it is generic advice wearing a scorecard costume. Omit it rather than pad the list.

## Step 6. Offer next steps

After the scorecard:

> Want me to rewrite the weakest section using patterns from your top posts, or ship it?

If a rewrite is requested, apply the fixes and output the revised post in a code block.

---

## Fallback benchmarks (Mode B)

Used when the user picks benchmark data and no cached dataset is found. These figures are carried from the source skill and are **unverified** — see the confidence section.

- Average engagement: 1,872 (reactions + comments × 3)
- Average reactions: 808
- Average comments: 355
- Average reposts: 61
- Comment-to-reaction ratio: 44%
- Top hook types: number-led (31%), bold claim (27%), contrarian (18%)
- Top formats: carousel (33%), image (29%), text only (22%)
- Average post length, top 10%: 180 to 250 words
- CTA rate: 45% mention newsletter
- Comment gate rate: 5%

---

## Rules

- Always try to use real data before falling back to generic advice.
- Every score and every fix must reference a specific data point, not a subjective opinion.
- Never score higher than 8 unless the draft genuinely matches top 10% patterns.
- Be honest. A generous scorer is useless — it destroys the signal the user came for.
- If data is stale (14+ days old), suggest a refresh before scoring.
- Inform the user before running an Apify scrape. It costs money.
- Never use em dashes in any output.
- British English throughout.
- Keep the scorecard compact. It needs to look good on a big screen at events.

The last three rules are stylistic conventions inherited from the source skill. They are part of its validated output format — the compact, em-dash-free scorecard renders reliably in the contexts it was built for. Follow them by default; if a project's own style guide or voice file conflicts, the project's style wins and the scorecard adapts.

---

## Confidence and unverified claims

| Item | Status |
|---|---|
| Engagement score formula `reactions + (comments × 3)` | A designed heuristic, internally consistent. The 3x comment weight reflects that comments signal deeper engagement than reactions. It is a modelling choice, not a measured constant — do not present the resulting total as an industry-standard metric. |
| Benchmark figures (1,872 average engagement, 808 reactions, 355 comments, 61 reposts, 44% ratio, hook-type and format percentages, 180-250 words, 45% newsletter CTA, 5% comment gate) | **Unverified.** Carried verbatim from the source skill, attributed there to a named third-party creator's dataset of 500 posts. I could not verify the dataset or the numbers. Treat them as a reference shape, not as truth. If the user is making a decision that depends on them, say they are unverified. |
| "Top 10%" as the scoring reference band | A reasonable design choice; the band is small enough to represent the best work and large enough to be stable across ~100 posts. |
| "Never score higher than 8 unless the draft matches top 10% patterns" | A calibration rule, deliberately conservative. Its purpose is to keep the scorecard from inflating. Keep it. |
| Apify actor `apimaestro/linkedin-profile-posts`, its input shape, and the warning about the `fields` parameter stripping engagement data | **Unverified in this environment.** The actor name, its input schema, and the `fields` behaviour all need a live Apify account to confirm. Verify before first use; if the actor has changed, the scrape step is what breaks, not the scoring logic. |
| Approximate scrape cost (~$0.50) and duration (1-2 min) | **Unverified.** Apify pricing changes; quote it as approximate and confirm at run time. |

**Operational caveat worth stating to the user:** engagement-based scoring optimizes for reach, not for pipeline. A post that books calls may not be a post that gets reactions. If the author's goal is lead generation rather than audience growth, the engagement score is a proxy for the wrong outcome, and the fixes this skill produces will push toward more reach, not more revenue. Say this when the stated goal is leads.

---

## Related skills

- **linkedin-profile-optimization** — the other half of a LinkedIn presence: the profile the post drives traffic to. Scoring a great post that lands on an unoptimized profile wastes the impression.
- **marketing-context** — if the author posts as part of a company's content strategy, the brand voice and customer-language sections of the marketing context are the voice-system fallback when no `voice.md` exists.
