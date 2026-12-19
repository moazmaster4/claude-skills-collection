---
name: niche-research
description: >
  Surface the 20 most relevant stories in a niche from the last 7 days using live
  browsing. Verified dates, real links, shareable angles. Drives the browser to
  scroll Reddit and X and run Google searches, exactly like a human researcher
  would. Use this skill whenever the user says "research my niche," "what's
  trending," "find stories," "this week's news," "content research," "what's
  happening in [niche]," or drops a niche and asks what is going on in it.
  Requires live browsing capability (Claude for Chrome extension preferred,
  Playwright MCP as fallback, WebSearch as last resort).
license: MIT
metadata:
  version: 2.0.0
  author: merged from niche-research (original skill)
  category: marketing
  domain: niche-research
  updated: 2026-09-17
---

# Niche Research

## CRITICAL: Auto-start on load

When this skill triggers, go straight to Step 1. Do not summarise the research
method, do not explain the plan, do not ask for permission to begin. The skill
is the plan.

## When to use

The user wants to know what is happening in a niche right now: current stories,
live debates, emerging angles, and shareable takes from the last 7 days.

Do NOT use this skill for: evergreen or historical analysis of a niche (no
recency requirement means a different workflow), keyword research for your own
site (that is `seo-audit`), competitor product teardowns (`competitive-teardown`),
or general market-entry strategy. This skill answers one question well: what is
moving in this niche this week.

## Prerequisites

This skill needs live browsing. Use this order of preference:

1. **Claude for Chrome extension** (preferred). Check that the extension is
   enabled and that Claude has permission to browse on the current tab. If not,
   tell the user:
   > Enable the Claude for Chrome extension and open a blank tab. I need to
   > drive the browser to scroll Reddit, X, and run Google searches with
   > verified dates.
2. **Playwright MCP** as a fallback if the Claude for Chrome extension is not
   available.
3. **WebSearch + WebFetch tools** as a last resort (less thorough on feed
   scrolling, because feeds are the primary signal source).

Pick the best available path and continue. Do not fake a scan you could not
perform (see the Rules).

## Modes / frameworks

This is a single linear workflow rather than a set of alternative approaches.
The source skill's method is retained in full because it is the validated
technique: browse like a human researcher, verify every date, synthesise into
themes, output one table.

**Mode A is the whole skill.** There is no alternate analytical mode, because
the value is in the browsing discipline and the date verification, not in a
framework applied afterwards.

---

## Step 1. Gather the niche

Ask the user, using a single-choice question if that tool is available:

```json
[
  {
    "question": "What niche do you want to research?",
    "header": "Niche",
    "multiSelect": false,
    "options": [
      {"label": "I will type my niche", "description": "Type the exact niche phrase after this"},
      {"label": "Pull from about-me.md", "description": "Use the niche and audience already in my voice files"}
    ]
  }
]
```

If a single-choice question tool is not available in the current agent, ask the
same question as plain text; the two options stay identical.

If the user picks "Pull from about-me.md", read the file from the project root.
If the file does not exist or does not name a clear niche, fall back to asking
the user to type it. Never guess a niche from filenames or partial context: a
wrong niche silently invalidates every downstream result.

## Step 2. Browse like a human researcher

Drive the browser through these actions in order. Verify publish dates on every
item. Exclude anything older than 7 days from today without exception.

### 2a. Reddit feed scanning

1. Navigate to https://www.reddit.com/ (home feed).
2. Scroll the feed. Load more posts.
3. Open niche-relevant posts. On each post, check the "posted X days ago"
   timestamp.
4. Discard posts older than 7 days.
5. Repeat with https://www.reddit.com/r/popular/.
6. Also search any niche-specific subreddits that come up while scrolling.

### 2b. X (Twitter) feed scanning

1. Navigate to https://x.com/home (For You feed).
2. Scroll multiple screens.
3. Open full threads for niche-relevant tweets.
4. Check the post timestamp on each thread.
5. Discard posts older than 7 days, even if engagement is high.

### 2c. Google web search

Run these searches one by one, open the top results, verify publish dates.

- `[niche] news` (set Tools, Any time, Past week)
- `[niche] launch` (past week)
- `[niche] controversy` (past week)
- `[niche] research` (past week)
- `[niche] regulation` (past week)

For each promising result:

1. Open the page.
2. Locate the visible publish date.
3. Verify it is within the last 7 days.
4. If the date is missing, unclear, or older than 7 days, exclude it.

## Step 3. Synthesise into themes

Collect a broad pool of verified, in-window items. Group related items into
themes. Each theme may combine social discussion and news coverage.

Select themes that show at least two of:

- Strong attention or discussion
- Clear disagreement or debate
- Novel insight or new information
- Real-world implications for the niche

Target 20 themes. Fewer is acceptable if genuinely limited (see the Rules).

## Step 4. Output

First line before the table:

```
As of [DD/MM/YYYY]
```

Then a markdown table with these exact columns:

```
| Theme / Emerging Story | Platforms (Reddit, X, News) | Key Communities / Accounts / Sources | Representative Links | Attention Signals | What's Happening or Being Debated | Why It Matters for [NICHE] | Shareable Angle |
```

No prose outside the table.

## Step 5. Offer the next move

After the table, ask:

> Any row here you want me to turn into a LinkedIn post? Call the post-writer
> skill with the row number, or the post-formatter skill to apply a framework.

If the post-writer skill is available in the current installation, name it
explicitly. If a post-formatter skill is not present, offer post-writer alone
rather than referring to something that does not exist.

---

## Conflict resolutions (decision rules)

**Rule 1: Target of 20 themes versus "fewer is acceptable."** The skill targets
20 and simultaneously forbids padding with weak items.
Resolution: 20 is a ceiling to aim for, not a quota to fill. A 12-theme table
where every row passes the two-of-four test in Step 3 beats a 20-theme table
with filler. Padding destroys the skill's core promise, which is that every row
is worth the reader's attention.

**Rule 2: "No prose outside the table" versus the next-move offer and the
shortfall notice.** Step 4 forbids prose, then Steps 4 and 5 require two
sentences.
Resolution: the table is the deliverable and stays prose-free. Two exceptions
exist and only two: the dated "As of" header line, and the single next-move
prompt. The shortfall notice ("fewer than 20 themes passed the filter") is also
a permitted one-liner, because hiding a shortfall would misrepresent the
result. Commentary, summary paragraphs, and method explanations remain
forbidden.

**Rule 3: High engagement versus out-of-window dates.** A viral post from 9
days ago has the strongest attention signal in the pool and is excluded
outright.
Resolution: the 7-day window is this skill's identity, not a tunable
parameter. It answers "what is happening this week." If the user needs
evergreen or all-time analysis, that is a different skill and you should say so
rather than quietly widening the window. When a strong item is excluded on
date grounds, that is the method working, not a failure.

**Rule 4: Browser availability versus completing the task.** The skill
prefers Claude for Chrome, falls back to Playwright MCP, then to WebSearch, and
finally refuses to fake the scan.
Resolution: degrade explicitly, in that order, and tell the user which path is
in use. If no path can cover feed scrolling on Reddit and X, say what is
missing. Never substitute plausible-looking invented stories for a scan you
could not run. A fabricated trend table is worse than no table, because it
looks exactly like a verified one.

---

## Step-by-step procedure

1. **Auto-start.** Skip the preamble entirely.
2. **Resolve prerequisites.** Pick the best available browsing path and tell
   the user only if the path is degraded or missing.
3. **Gather the niche** (Step 1). Do not infer it.
4. **Scan Reddit** (2a), then **X** (2b), then **Google** (2c), verifying a
   publish date on every candidate item. An unverifiable date means exclusion.
5. **Synthesise** into themes using the two-of-four test (Step 3).
6. **Output the dated header and the table** with the exact eight columns.
7. **Report any shortfall** in one line rather than padding.
8. **Offer the next move** with the row number.

---

## Output format

- One dated header line: `As of [DD/MM/YYYY]`.
- One markdown table, exactly the eight columns specified in Step 4, one row
  per theme, real links only.
- Optional one-line shortfall notice if fewer than 20 themes passed.
- One next-move prompt after the table.

That is the entire output. No executive summary, no methodology note, no
closing paragraph.

---

## Rules

- Never invent links, metrics, or dates.
- Exclude anything older than 7 days without exception.
- Verify every publish date before including an item. No shortcuts.
- Table only at the end. No commentary, no summary paragraph.
- If fewer than 20 themes pass the filter, say so. Do not pad with weak items.
- If Claude for Chrome is not available and neither Playwright MCP nor
  WebSearch can cover feed scrolling properly (Reddit and X), tell the user
  what is missing rather than faking the scan.
- British English throughout. DD/MM/YYYY date format.
- Never use em dashes.

---

## Confidence & unverified claims

**High confidence:** the workflow is concrete and directly executable by an
agent with live browsing, and every step has a pass/fail check. The output
contract (dated header, fixed eight columns, table only) is unambiguous, which
makes the result auditable: a reviewer can click any link and confirm the date.

**Medium confidence:** the five Google search templates (news, launch,
controversy, research, regulation) cover the most common story shapes but are
not exhaustive for every niche. A regulatory-heavy niche will surface
regulation stories; a consumer fashion niche may yield almost nothing from the
"regulation" query. Treat the five queries as a starting set and add
niche-specific queries when the first pass is thin, rather than reporting a
thin result as comprehensive.

**Low confidence / unverified:**
- **The 7-day window is a design choice, not a validated optimum.** It keeps
  the output current and shareable; it is not derived from data about how long
  a story stays relevant in any given niche. A slow-moving niche may have
  nothing meaningful inside 7 days, and that is a real limitation, not a sign
  the scan failed.
- **"Target 20 themes" is arbitrary.** There is no evidence that 20 is the
  right number for any purpose; it is a useful forcing function for breadth.
  Rule 1 exists to keep it from becoming a quota.
- **The two-of-four theme test is a judgement heuristic.** "Strong attention"
  and "novel insight" are subjective, and two different researchers applying
  the same test to the same pool will not produce identical tables. State the
  themes' evidence in the table itself so the reader can audit the judgement.
- **Step 5 depends on skills that may not be installed.** The original text
  names a post-writer skill and a post-formatter skill. Only refer to skills
  you can confirm exist in the current installation; otherwise phrase the
  offer generically.
- **Feed scanning is not reproducible.** Reddit and X home feeds are
  personalised and change between runs, so two scans minutes apart can return
  different items. This is a property of the method, not a defect, and it
  means the table is a snapshot of one browse session rather than an objective
  record of the week.
