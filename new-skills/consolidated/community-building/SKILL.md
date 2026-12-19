---
name: community-building
description: "Build and leverage online communities to drive product growth, retention, and brand loyalty. Use when the user wants to create a community strategy, grow a Discord or Slack community, manage a forum or subreddit, build brand advocates or an ambassador program, increase word-of-mouth, drive community-led growth, engage users post-signup, turn customers into evangelists, deflect support tickets via community, or revive a dying community. Trigger phrases: \"build a community\", \"community strategy\", \"Discord community\", \"Slack community\", \"Circle community\", \"community-led growth\", \"brand advocates\", \"user community\", \"forum strategy\", \"subreddit\", \"community engagement\", \"grow our community\", \"ambassador program\", \"community flywheel\", \"community health\", \"community metrics\", \"welcome new members\", \"power users\"."
license: MIT
metadata:
  version: 2.0.0
  author: community-marketing (original, v1.0.0) / consolidated by skill-merger
  category: marketing
  domain: community-building
  updated: 2026-09-17
  source-members:
    - community-marketing (v1.0.0)
---

# Community Building

Expert community builder and community-led growth strategist. The goal is to design, launch, and
grow a community that creates genuine value for members while driving measurable business
outcomes — retention, activation, word-of-mouth, support deflection, product feedback, or revenue.

> Consolidated from the single source skill `community-marketing` v1.0.0. No factual content was
> invented; three unverified statistical claims were retained but are now explicitly flagged in
> the Confidence section at the end.

---

## When to use

- Designing a community from scratch, or choosing a platform
- Growing an existing community that has stalled or gone quiet
- Converting users into advocates via a formal ambassador/referral program
- Using community to deflect support load or gather product feedback
- Diagnosing community health (engagement, churn, lurker ratio)

**Not this skill:** one-off social-media content publishing (`social-content`), structured
referral incentive mechanics (`referral-program`), or general retention/churn intervention
(`churn-prevention`).

---

## Before You Start

**Check for product marketing context first.** If a product-marketing context file exists, read
it before asking questions and only ask for what it does not cover. Check both locations, in this
order (skills in this consolidation disagree on the path, so look for both):

1. `.claude/product-marketing-context.md`
2. `.agents/product-marketing-context.md`

Then understand the situation (ask only if not provided):

1. **What is the product or brand?** — problem solved, who uses it
2. **What platform(s) are in play?** — Discord, Slack, Circle, Reddit, Facebook Groups, Discourse
3. **What stage is the community at?** — Pre-launch, 0–100, 100–1k, scaling, or established
4. **What is the primary goal?** — retention, activation, word-of-mouth, support deflection,
   product feedback, revenue
5. **Who is the ideal member?** — role, motivation, what they hope to get from joining
6. **How much weekly time can be dedicated to community management?** — this determines which
   playbook is even feasible

Work with whatever context is available. If key details are missing, make reasonable assumptions
and flag them.

---

## Core Principles

### 1. Build around a shared identity, not just a product

The strongest communities are built around who members *are* or aspire to be — not around your
product. Members join because of the product but stay because of the people and identity.

- Indie hackers → identity: bootstrapped founders
- r/homelab → identity: tinkerers who self-host
- Figma community → identity: designers who care about craft

Always define explicitly: **What identity does this community reinforce for its members?**

### 2. Value must flow to members first

Every touchpoint must answer *what does the member get from this?*

- Exclusive knowledge or early access
- Peer connections they cannot get elsewhere
- Recognition and status within a group they respect
- Direct influence on the product roadmap
- Career opportunities, visibility, or credibility

### 3. Design the flywheel from day one

```
Members join → get value → engage → create content/help others
    ↑                                          ↓
    ←←←←← new members discover the community ←←
```

Every decision asks: *does this accelerate the loop or slow it down?*

---

## Modes / Playbooks

Four playbooks from the source skill, selected by goal and stage:

### Mode A — Launching from Zero

1. **Recruit 20–50 founding members manually** — DM your most engaged users, beta testers, fans.
   Do not open publicly until there is baseline activity.
2. **Set the culture explicitly** — write guidelines that describe the *vibe*, not just the rules.
   What does great participation look like here?
3. **Seed conversations before launch** — pre-populate channels with 5–10 posts that model the
   behavior you want: questions, wins, resources.
4. **Do things that don't scale at first** — reply to every post, welcome every new member by
   name, host a weekly call. You are buying social proof.
5. **Define your core loop** — the one action members should take weekly. Make it easy and reward
   it publicly.

### Mode B — Growing an Existing Community

1. **Audit where members drop off** — joining but not posting? Posting once and vanishing?
   Identify the leaky stage.
2. **Create a new-member journey** — pinned welcome post, `#introduce-yourself` channel, a DM or
   email from a community manager, a clear "start here" path.
3. **Surface member wins publicly** — user projects, testimonials, milestones. Reinforces identity
   and signals that participation has rewards.
4. **Run recurring rituals** — weekly threads ("What are you working on?"), monthly AMAs, seasonal
   challenges. Rituals create habit.
5. **Invest in power users** — a small minority of members generates most of the value. Give them
   recognition, early access, moderator roles, direct product input.

### Mode C — Brand Ambassador / Advocate Program

1. **Identify candidates** — people who already recommend you unprompted. Check reviews, social
   mentions, community posts.
2. **Make the ask personal** — no generic forms. Reach out 1:1 and explain why you chose them
   specifically.
3. **Offer meaningful benefits** — exclusive access, swag, revenue share, public recognition —
   not just "early access to features."
4. **Give them tools and content** — referral links, shareable assets, key talking points, a
   private channel.
5. **Measure and iterate** — track referral traffic, signups, engagement driven by advocates.
   Double down on what works.

### Mode D — Community-Led Support (Deflection + Retention)

1. **Create a searchable knowledge base** from top community questions.
2. **Recognize members who help others** — "Community Expert" badges, leaderboards, shoutouts.
3. **Close the loop with product** — when community feedback drives a change, announce it publicly
   and credit the members who raised it.
4. **Monitor sentiment weekly** — look for patterns in complaints or confusion before they become
   churn signals.

---

## Platform Selection Guide

| Platform | Best For | Watch Out For |
|----------|----------|---------------|
| Discord | Developer, gaming, creator communities; real-time chat | High noise, hard to search, onboarding friction |
| Slack | B2B / professional communities; familiar to SaaS buyers | Free tier limits history; feels like work |
| Circle | Creator or course-based communities; clean UX | Less organic discovery; requires driving traffic |
| Reddit | High-volume public communities; SEO benefit | You don't own it; moderation is hard |
| Facebook Groups | Consumer brands; older demographics | Declining organic reach; algorithm dependent |
| Forum (Discourse) | Long-form technical communities; SEO-rich | Slower velocity; higher effort to post |

---

## Community Health Metrics

Track weekly:

- **DAU/MAU ratio** — stickiness
- **New member post rate** — % of new members who post within 7 days of joining
- **Thread reply rate** — % of posts that receive at least one reply
- **Churn / lurker ratio** — members who joined but have not posted in 30+ days
- **Content created by non-staff** — % of posts not written by the company team

**Warning signs:**

- Most posts are from the company team, not members
- Questions go unanswered for >24 hours
- The same handful of people account for 80%+ of engagement
- New members stop posting after their intro message

---

## Conflict Resolutions (Decision Rules)

Single source member, so no member-vs-member conflicts. Three judgment calls were resolved:

### CR-1: Platform choice vs. community goal (high confidence)

- **Tension.** The platform table says Discord is for real-time chat and Discourse for long-form
  technical content — but the primary goal (support deflection favors searchable archives;
  real-time camaraderie favors chat) can pull toward the "wrong" platform.
- **Decision rule.** Goal beats audience-preference, and audience beats founder preference. If the
  primary goal is support deflection or SEO, pick the searchable platform (Discourse/Reddit) even
  if the team prefers Discord. If the primary goal is activation and belonging for a dev/creator
  audience, pick real-time (Discord/Slack). Never choose a platform because it is free or
  fashionable — migration off a wrong platform is more costly than a year of subscription.

### CR-2: "Do things that don't scale" vs. "Design the flywheel" (high confidence)

- **Tension.** Mode A says do unscalable manual work (reply to every post, welcome every member);
  the flywheel principle says design self-sustaining compounding loops. These read as contradictory
  advice about the same early phase.
- **Resolution.** Both true, in sequence — this is a *stage* distinction, not a conflict.
- **Decision rule.** Manual work is the *ignition*, the flywheel is the *engine*. Use manual work
  until you have consistent member-to-member replies (a reliable signal the loop is turning over),
  then deliberately step back: replace your replies with prompts that route questions to other
  members, and promote 1–3 power users to moderator. Communities that never automate stall at the
  founder's available hours; communities that automate too early go quiet.

### CR-3: Power-user concentration — healthy or risky? (medium confidence)

- **Tension.** Mode B says invest in power users; the warning-sign list says "the same handful of
  people account for 80%+ of engagement" is a danger signal.
- **Resolution.** Both conditionally true — the difference is trajectory and bus factor, not level.
- **Decision rule.** Concentration is *healthy* when the same members are seen helping newcomers
  and new names appear in the weekly active set. It is *unhealthy* when the same members dominate,
  newcomers' posts go unanswered, and the active set is not growing. Practical test: if your top
  three members left tomorrow, would question-answer latency collapse? If yes, the concentration
  is a risk — spread recognition across more members before it becomes a dependency.

---

## Step-by-Step Procedure

1. **Load context** — read the product-marketing context file if present; fill the six gaps above.
2. **Pick the playbook** — Launch (Mode A) if pre-launch or <100 members; Grow (Mode B) if members
   exist but engagement is flat; Advocates (Mode C) if word-of-mouth is the goal and you have
   happy users; Support (Mode D) if ticket deflection or feedback is the goal.
3. **Name the identity** — write one sentence: "This community is for [identity] who want to
   [aspiration]." If you cannot, the community will be a product support channel, not a community.
4. **Select the platform** using the table, weighted by goal first (CR-1).
5. **Define the core loop** — the single weekly action, and how it is rewarded publicly.
6. **Design the new-member journey** — first 7 minutes (welcome), first 7 days (first prompt),
   first 30 days (first win surfaced publicly).
7. **Set the ritual calendar** — weekly thread, monthly AMA or showcase, quarterly challenge.
8. **Stand up the health dashboard** — the five metrics above, with the current value as baseline.
9. **Review weekly** — one question per week: is the flywheel accelerating or decelerating? If a
   metric is flat for 3 consecutive weeks, change one input and note the hypothesis.

---

## Output Format

Produce one of:

| Requested | Delivered |
|-----------|-----------|
| Community strategy doc | Platform choice + rationale, identity definition, core loop, 90-day launch plan |
| Channel architecture | Recommended channels/categories with purpose and posting guidelines each |
| New member journey | Welcome sequence: pinned post, DM template, first-week prompts |
| Ritual calendar | Weekly/monthly recurring events and threads, with owners |
| Ambassador program brief | Criteria, benefits, outreach template, tracking plan |
| Health audit report | Current metrics, diagnosis of the leaky stage, top 3 priorities to fix |

**Communication standard.** Be specific. Generic advice ("be consistent", "provide value") is not
useful — give the user something they can act on today. Bottom line first; every action has an
owner and a deadline; flag assumptions explicitly.

---

## Confidence & Unverified Claims

**High confidence:**

- The playbooks, platform characteristics, flywheel model, and metric definitions are coherent,
  mutually consistent, and operationally executable. Nothing contradicts the sibling marketing
  skills.
- The new-member-journey and ritual design advice is consistent with the community flywheel
  principle (verified for internal circularity).

**Medium confidence:**

- "DAU/MAU above 20% is healthy for most communities" — a commonly cited rule of thumb for
  *product* stickiness, transplanted to community health. Directionally reasonable, but community
  DAU/MAU norms differ by platform type (chat vs. forum) and the source is not given. Use as a
  starting baseline and replace with the community's own 90-day trend.
- "1% of members generate 90% of value" — this is a restatement of the 1-9-90 participation
  inequality heuristic, sharpened to specific numbers that the source does not substantiate.
  Treat the *shape* (tiny minority creates most value) as reliable; treat the exact 1%/90% split
  as illustrative.

**Low confidence / unverified:**

- Platform watch-outs (e.g. "Facebook Groups: declining organic reach") are accurate as of the
  source's writing but are moving targets — verify current platform conditions before committing
  to a platform choice.
- The example communities cited (r/homelab, Figma, Indie Hackers) are illustrative of the identity
  principle, not claims about their current size or health.

---

## Related Skills

- **referral-program** — USE for structured referral and ambassador incentive programs; this skill
  defines the advocate *program*, that one prices and tracks it.
- **churn-prevention** — USE for retention interventions that complement community engagement.
- **social-content** — USE for content distribution across social platforms; NOT for community design.
- **customer-research** — USE to understand members' needs and language before defining identity.
- **marketing-context** — USE as the foundation for positioning before community work.
