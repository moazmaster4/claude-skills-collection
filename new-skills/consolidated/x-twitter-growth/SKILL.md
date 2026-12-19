---
name: x-twitter-growth
description: "X/Twitter growth engine for building audience, crafting viral content, and analyzing engagement. Use when the user wants to grow on X/Twitter, write tweets or threads, analyze their X profile, research competitors on X, plan a posting strategy, optimize engagement, or build a content calendar for X. Complements social-content (generic multi-platform) with X-specific depth: algorithm mechanics, thread engineering, reply strategy, profile optimization, and competitive intelligence."
license: MIT
metadata:
  version: 2.0.0
  author: Alireza Rezvani (merged & corrected)
  category: marketing
  updated: 2026-09-17
  source_members:
    - x-twitter-growth (v1.0.0)
---

# X/Twitter Growth Engine

X-specific growth skill: profile optimization, competitive intelligence, content
creation, algorithm mechanics, and a week-by-week growth playbook.

For general multi-platform content, see `social-content`. For cross-platform
analytics, see `social-media-analyzer`. For overall social strategy and calendar
planning, see `social-media-manager`. This skill goes deep on X only.

## When to Use

| Need | Use |
|------|-----|
| Write a tweet, thread, or hook set | **This skill** |
| Audit an X profile (bio, pinned, cadence, reply ratio) | **This skill** |
| Analyze competitors on X | **This skill** + web search |
| X-specific posting strategy / cadence | **This skill** |
| X algorithm signals and reach killers | **This skill** |
| Plan content across LinkedIn + X + Instagram | `social-content` |
| Engagement metrics across platforms | `social-media-analyzer` |
| Overall social strategy | `social-media-manager` |

**Trigger phrases:** "grow on X", "grow on Twitter", "write a thread", "tweet
hooks", "X profile audit", "Twitter content calendar", "analyze competitors on
X", "increase X followers", "posting cadence", "reply strategy".

## Important: How the Scripts Work

All five scripts are **offline, stdlib-only Python**. None of them call the X
API, scrape x.com, or fetch live analytics. They are deterministic generators,
heuristics, and local snapshot stores:

- They **cannot** read a profile, follower count, or tweet history on their own.
- You (the model) supply the data: either as CLI flags, or by doing the web
  search yourself and feeding results in via `--import`.
- This matters for competitive intelligence especially — the analysis is only as
good as the data you gather and hand it.

This is a deliberate design (no API keys, no rate limits, CI-friendly), not a
limitation to work around silently. Always tell the user when a step requires
them to supply numbers or that you gathered data via web search.

---

## Modes

This skill has five modes. Each is a named approach credited to its source.

### Mode 1 — Profile Audit (source: x-twitter-growth Step 1)

Audit the current X presence before any growth work.

**Bio checklist:**
- [ ] Clear value proposition in the first line (who you help + how)
- [ ] Specific niche — not "entrepreneur | thinker | builder"
- [ ] Social proof element (followers, title, metric, brand)
- [ ] CTA or link (newsletter, product, site)
- [ ] No hashtags in bio (signals amateur)

**Pinned tweet:**
- [ ] Exists and is less than 30 days old
- [ ] Showcases best work or strongest hook
- [ ] Has a clear CTA (follow, subscribe, read)

**Recent activity (last 30 posts):**
- [ ] Posting frequency: minimum 1x/day, ideal 3-5x/day
- [ ] Mix of formats: tweets, threads, replies, quotes
- [ ] Reply ratio: >30% of activity should be replies
- [ ] Engagement trend: improving, flat, or declining

```bash
# Supply the profile facts yourself — the script cannot fetch them
python3 scripts/profile_auditor.py \
  --handle "@username" \
  --bio "Helping indie hackers ship faster" \
  --followers 2400 --following 310 \
  --posts-per-week 18 --reply-ratio 0.45 \
  --has-pinned --pinned-age-days 12 --has-link --json
```

Available flags: `--handle`, `--bio`, `--followers`, `--following`,
`--posts-per-week`, `--reply-ratio` (0-1), `--has-pinned`, `--pinned-age-days`,
`--has-link`, `--json`.

### Mode 2 — Competitive Intelligence (source: x-twitter-growth Step 2)

Research competitors and successful accounts in the niche using web search.

**Process:**
1. Search `site:x.com "topic" min_faves:100` to find high-performing content
2. Identify 5-10 accounts in the niche with strong engagement
3. For each, extract: posting frequency, content types, hook patterns,
   engagement rates
4. Hand the gathered data to the analyzer — it does not fetch it:

```bash
# Gather account data via web search first, then import it as JSON
python3 scripts/competitor_analyzer.py --import competitors.json --json

# Or pass handles to get a structured template to fill in
python3 scripts/competitor_analyzer.py --handles "@acc1" "@acc2" "@acc3"
```

> Note: `--handles` alone produces a scaffold to complete; the real analysis runs
> on imported data. Available flags: `--handles`, `--import FILE`, `--json`.

**What to extract per competitor:**
- **Hook patterns** — how do top posts start? Question? Bold claim? Statistic?
- **Content themes** — what 3-5 topics get the most engagement?
- **Format mix** — ratio of tweets vs threads vs replies vs quotes
- **Posting times** — when do their best posts go out?
- **Engagement triggers** — what makes people reply vs like vs retweet?

### Mode 3 — Content Creation (source: x-twitter-growth Step 3)

**Tweet types, ordered by growth impact:**

#### 1. Threads (highest reach, highest follow conversion)

Structure:
- Tweet 1: Hook — must stop the scroll in under 7 words
- Tweet 2: Context or promise ("Here's what I learned:")
- Tweets 3-N: one idea per tweet, each standalone-worthy
- Final tweet: summary + explicit CTA ("Follow @handle for more")
- Reply to tweet 1: restate hook + "Follow for more [topic]"

Rules:
- 5-12 tweets optimal (under 5 feels thin, over 12 loses people)
- Each tweet should make sense if read alone
- Use line breaks for readability
- No tweet should be a wall of text (3-4 lines max)
- Number the tweets or use "↓" in tweet 1

#### 2. Atomic tweets (breadth, impression farming)

Formats that work:
- Observation: "[Thing] is underrated. Here's why:"
- Listicle: "10 tools I use daily:\n\n1. X — for Y"
- Contrarian: "Unpopular opinion: [statement]"
- Lesson: "I [did X] for [time]. Biggest lesson:"
- Framework: "[Concept] explained in 30 seconds:"

Rules:
- Shorter posts get more engagement
- One idea per tweet
- No links in tweet body (algorithm penalizes external links — put the link in a reply)
- Question tweets drive replies (replies are a strong ranking signal)

#### 3. Quote tweets (authority building)

Formula: original tweet + your unique take.
- Add data the original missed
- Provide a counterpoint or nuance
- Share personal experience that validates or contradicts
- Never just say "This" or "So true"

#### 4. Replies (network growth, fastest path to visibility)

- Reply to accounts 2-10x your size
- Add genuine value, not "great post!"
- Be first to reply on accounts with large audiences
- Your reply IS your content — make it tweet-worthy
- Controversial/insightful replies get quote-tweeted (free reach)

```bash
python3 scripts/tweet_composer.py --type thread  --topic "your topic" --tweets 8
python3 scripts/tweet_composer.py --type hooks   --topic "your topic" --count 10
python3 scripts/tweet_composer.py --type tweet   --topic "your topic"
python3 scripts/tweet_composer.py --validate "Tweet text to check against the rules"
```

Available flags: `--type {tweet,thread,hooks,validate}`, `--topic`, `--tweets N`
(thread length), `--count N` (hooks), `--validate "text"`, `--json`.

### Mode 4 — Algorithm Mechanics (source: x-twitter-growth Step 4)

**What X rewards** — see `references/algorithm-signals.md` for the full tiered
table. Summary:

| Signal | Weight | Action |
|--------|--------|--------|
| Replies received | Very high | Write reply-worthy content (questions, debates) |
| Time spent reading | High | Threads, longer posts with line breaks |
| Profile visits from tweet | High | Curiosity gaps, tease expertise |
| Bookmarks | High | Tactical, save-worthy content (lists, frameworks) |
| Retweets/Quotes | Medium | Shareable insights, bold takes |
| Likes | Low-medium | Easy agreement, relatable content |
| Link clicks | Penalized | Never put links in tweet body — use a reply |

**What kills reach:**
- Links in the tweet body (put in the first reply instead)
- Editing a post shortly after publishing (delete and repost instead)
- Posting and immediately going offline (no early engagement)
- More than 2 hashtags
- Tagging people who don't engage back
- Threads with inconsistent quality (one weak tweet tanks the whole thread)

**Optimal posting cadence** (heuristic, adjust to observed results):

| Account size | Posts/day | Threads/week | Replies/day |
|-------------|-----------|--------------|-------------|
| < 1K followers | 2-3 | 1-2 | 10-20 |
| 1K-10K | 3-5 | 2-3 | 5-15 |
| 10K-50K | 3-7 | 2-4 | 5-10 |
| 50K+ | 2-5 | 1-3 | 5-10 |

**Optimal timing (UTC)** — 12:00-14:00 (US East morning / EU afternoon),
16:00-18:00 (US afternoon peak), 21:00-23:00 (US evening), 07:00-08:00 (EU
morning). Tuesday-Thursday for B2B; weekends for consumer/lifestyle.

### Mode 5 — Growth Playbook + Calendar (source: x-twitter-growth Steps 5-6)

**Week 1-2 — Foundation:**
1. Optimize bio and pinned tweet (Mode 1)
2. Identify 20 accounts in the niche to engage with daily
3. Reply 10-20 times per day to larger accounts (genuine value only)
4. Post 2-3 atomic tweets per day testing different formats
5. Publish 1 thread

**Week 3-4 — Pattern recognition:**
1. Review which formats got the most engagement
2. Double down on the top 2 content formats
3. Increase to 3-5 posts per day
4. Publish 2-3 threads per week
5. Start quote-tweeting relevant content daily

**Month 2+ — Scale:**
1. Develop 3-5 recurring content series (e.g., "Friday Framework")
2. Cross-pollinate: repurpose threads as LinkedIn posts, newsletter content
3. Build reply relationships with 5-10 accounts your size (mutual engagement)
4. Experiment with Spaces/audio if relevant to the niche
5. Track growth:

```bash
# Record a snapshot (repeat weekly)
python3 scripts/growth_tracker.py --handle "@username" --record \
  --followers 3100 --following 290 --eng-rate 4.2 --posts-week 22 \
  --notes "Thread on CI/CD performed best"

# Report trend over a period
python3 scripts/growth_tracker.py --handle "@username" --report --period 30d

# Project when a follower target will be reached
python3 scripts/growth_tracker.py --handle "@username" --milestone --target 5000
```

Available flags: `--handle` (required), `--record`, `--report`, `--milestone`,
`--followers`, `--following`, `--eng-rate`, `--posts-week`, `--notes`,
`--period {7d,30d,90d,all}`, `--target`, `--json`.
> `--period` applies to `--report` only. Calling the script with just `--handle`
> and `--period` does nothing — an action flag (`--record` / `--report` /
> `--milestone`) is required.

**Content calendar generation:**

```bash
python3 scripts/content_planner.py --niche "your niche" --frequency 5 --weeks 2
```

Generates a posting plan with daily post topics and hook suggestions, thread
outlines, reply targets, and posting times. Available flags: `--niche`
(required), `--frequency` (posts per day), `--weeks`, `--start YYYY-MM-DD`,
`--json`.

---

## Step-by-Step Procedure

Run the modes in this order for a full growth engagement:

1. **Profile audit (Mode 1).** Ask the user for their handle, current bio,
   follower count, posts/week, reply ratio, pinned-tweet status. Run
   `profile_auditor.py` with those values. Report gaps against the checklists.
2. **Competitive intel (Mode 2).** Web-search the niche on x.com; gather 5-10
   accounts. Write the data to a JSON file and run `competitor_analyzer.py
   --import`. Extract hook patterns, themes, format mix, posting times.
3. **Content creation (Mode 3).** Run `tweet_composer.py` to draft threads and
   hook sets; validate drafts with `--validate`. Apply the format rules by hand —
   the composer generates structure, you supply the insight.
4. **Strategy (Mode 4).** Pick the cadence row matching the account size; pick
   posting times from the UTC table converted to the audience's timezone.
5. **Playbook (Mode 5).** Assign the week 1-2 / 3-4 / month-2+ actions; generate
   a calendar with `content_planner.py`.
6. **Measure.** Have the user record weekly snapshots with `growth_tracker.py
   --record` and review `--report --period 30d` every two weeks. If growth is
   flat for 3+ weeks, return to step 2 and re-audit the format mix.

## Output Format

For any deliverable, produce:

1. **Findings** — a markdown table of issues/opportunities (bio, pinned, cadence,
   format mix) with severity (blocking / hurting / polish)
2. **Recommendations** — numbered, each with the specific change and the expected
   effect
3. **Ready-to-post drafts** — actual tweet/thread text in a code block, not a
   description of what to write
4. **Calendar** — if requested, a table: day | time (UTC + local) | format | topic
   | hook
5. **Measurement plan** — which `growth_tracker.py` snapshots to record and when
   to review them

## Common Pitfalls

1. **Posting links directly** — always put links in the first reply, never in the
   post body.
2. **Thread tweet 1 is weak** — if the hook doesn't stop scrolling, nothing else
   matters.
3. **Inconsistent posting** — daily consistency beats occasional bangers.
4. **Only broadcasting** — replies and engagement are 50%+ of growth, not just
   posting.
5. **Generic bio** — "Helping people do things" tells nobody anything.
6. **Copying formats without adapting** — what works in one niche's X community
   does not automatically transfer to another.
7. **Treating scripts as if they read X** — they don't. Feeding them placeholder
   data produces placeholder advice.

## Scripts

| Script | Purpose | Offline? |
|--------|---------|----------|
| `scripts/profile_auditor.py` | Score a profile against bio/pinned/cadence heuristics | Yes — you supply the numbers |
| `scripts/tweet_composer.py` | Generate tweets, threads, and hook sets; validate draft text | Yes |
| `scripts/competitor_analyzer.py` | Analyze competitor accounts from imported JSON | Yes — gather data via web search first |
| `scripts/content_planner.py` | Generate weekly/monthly content calendars | Yes |
| `scripts/growth_tracker.py` | Record and report follower/engagement snapshots | Yes — local store only |

## References

| Reference | Description |
|-----------|-------------|
| [algorithm-signals.md](references/algorithm-signals.md) | Tiered ranking factors, format performance, timing, thread mechanics, subscriber advantages |

## Related Skills

- `social-content` — multi-platform content creation
- `social-media-manager` — overall social strategy
- `social-media-analyzer` — cross-platform analytics
- `content-production` — long-form content that feeds X threads
- `copywriting` — headline and hook writing techniques

## Confidence & Unverified Claims

**High confidence:** the script CLI interfaces (verified against the source);
the content taxonomy (threads / atomic / quote / reply) and its structure rules;
the profile audit checklists; the playbook phasing. These are durable
practitioner guidance and the skill is internally consistent.

**Low confidence / unverified — treat as heuristics, not facts:**
- The algorithm signal weights are ordered by plausibility, not by published
  weights. X open-sourced its ranking algorithm in 2023, but these tier
  assignments come from community testing and third-party tool reporting, not
  from X. Do not present them as official.
- **"Editing a post shortly after publishing suppresses reach"** — widely
  repeated creator folklore; I could not source it. Keep the guidance (delete and
  repost rather than edit) but do not assert the mechanism as confirmed.
- **Subscriber character limits** — the reference document states "up to 4,000
  chars for Premium+". This is very likely outdated; paid tiers have had far
  higher limits. Before quoting any number, verify the current limit at
  help.x.com. This merged skill deliberately removes the specific figure.
- **"Image tweets get 2-3x engagement vs text-only"** — directionally plausible,
  unsourced. Present as "image posts generally outperform text-only" if at all.
- **Posting-time UTC slots and day-of-week guidance** — reasonable starting
  defaults, but they are US/EU-centric and must be validated against the
  account's own audience analytics. Do not apply them to an Asia-Pacific
  audience without adjusting.
- **Cadence table targets** — heuristics from practitioner consensus, not
  measured optima. Use as a starting point and tune from `growth_tracker.py`
  data.

**Ethical note:** reply strategy here is "add genuine value to larger accounts,"
not engagement-farm spam. Coaching a user to mass-reply with low-value comments
harms their reputation and the platform. Keep the value-first constraint when
advising on reply volume.
