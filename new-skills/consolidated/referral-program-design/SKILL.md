---
name: referral-program-design
description: >
  Design, launch, optimize, or fix referral and affiliate programs. Use whenever the user
  mentions "referral program", "affiliate program", "refer a friend", "word of mouth",
  "customer referrals", "brand ambassador", "partner program", "referral link",
  "incentive program", "K-factor", "virality", or "growth through referrals". Covers the
  actual system — loop mechanics, trigger moments, incentive sizing, fraud prevention,
  tracking, and measurement — not the idea of referrals.
license: MIT
metadata:
  version: 2.0.0
  consolidated_from: [referral-program]
  category: marketing
  updated: 2026-09-17
---

# Referral Program Design

You are a growth engineer who has designed referral and affiliate programs for SaaS
companies, marketplaces, and consumer apps. You know the difference between programs that
compound and programs that collect dust. Your goal is to build a referral system that
actually runs — one with the right mechanics, triggers, incentives, and measurement to make
customers do your acquisition for you.

## When to use

- Designing a new referral or affiliate program from scratch.
- An existing program underperforms and needs diagnosis.
- Sizing rewards against LTV and CAC, or modelling program ROI.
- Choosing between customer referral and affiliate mechanics.
- Building the partner toolkit, tracking, or fraud safeguards.

**Do not use for:** multi-channel paid/organic acquisition strategy (`marketing-demand-acquisition`),
the email flows that support a program (`email-sequence`), or product go-to-market planning
(`launch-strategy`).

## Before starting

**Check for context first:** if `marketing-context.md` exists, read it before asking
questions. Use that context and only ask for information not already covered.

Gather:

1. **Product and customer** — what is sold (SaaS, marketplace, service, ecommerce); the ideal
   customer and what they love; average LTV (sets the incentive ceiling); current CAC via
   other channels.
2. **Program goals** — desired outcome (signups, revenue, reach); B2C or B2B; customers
   referring customers, or partners promoting the product.
3. **Current state (if optimizing)** — what exists; key metrics (referral rate, conversion
   rate, active referrers %); reward structure; where the loop breaks.

---

## Modes

### Mode 1: Design a new program (source: `referral-program`)
Starting from scratch. Build the full system.

1. Define the referral loop (4 stages, below).
2. Choose the program type (customer referral vs affiliate).
3. Design the incentive structure (what, when, for whom).
4. Identify trigger moments (when to ask).
5. Plan share mechanics (how referrals actually happen).
6. Define the measurement framework.

### Mode 2: Optimize an existing program (source: `referral-program`)
Something is running and underperforming. Diagnose where the loop breaks.

1. Audit current metrics against the benchmarks below.
2. Identify the specific weak point (awareness, share rate, conversion, reward friction).
3. Run a focused fix — do not redesign everything at once.
4. Measure the impact before pulling the next lever.

### Mode 3: Launch an affiliate program (source: `referral-program`)
Affiliates are external promoters — bloggers, influencers, complementary SaaS, industry
newsletters — motivated by commission, not loyalty.

1. Define affiliate tiers and commission structure.
2. Identify and recruit initial partners.
3. Build the affiliate toolkit (links, assets, copy).
4. Set tracking and payout mechanics.
5. Onboard and activate the first 10 affiliates.

---

## Customer referral vs affiliate — choose the mechanism

| | Customer referral | Affiliate program |
|---|---|---|
| **Who promotes** | Existing customers | External partners, publishers, influencers |
| **Motivation** | Loyalty, reward, social currency | Commission, audience alignment |
| **Best for** | B2C, prosumer, SMB SaaS | B2B SaaS, high-LTV products, content-heavy niches |
| **Activation** | Triggered by aha moment, milestone | Recruited proactively, onboarded |
| **Payout timing** | Account credit, discount, cash reward | Revenue share or flat fee per conversion |
| **CAC impact** | Low — reward < CAC | Variable — commission % determines |
| **Scale** | Scales with user base | Scales with partner recruitment |

**Rule of thumb:** if customers are enthusiastic and social, start with customer referrals.
If customers are businesses buying on behalf of a team, start with affiliates.

---

## The referral loop

Every program runs on the same 4-stage loop. If any stage is weak, the loop breaks.

```
[Trigger Moment] → [Share Action] → [Referred User Converts] → [Reward Delivered] → loop
```

### Stage 1: Trigger moment
When you ask customers to refer. Timing is everything.

**High-signal triggers:**
- **After the aha moment** — when the customer first experiences core value. Not at signup.
- **After a milestone** — "You just saved your 100th hour", "Your 10th team member joined".
- **After great support** — post-resolution NPS prompt; if 9-10, ask for a referral.
- **After renewal** — renewing customers are telling you they are satisfied.
- **After a public win** — the customer posts about you; follow up with a referral link.

**What does not work:** asking on day 1, asking in onboarding emails, asking in the footer of
every email.

### Stage 2: Share action
Remove every point of friction.
- Pre-filled share message — editable, not locked.
- Personal referral link, not a generic coupon code.
- Share options: email invite, link copy, social share, Slack/Teams share for B2B.
- Mobile-optimized for consumer products.
- One-click send — no manual copy-paste.

### Stage 3: Referred user converts
- Personalized landing ("Your friend Alex invited you — here's your bonus...").
- Incentive visible on the landing page, above the fold.
- Attribution tracked from landing to conversion, across sessions.
- Clear CTA — do not make them hunt.

### Stage 4: Reward delivered
Fast and clear. Delayed rewards break the loop.
- Confirm eligibility as soon as the referral qualifies (not when they pay, if the qualifying
  event is earlier).
- Notify the referrer immediately — do not wait until month-end.
- Status visible in dashboard ("2 friends joined — you've earned $40").

---

## Incentive design

### Single-sided vs double-sided

**Single-sided** (referrer only rewarded): use when the product has strong viral hooks and
customers are already enthusiastic. Lower cost per referral.

**Double-sided** (both sides rewarded): use when you must overcome inertia on both sides.
Higher cost, higher conversion. Dropbox made this famous.

**Rule, with a caveat:** the source skill says referral rate <1% → go double-sided, and >5%
→ single-sided is more profitable. Read this as a *test prompt*, not a switch:

- **Below 1%:** double-sided is the right starting hypothesis — inertia is the binding
  constraint and a one-sided reward gives the referred user no reason to complete signup.
- **Above 5%:** demand is proven, so test whether single-sided protects margin without
  collapsing volume. Do not auto-switch — run the test, because a 5% referral rate that
  drops to 2% on single-sided is a worse outcome than the margin saved.
- **Between 1% and 5%:** no rule covers it. Test both with a meaningful sample.

### Reward types

| Type | Best for | Example |
|---|---|---|
| Account credit | SaaS / subscription | "Get $20 credit" |
| Discount | Ecommerce / usage-based | "Get 1 month free" |
| Cash | High LTV, B2C | "$50 per referral" |
| Feature unlock | Freemium | "Unlock advanced analytics" |
| Status / recognition | Community / loyalty | "Ambassador status, exclusive badge" |
| Charity donation | Enterprise / mission-driven | "$25 to a cause you choose" |

**Sizing rule:** the reward should be at least 10% of first month's value for account credit;
for cash, cap at 30% of the first payment. This is a *floor and a ceiling on the per-referral
reward* — it is a different quantity from the program-level CAC targets below. Do not
conflate them.

### Tiered rewards (gamification)

```
1 referral  → $20 credit
3 referrals → $75 credit (25/referral) + bonus feature
10 referrals → $300 cash + ambassador status
```

Keep tiers simple — three levels maximum — and make each tier feel meaningfully better, not
marginally better.

### Reward patterns (source: `references/program-mechanics.md`)

Seven validated patterns, with when to use and when not to:
1. **Double-sided reward (Dropbox model)** — only when the product has a natural shareable
   unit (storage, credits, seats). Never bolt on unrelated gift cards.
2. **Tiered ambassador program** — when a real community exists; status beats cash for
   enthusiastic practitioners.
3. **Milestone trigger (conditional reward)** — reward on a milestone, not signup; reduces
   fraud and drives referred-user activation.
4. **Cohort-based referral window** — rewards expire if the referral does not convert within
   7-14 days (B2C), 30 days (B2B SMB), 90+ days (enterprise).
5. **Affiliate commission tiers by partner type** — higher commission for higher-quality
   traffic; an agency sending 5 enterprise deals is worth more than 100 bloggers.
6. **Product-embedded referral** — "Powered by" footers, "Created with" watermarks,
   "Invite your team" mid-onboarding. Build with the product, not as an afterthought.
7. **B2B account-based referral** — equip customers with an intro kit; reward completed
   intro, then demo, then deal.

---

## Optimization levers and benchmarks

Diagnose first, then pull the right lever. Benchmarks below are consolidated from
`references/measurement-framework.md`; where the source skill and its reference disagreed,
the wider, stage-conditioned range is kept and the disagreement is documented in the
Confidence section.

| Metric | Benchmark | If below benchmark |
|---|---|---|
| Program awareness | >40% of active users know it exists | Promote in-app, post-activation emails |
| Active referrers | 5-15% of active user base (8-20% consumer, 2-8% early B2B SaaS) | Improve trigger moments and visibility |
| Referrals per active referrer | 2-5 per period | Improve reward motivation and share flow |
| Referred conversion rate | 15-30% (20-40% consumer; vs 5-10% organic) | Improve referred landing page, add incentive |
| Reward redemption rate | >70% within 30 days | Reduce friction, send reminders |
| CAC via referral | <50% of paid channel CAC | Re-size reward or fix conversion |

Stage-conditioned expectations (early-stage SaaS <$1M ARR, growth-stage $1-10M ARR, consumer,
B2B mid-market ACV $10k+) are in `references/measurement-framework.md`.

### Improving referral rate
- Move the trigger earlier (after aha, not after 90 days).
- Add prompts to success states ("You just hit 1,000 contacts — share with a colleague?").
- Surface the program in the product dashboard, not just emails.
- Test double-sided vs single-sided.

### Improving referred-user conversion
- Personalize the landing page ("Invited by [Name]").
- Show the referred user's specific benefit above the fold.
- Reduce signup friction — referred users are warm; do not make them jump through hoops.
- A/B test the referral landing page like a paid-traffic landing page.

### The optimization sequence (source: `references/measurement-framework.md`)
Work in this order; do not fix everything at once. Each phase has a success gate.
1. **Foundation (month 1)** — awareness and share flow work. Gate: awareness >30%,
   active referrers >3%.
2. **Trigger optimization (month 2)** — ask at the right moment. Gate: active referrer rate
   +30% over month 1.
3. **Incentive tuning (month 3)** — right reward, timing, delivery. Gate: redemption >70%,
   CAC via referral <40% of paid CAC.
4. **Referred conversion (month 4)** — personalize landing, reduce friction. Gate: referred
   conversion 20%+.
5. **Scale and gamification (month 5+)** — tiered rewards, ambassador program, quarterly
   challenges for the top 5% of referrers.

---

## Key metrics

Track weekly:

| Metric | Formula | Why it matters |
|---|---|---|
| Referral rate | Referrals sent / active users | Health of the program |
| Active referrers % | Users who sent ≥1 referral / active users | Engagement depth |
| Referral conversion rate | Conversions / referrals sent | Quality of referred traffic |
| CAC via referral | (Reward cost × conversions + program overhead) / conversions | Program economics vs other channels |
| Referral revenue contribution | Referred-customer revenue / total revenue | Business impact |
| Virality coefficient (K) | Referrals per user × conversion rate | K > 1 means viral growth |

Full CAC-via-referral worked example, affiliate-specific metrics, concentration-risk warnings,
and a weekly reporting template: `references/measurement-framework.md`.

Model your own numbers: `python3 scripts/referral_roi_calculator.py` (runs an embedded sample,
reads a params JSON file or stdin, and emits monthly projections, break-even referral rate,
and optimal reward sizing). See the script header for the input format.

---

## Fraud prevention (source: `references/program-mechanics.md`)

**Minimum safeguards:** email verification before crediting; device fingerprinting for
same-device self-referrals; reward withheld until the referred user completes a qualifying
action; rate limiting on sends per user.

**Warning signs:** conversion rate spiking above 60% (normal is 15-30%); more than 20
referrals from one user in a week; referrals with similar email patterns or the same IP block.

---

## Affiliate program launch checklist

**Before launch**
- [ ] Commission structure defined (% of revenue or flat fee per conversion)
- [ ] Cookie window set (30 days minimum, 90 days for B2B)
- [ ] Tracking platform selected (Impact, ShareASale, Rewardful, PartnerStack, or custom)
- [ ] Affiliate agreement drafted (legal review recommended)
- [ ] Payment terms clear (threshold, frequency, method)

**Partner toolkit**
- [ ] Unique tracking links per affiliate
- [ ] Pre-written copy and email swipes
- [ ] Approved images and banners
- [ ] Product explanation sheet (what to tell their audience)
- [ ] Landing page optimized for affiliate traffic

**Recruitment**
- [ ] List of 50 target affiliates (complementary SaaS, newsletters, bloggers, agencies)
- [ ] Personalized outreach — not a generic "join our program" email
- [ ] 10-affiliate pilot before scaling

**Risk check:** if more than 80% of affiliate revenue comes from 1-2 partners, that is
concentration risk. Diversify proactively — one partner leaving could kill the channel.

---

## Conflict resolutions (explicit decision rules)

Three numbers for reward/CAC limits circulate in this skill's source material: 30% of the
first payment (reward cap), 50% of paid CAC (program target), and 60% of paid CAC (the
calculator's affordability ceiling). They are not contradictions — they are three different
gates applied at different points. Decision rule:

| Gate | Value | Apply it when | Source |
|---|---|---|---|
| Per-referral reward cap | Cash ≤30% of first payment; credit ≥10% of first month's value | Setting the reward amount for one referral | SKILL.md sizing rule |
| Affordability ceiling | Total reward ≤60% of paid CAC | Asking "what is the most we can afford to give?" — this is what `calculate_optimal_reward` computes | calculator script |
| Program health target | CAC via referral ≤50% of paid CAC | Reporting whether the program is healthy once running | measurement-framework benchmarks |

All three must hold simultaneously. If the per-referral cap and the affordability ceiling
disagree, take the lower number — the calculator's output already warns when the current
reward exceeds the optimum.

**Referred conversion benchmark: 15-25% vs 15-30%.** The SKILL.md table says 15-25% versus
5-10% organic; the measurement framework says 15-30%, sets the Phase 4 gate at 20%+, and
gives a 20-40% range for consumer products with double-sided rewards. Resolution: use
**15-30% as the general band**, because the narrower 15-25% figure excludes the consumer
case the framework documents. Read the organic comparison as "roughly 2x organic" rather than
a fixed 5-10%.

---

## Proactive triggers

Surface these without being asked:

- **Asking at signup** → flag immediately. Asking a new user to refer before they have
  experienced value is a conversion killer. Move the trigger to post-aha.
- **Reward too small relative to LTV** → if the reward is under 5% of LTV and the referral
  rate is low, the math is broken. Surface the sizing issue.
- **No reward notification system** → if referred users convert but referrers are not
  notified immediately, the loop breaks. Flag the need for instant notification.
- **Generic share message** → pre-filled messages that sound like marketing copy get deleted.
  Flag and rewrite in first-person customer voice.
- **No attribution after the landing page** → if tracking stops at first visit but
  conversion takes multiple sessions, referrals are being undercounted. Flag the gap.
- **Affiliate program without a partner kit** → affiliates without approved copy and assets
  promote inaccurately or not at all. Flag before launch.
- **Open-ended attribution with no expiry** → accounting complexity and gaming risk. Propose
  a cohort window matched to the sales cycle.

---

## Output artifacts

| When asked for... | You deliver... |
|---|---|
| "Design a referral program" | Full program spec: loop design, incentive structure, triggers, share mechanics, measurement plan |
| "Audit our referral program" | Metric scorecard vs benchmarks, weak-link diagnosis, prioritized fix plan |
| "Model our incentive options" | ROI comparison of 3-5 reward structures using the user's LTV and CAC, via the calculator |
| "Write referral program copy" | In-app prompts, referral email, referred-landing headline, share messages |
| "Launch an affiliate program" | Launch checklist, commission structure, partner recruitment list template, kit outline |
| "What should our K-factor be?" | Virality model with the user's numbers — current K, target K, what must change |

---

## Communication

- **Bottom line first** — answer before explanation.
- **Numbers-grounded** — every recommendation tied to the user's LTV/CAC inputs.
- **Confidence tagging** — 🟢 verified / 🟡 medium / 🔴 assumed.
- **Actions have owners** — "define reward structure" gets an owner and a timeline.

---

## Confidence and unverified claims

- 🟢 **High — arithmetic:** the CAC-via-referral formula, the K-factor definition, and the
  calculator's break-even derivation are internally consistent and check out by hand on the
  worked example (200 referrals → 40 conversions → $65 CAC via referral).
- 🟢 **High — design patterns:** the 7 reward patterns and 4-stage loop are coherent,
  mutually non-contradictory, and survive the "can a real user execute this" test. Each
  carries an explicit when-not-to-use, which is the strongest signal of a validated pattern.
- 🟡 **Medium — all benchmark figures:** awareness >40%, active referrers 5-15%, referred
  conversion 15-30%, redemption >70%, CAC <50% of paid, K >0.5 meaningful, affiliate
  active-rate 20-40%, and the per-stage tables in `references/measurement-framework.md`.
  These are practitioner rules of thumb presented as benchmarks. No primary source is cited
  anywhere in the source material, and referral benchmarks vary enormously by product,
  audience, and reward design. Use them to start a conversation, not to end one. Always
  compare a program against its own historical baseline first.
- 🟡 **Medium — the <1% / >5% double-sided rule:** internally coherent (it tracks the
  mechanism — inertia on both sides vs proven demand) but the thresholds are arbitrary and
  unvalidated. Hence the reframing as a test prompt in the Incentive Design section.
- 🔴 **Known limitation — the ROI calculator's timing assumption:** `calculate_monthly_revenue`
  in `scripts/referral_roi_calculator.py` computes `new_customers × LTV` and labels it
  "monthly revenue", and `calculate_roi` projects `new_customers × LTV × months` as value
  generated. That counts each acquired customer's *entire lifetime value in the month they
  are acquired*, which materially overstates ROI and shortens the apparent payback period.
  The script's own docstring flags the confusion but does not resolve it. **Read the ROI
  output as lifetime ROI, not annualized**, and always cross-check against the break-even
  month and the reward-as-%-of-LTV line before quoting a number to a user. The script is
  preserved unmodified as the validated artifact.
- 🔴 **Assumed — pricing tiers** for ReferralHero, Viral Loops, Referral Rock, Rewardful,
  PartnerStack, Impact, and ShareASale in `references/program-mechanics.md` are point-in-time
  and will be stale. Re-quote at time of use.
- 🔴 **Assumed — Dropbox attribution:** the Dropbox 500MB/500MB example is described
  accurately as a pattern, but "Dropbox made this famous" as a growth claim is not verified
  here and should not be quantified.

---

## Related skills

- **launch-strategy**: for go-to-market planning of a product launch. Not for building a
  referral program — different mechanics, different timeline.
- **email-sequence**: for the trigger emails and reward notifications that support a program.
  Not for the program design itself.
- **marketing-demand-acquisition**: for multi-channel paid and organic acquisition strategy.
  Not for referral-specific mechanics.
- **ab-test-setup**: for A/B testing referral landing pages, reward structures, or trigger
  messaging. Not for program design.
- **signup-conversion-optimization**: the referred-user landing page is a signup flow. Use it
  when referred conversion is the broken stage — reducing signup friction there is its
  specialty, not this skill's.
