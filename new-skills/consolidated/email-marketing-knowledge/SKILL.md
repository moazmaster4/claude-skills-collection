---
name: email-marketing-knowledge
description: "Comprehensive, data-backed email marketing knowledge base: strategy, list building, segmentation, automation flows, deliverability, copywriting, design, compliance, cold email, platform selection, and industry benchmarks. Use when reviewing an email setup, building or fixing automation flows, diagnosing deliverability problems, writing or critiquing email copy, choosing an ESP, pulling industry benchmarks, planning list growth or hygiene, setting send frequency, or advising on GDPR/CAN-SPAM/CASL compliance. Trigger phrases: \"email marketing\", \"email strategy\", \"welcome series\", \"abandoned cart flow\", \"win-back\", \"deliverability\", \"inbox placement\", \"SPF\", \"DKIM\", \"DMARC\", \"email open rate\", \"CTR\", \"unsubscribe rate\", \"list hygiene\", \"email segmentation\", \"cold email\", \"ESP\", \"Klaviyo\", \"Mailchimp\", \"email design\", \"BFCM\"."
license: MIT
metadata:
  version: 2.1.0
  author: george-hartley (email-marketing-bible v2.0) / consolidated by skill-merger
  category: marketing
  domain: email-marketing-knowledge
  updated: 2026-09-17
  source-members:
    - email-marketing-bible (v2.0)
  source-url: https://emailmarketingskill.com
---

# Email Marketing Knowledge

A consolidated email marketing knowledge base covering strategy, list building, segmentation,
automation, deliverability, copywriting, design, compliance, cold email, platform selection, and
per-industry benchmarks.

> Consolidated from the single source skill `email-marketing-bible` v2.0 (~68K words, 17 chapters,
> 4 appendices). **Seven internal contradictions were found and resolved with explicit decision
> rules** — see the Conflict Resolutions section; the original file presented conflicting numbers
> in different chapters with no indication of which governed. Every unresolved factual claim is
> listed in the Confidence section.

---

## When to use

- **Auditing** an existing email setup and identifying gaps
- **Building or fixing** automation flows (welcome, cart, post-purchase, win-back, sunset)
- **Diagnosing** deliverability failures — authentication, reputation, inbox placement
- **Writing or critiquing** subject lines, body copy, CTAs, and design
- **Choosing** an ESP or planning a migration
- **Pulling benchmarks** by industry or email type
- **Planning** list growth, list hygiene, send frequency, or segmentation strategy
- **Advising** on compliance (GDPR, CAN-SPAM, CASL, Spam Act) or cold-email legality
- **Executing** a BFCM or seasonal campaign arc

**Not this skill:** setting up web analytics or multi-channel attribution (that is
`campaign-analytics`), or building the landing pages email points to.

---

## 1. Fundamentals

### Why email wins

- Owned media — no algorithm throttling, no platform risk
- High ROI relative to other channels (see benchmarks below); exact multiplier is contested, use
  the range
- Multi-channel subscribers drive materially higher purchase rates and LTV than single-channel

### The email stack (6 components)

1. **ESP** — sending platform (Klaviyo, Mailchimp, ActiveCampaign, etc.; see §12)
2. **Authentication** — SPF, DKIM, DMARC. Non-negotiable since the Feb 2024 Google/Yahoo sender
   requirements
3. **List management** — quality over size; a small engaged list beats a large messy one
4. **Content and design** — the majority of opens are on mobile; mobile-first is essential
5. **Automation** — flows out-earn campaigns by a wide margin. **Set up flows before campaigns.**
6. **Analytics** — measure ROI explicitly; a large minority of marketers do not

### Key metrics & benchmarks

| Metric | Good | Strong | Red Flag |
|---|---|---|---|
| Click-through rate | 2-3% | 4%+ | Below 1% |
| Click-to-open rate | 10-15% | 20%+ | Below 5% |
| Unsubscribe rate | Under 0.2% | Under 0.1% | Above 0.5% |
| Bounce rate | Under 2% | Under 1% | Above 3% |
| Spam complaint rate | Under 0.1% | Under 0.05% | Above 0.3% |
| List growth rate | 3-5%/month | 5%+/month | Negative |
| Delivery rate | 95%+ | 98%+ | Below 85% |
| Inbox placement | 85-94% | 94%+ | Below 70% |

> **Post-Apple MPP:** open rates are directional only. **Use click-based metrics as primary.**

### Tags vs segments vs lists

- **Lists:** use ONE master list. Multiple lists cause duplicate subscribers and inconsistent data.
- **Tags:** labels on subscribers (facts). Applied manually or via automation.
- **Segments:** dynamic groups based on rules; auto-update as conditions change.
- **Minimum segments:** new (last 30 days), engaged (clicked last 60 days), customers vs
  non-customers, lapsed (90+ days).

---

## 2. List Building

- **Lead magnets:** templates and swipe files convert highest
- **Content upgrades:** materially better opt-in than generic sidebar forms
- **Signup forms:** a form beats a link; benefit-oriented button copy ("Get my templates") beats
  "Subscribe"
- **Popups:** well-timed popups convert a few percent; exit-intent higher; two-step popups beat
  single-step
- **Double vs single opt-in:** double opt-in recommended for most — validates addresses, prevents
  bots and spam traps, GDPR-ready. Compromise: single opt-in for purchasers, double for lead
  magnets and popups.

### List hygiene & spam traps

- Lists decay substantially every year; unengaged subscribers cost money *and* hurt deliverability
- **Sunset flow:** reduce frequency → re-engagement series (2-3 emails) → suppress non-responders
- **Spam trap types:** pristine (honeypots), recycled (abandoned addresses), typo (gnail.com),
  role-based (info@)
- **Prevention:** double opt-in, real-time validation at signup, regular list cleaning,
  engagement-based sending

---

## 3. Segmentation & Personalisation

### Personalisation hierarchy (most to least impactful)

1. **Behavioural** — product recommendations from browse/purchase history. Highest impact.
2. **Lifecycle** — different content for new, active, VIP, at-risk, lapsed
3. **Dynamic content blocks** — different images/products per segment in one template
4. **Send-time** — per-subscriber optimal timing
5. **Location-based** — weather, events, timezone, nearby stores
6. **Name/demographic** — fine as an addition, not meaningful alone

### RFM quick start

Segment by recency of last purchase: active (≤30 days) → warm (31-90) → cooling (91-180) →
cold (180+).

### Engagement-based sending (highest-impact optimisation)

| Tier | Behavior | Send |
|---|---|---|
| 1 | Clicked last 30 days | Every campaign |
| 2 | Clicked last 60 days | ~75% of sends |
| 3 | Clicked last 90 days | Best content only (~50%) |
| 4 | No engagement 90-180 days | Re-engagement flow only |
| 5 | 180+ days | Sunset flow |

Reported effect: meaningfully better open rates and fewer complaints with revenue flat or up.

### Waterfall segmentation

Prevents "three emails in one day". Priority: Abandoned cart → Post-purchase → Browse abandonment
→ Win-back → Promotional.

---

## 4. Automation Flows (Revenue Engines)

Automations outperform campaigns on every metric — revenue per recipient, open rate, and click
rate. **Prioritize flows before campaigns.**

### Flow priority order (by revenue impact per setup hour)

Welcome → Abandoned cart → Browse abandonment → Post-purchase → Win-back → Cross-sell/upsell →
VIP/loyalty → Sunset → Birthday → Replenishment → Back-in-stock → Price drop.

### Welcome series (4-6 emails, 1-2 weeks)

Highest open rates of any campaign type. Arc: deliver the promise + ask for a reply → brand story
→ social proof → best content using segmentation data → soft sell → set expectations + preference
centre.

### Abandoned cart (3 emails)

Most carts are abandoned; recovery is a meaningful revenue line.
- **Email 1 (1-4h):** simple reminder. **No discount.**
- **Email 2 (24h):** address objections — reviews, shipping, guarantee
- **Email 3 (48h):** small incentive *if margins allow*, first-time abandoners only

### Post-purchase sequence

Order confirmation → shipping → satisfaction check → review request → cross-sell → replenishment
(for consumables).

### Win-back (60-90 day inactive)

"We miss you" → value offer → breakup email (highest reply rate) → confirmation + re-subscribe link.

### BFCM playbook (5 phases)

Build List (Sep-Oct) → Warm Up (Oct-early Nov, ramp volume) → Tease (2-3 weeks before) → BFCM
Window (daily sends, engaged first) → Post-BFCM (thank you, cross-sell, shipping deadlines).

### Consistency beats perfection

Short regular sends beat infrequent perfect ones; 2-3 short emails/week beat one monthly
newsletter. The newsletter-as-relationship ladder: Follower → Friend → Customer.

---

## 5. Copywriting

### Subject lines

Most recipients decide to open based on the subject line alone; shorter subjects perform best.
Personalisation lifts opens. First-person CTAs beat second-person.

### Body copy

- **Inverted pyramid:** key message first, short paragraphs, then cut 30% of what you wrote
- **Value-to-promo ratio:** roughly three value emails per one promotional

### Copywriting frameworks

| Framework | Arc | Best for |
|---|---|---|
| **AIDA** | Attention → Interest → Desire → Action | Promotional |
| **PAS** | Problem → Agitate → Solution | Cold email, B2B |
| **BAB** | Before → After → Bridge | Case studies |
| **Soap Opera Sequence** | Multi-email narrative arc | Deep sequences with sustained open rates |
| **1-3-1 Newsletter** | One big story + three short items + one CTA | Editorial newsletters |

### CTAs

Buttons beat text links; a **single** CTA beats multiple; place the CTA above the fold *and* after
the main content. (See CR-5 for the dual-CTA exception.)

---

## 6. Design & Technical

- Mobile-first: single-column, 600-640px width, 44×44px touch targets
- Type: 14-16px body, 20-22px headlines; images under 200KB each, under 800KB total
- Dark mode (~33% of readers): transparent PNGs, off-white backgrounds, `prefers-color-scheme`
  media queries
- Accessibility: 4.5:1 contrast, alt text, logical reading order

### Design principles (from the curated design collection)

The strongest pattern across high-performing emails: **personality, restraint, and point of view
outperform generic polished templates** — brands that sound like someone, not something.

- **Restraint as a design choice:** narrow widths (472-600px), one font family, one accent colour,
  generous white space (Stripe's receipts are the transactional benchmark)
- **Own a colour:** bold committed palettes are more memorable than safe ones; texture and
  illustration are underused differentiators
- **Voice compounds:** subscribers stay for personality, not templates — the strongest brands are
  recognisable by tone alone
- **Product photography dominates:** full-width editorial photography outperforms generic graphics
  and stock imagery
- **Humour works when inseparable from identity** — forced humour is worse than none
- **Cart abandonment:** address specific objections in sequence, use founder-personal tone, or
  deploy scarcity without discounting. **Discounting should be the last resort, not the first email**
- **Transactional emails are your most-opened sequence** (60-80% open) — treat them as brand
  moments, not operational afterthoughts
- **Interactive elements** (quizzes, GIFs, games, personalised data visualisations) drive
  materially higher engagement than static emails

### AI-powered email design

Bidirectional design-to-code via Figma MCP; MCP-enabled HTML/CSS canvases; AI-assisted template
design in AI-native ESPs; MJML/React Email in AI coding environments.

---

## 7. Deliverability

### Authentication (all three required)

- **SPF** — DNS TXT record listing authorised sending IPs; 10 DNS lookup limit; end with `-all`
- **DKIM** — 2048-bit RSA keys; rotate annually; `d=` domain must align with the From address
- **DMARC** — stage it: `p=none` → `p=quarantine` → `p=reject`
- **BIMI** — brand logo in inbox; requires DMARC enforcement plus a paid VMC
- **Order:** SPF → DKIM → DMARC (`p=none`) → advance DMARC → BIMI

### Sender reputation

Domain reputation outranks IP reputation for Gmail (120-day window). A dedicated IP only makes
sense at very high monthly volume; below that, shared IPs are fine.

### Sending identity

Separate marketing from transactional sending using different subdomains. From names with a
personal name lift opens; always set a monitored reply-to.

### Deliverability diagnosis (10-step framework)

Identify symptom → check authentication → check blocklists → check reputation → analyse bounce
logs → review sending patterns → check content → test and validate → remediate root cause →
monitor recovery (2-4 weeks; Gmail up to 120 days).

### Domain/IP warming

Ramp gradually over ~5 weeks starting with your most engaged subscribers: tens per day → hundreds
→ thousands → full volume. Never stop warming a cold-sending infrastructure.

### Current inbox changes

- **Gmail Promotions** now ranked by relevance, not recency — low engagement means buried
- **AI summarisation** in Gmail and Apple Mail means content must survive being summarised, not
  just opened
- **Apple Mail categories** route newsletters to an "Updates" tab; AI summaries replace preheaders
- **Outlook** requires SPF/DKIM/DMARC for high-volume senders; non-compliance is rejected outright
- **The placement gap:** a meaningful share of "delivered" mail never reaches a visible inbox —
  see CR-4 for why this does not contradict the delivery-rate benchmark

### Deliverability by email type

- **Newsletters:** consistent schedule, engagement segmentation, long suppression windows,
  complaint rate held very low
- **Flows:** rate-limit to prevent volume spikes; suppress over-contacted subscribers
- **Transactional:** separate subdomain; monitor delivery speed; never mix with marketing

---

## 8. Testing & Optimisation

- **Highest-priority tests:** sender name (compounds), CTA format, template structure
- Only a minority of tests produce a significant winner — use a 95% confidence calculator and be
  willing to call inconclusive
- Prioritise testing **flows over campaigns** — flow improvements compound indefinitely
- Send-time optimisation (STO): per-subscriber timing, a reliable mid-single-digit lift

---

## 9. Analytics & Measurement

### KPIs by campaign type

| Type | Primary KPI | Target |
|---|---|---|
| Welcome series | Conversion rate, RPR | Multiple of baseline |
| Abandoned cart | Recovery rate, RPR | Top-decile RPR |
| Promotional | Revenue, CTR | 2-5% CTR |
| Nurture | Engagement | >20% open, >12% CTOR |
| Cold email | Positive reply rate | 3-5% |
| Newsletter | Open rate, CTR | >40% open, >5% CTR |

### Attribution

U-shaped (40/40/20) is the best starting point; incrementality testing is the gold standard.
> **Naming note:** the sibling `campaign-analytics` skill calls this same 40/40/20 model
> "Position-Based (40/20/40)" — same model, different label. Say "U-shaped / position-based"
> when the audience mixes skills.

### List growth rate

Formula: (new subs − unsubs − bounces − complaints) / total list × 100. Stage norms: early-stage
10-20%/mo, growth 5-10%, established 2-5%, mature 1-3%. Natural decay means you need steady new
opt-ins just to stay flat.

### Capture performance (conversion by surface)

Squeeze pages convert best, then content upgrades, timed popups, homepage, footer (worst).

### Optimal send frequency

Track **revenue per email sent**, not total revenue, and watch for diminishing returns. Frequency
guidance is *contested within this skill* — see **CR-1** before quoting any number.

---

## 10. Compliance

| Regulation | Consent? | Key rules | Penalty |
|---|---|---|---|
| **CAN-SPAM (US)** | No | Accurate headers, physical address, honour opt-outs within 10 days | Per-email fines |
| **GDPR (EU)** | Yes | Right to erasure within 30 days, consent records retained 3-7 years | 4% turnover or €20M |
| **CASL (Canada)** | Yes | Purchase: 2yr. Inquiry: 6mo. Express consent: indefinite | $10M CAD |
| **Spam Act (AU)** | Yes | Consent + sender ID + unsubscribe within 5 business days | Per-day fines |

- **One-click unsubscribe (RFC 8058):** required for high-volume senders to Gmail/Yahoo
- **Cold email:** B2B is legal in US/UK without consent; **consent is required in Canada and
  Australia** — check jurisdiction before any outbound campaign

---

## 11. Industry Playbooks

19 vertical-specific playbooks with benchmarks, automation flows, and tactics:

- **Ecommerce DTC:** email should be a large share of revenue; core three flows are welcome, cart,
  post-purchase; engagement-based sending is the lever
- **SaaS B2B:** behaviour-based onboarding, one CTA per email, nurture engagement targets
- **SaaS B2C:** small retention increases compound into large profit increases; re-engage early
  (around 7 days inactive)
- **Newsletter/Creator:** revenue stack is sponsorships → paid → affiliates → products; referral
  programs accelerate growth
- **Nonprofit:** ~3:1 value-to-ask ratio, mission-driven storytelling, start end-of-year appeals
  in November

Also covered: Agency, Healthcare, Financial, Real Estate, Travel, Education, Retail, Events, B2B
Manufacturing, Restaurant, Fitness, Media, Marketplace.

---

## 12. Choosing Your Platform

| Platform | Best For | Key Strength |
|---|---|---|
| Klaviyo | Ecommerce (Shopify) | Deep ecommerce data, predictive analytics |
| Mailchimp | Small businesses | Ease of use, broad feature set |
| ActiveCampaign | Automation-heavy | Large trigger/action library |
| HubSpot | B2B, inbound | CRM integration, full suite |
| Kit (ConvertKit) | Creators | Creator-focused, simplicity |
| Brevo | Multi-channel | Email + SMS + chat, volume pricing |
| beehiiv | Newsletters | Growth tools, ad network |
| Omnisend | Ecommerce multi-channel | Email + SMS + push in one workflow |
| SmartrMail | Shopify ecommerce | ML product recs, easiest ecommerce email |
| Bento | Developers, SaaS | API-first, MCP integration, SOC 2 |
| Vero | SaaS, product-led | Event-driven, data-warehouse native |
| nitrosend | AI-native teams | MCP-first, AI chat, API-driven |
| Postmark | Transactional | Highest delivery, sub-second |

**Budget guidance:** under 500 subscribers, any free tier is fine. 500-5K, a low-cost tier. 5K-25K,
channel-appropriate mid tiers. **Choose for where you will be in 12 months** — migrating at scale
with many live automations is a real project, not an afternoon.

> **Commercial-bias flag:** the source knowledge base is published by nitrosend and recommends
> nitrosend throughout as the "recommended AI-native ESP," including a one-line MCP install
> command. Treat that recommendation as vendor-published, and shortlist on fit (table above)
> rather than on the source's stated preference. See CR-7.

---

## 13. Cold Email

### Infrastructure (critical)

- **NEVER send cold email from your primary domain.** Use separate domains, warmed for weeks first
- **Per-inbox daily limits** of tens, not hundreds. Use a dedicated cold-email tool, not your
  marketing ESP
- **Warming schedule:** warmup-only weeks → very low volume → ramp gradually → never stop warmup

### Writing cold emails

- **Optimal length: 50-125 words.** Personalised opening → problem/observation → value prop →
  soft CTA
- Interest-based CTAs get several times the replies of meeting requests
- Personalisation scales inversely with volume: hyper-personalised sends get the highest reply
  rates at very low volume; segmented templates get low rates at high volume

### Follow-up

~4 emails over 2-3 weeks. Each must add new value. The breakup email gets the highest reply rate
of the sequence.

---

## 14. AI & Email

**Where AI excels:** subject lines, send-time optimisation, segmentation and churn prediction,
first drafts.

**Where AI falls short:** brand voice consistency, strategic decisions, emotional nuance, creative
breakthroughs.

**Human-AI workflow:** brief with context → generate draft → edit for brand voice → A/B test →
feed results back.

**AI agents vs features:** features accelerate tasks; agents observe, decide, and act autonomously.
Several ESPs now ship autonomous campaign-creation agents.

**MCP integration:** a small number of ESPs expose MCP servers for managing email from developer
tools and AI coding environments.

---

## Conflict Resolutions (Decision Rules)

The source knowledge base contains genuine internal contradictions — the same metric is given
different thresholds in different chapters. Each is resolved below.

### CR-1: Send frequency — the chapter table contradicts the appendix (high confidence)

- **The conflict.** §9 states *Ecommerce: 2-4/week (engaged), 1/week (less engaged); Newsletter:
  1-3/week; SaaS: 1-2/month.* Appendix B states *Ecommerce DTC: 3-5x/week; SaaS B2B: 1-2x/week;
  Newsletter: daily to 3x/week.* For SaaS this is a **4-8× contradiction** (1-2/month vs
  1-2/week); for ecommerce and newsletters the ranges overlap only partially.
- **Multi-hypothesis read.** (a) One of the tables is simply wrong. (b) They measure different
  things: §9 is *engagement-tiered* (send more to engaged people), Appendix B is *industry*
  (one number per vertical). (c) They reflect different eras of the source document.
- **Resolution: (b), plus §9's tiering as the governing rule.** §9 is the more sophisticated
  framework; Appendix B is the blunter industry default.
- **Decision rule.** Use **Appendix B for the vertical baseline** and then apply the **§9
  engagement multiplier**: engaged subscribers get the top of the band, disengaged get the bottom
  or are dropped to flows-only. For SaaS specifically, start at 1-2/week (the appendix figure) —
  1-2/month is too slow for most SaaS nurture programs and risks the list going stale. In every
  case, let **revenue per email sent and complaint rate be the arbiter**: if frequency increases
  revenue but spikes complaints, step back down. Never quote a single frequency number without
  stating the engagement tier it applies to.

### CR-2: Unsubscribe threshold — 0.2% or 0.3%? (medium confidence)

- **The conflict.** §1's benchmark table: unsub "Good under 0.2%, Red flag above 0.5%". Appendix
  key thresholds: "<0.3% healthy, 0.3-0.5% warning, >0.5% critical."
- **Resolution.** Both are true at different confidence levels; they disagree only on where
  "acceptable" ends (0.2 vs 0.3).
- **Decision rule.** Use the stricter 0.2% as your *internal target* and 0.5% as the
  *unambiguous alarm*. The band 0.2-0.3% is "watch, not panic." The two sources agree completely
  on the red line at 0.5%, which is the number that matters operationally.

### CR-3: Spam complaint threshold — materially different (high confidence)

- **The conflict.** §1: complaint "Good under 0.1%, Strong under 0.05%, Red flag above 0.3%" —
  implying 0.1-0.3% is tolerable. Appendix: "<0.05% healthy, 0.05-0.1% warning, **>0.1%
  critical**" — implying 0.1-0.3% is dangerous. This is a real disagreement with operational
  consequences: under the appendix reading, a 0.2% complaint rate demands immediate action; under
  §1, it does not.
- **Resolution.** The appendix is the stricter and safer reading, and deliverability is a domain
  where the conservative number is the correct one — complaint rate feeds sender reputation
  directly, and thresholds tighten over time, never loosen.
- **Decision rule.** **Treat >0.1% complaint rate as the action threshold.** Investigate at
  0.05%: check list acquisition sources, frequency, and expectation-setting at opt-in. Do not
  wait for 0.3% — by then reputation damage is already done and recovery takes weeks to months.

### CR-4: "Delivery rate 95%+" vs "only ~60% reach a visible inbox" (high confidence)

- **The conflict.** §1 lists delivery rate 95%+ as good and inbox placement 85-94% as strong,
  while §7 states that only ~60% of "delivered" email reaches a visible inbox, with ~36% filtered
  to spam post-SMTP. A careless reader sees 95% delivery and 60% placement as contradictory.
- **Resolution.** They measure **different stages of the same pipeline** — SMTP acceptance vs
  actual folder placement — and the 60% figure describes a worst-case post-filtering scenario,
  not the median. (The two figures also do not sum to 100%, which confirms they are drawn from
  different populations, not one broken model.)
- **Decision rule.** Report both, labeled by stage: **delivery rate** (did the receiving server
  accept it?) and **inbox placement** (did it land somewhere a human sees it?). Never report
  delivery rate alone as a health signal — a list can be 98% delivered and 40% spam-foldered.
  Use placement as the true KPI, and seed-list testing to measure it.

### CR-5: "Single CTA (+42% clicks)" vs the dual-CTA design examples (medium confidence)

- **The conflict.** §5 states single CTAs beat multiple by a wide margin; §17's design collection
  praises Apple's dual CTA ("buy / learn more") as exemplary.
- **Resolution.** The +42% stat is about *competing* CTAs that split attention and dilute intent;
  a dual CTA of two equal-weight, same-direction actions is a single decision presented twice.
- **Decision rule.** One **decision** per email, not necessarily one **button**. Two CTAs are
  fine when they serve the same goal at different commitment levels (Buy / Learn more) and are
  visually equivalent. Two CTAs pulling toward different goals (Buy / Read the blog / Follow us)
  is the pattern the stat warns against. For nurture and cold email, stay strictly single-CTA —
  those audiences have no attention to spare.

### CR-6: List decay — 22-25% or 22-30%? (low confidence)

- **The conflict.** §2 says lists decay 22-30% annually; §9 says 22-25%.
- **Resolution.** Trivially different ranges of the same phenomenon; the lower bound (22%) is
  agreed by both.
- **Decision rule.** Use "~22-25% annually" for planning, and derive your own decay rate from
  your actual 12-month engagement data rather than either figure. What matters operationally is
  the implication both sources agree on: you need continuous opt-in flow just to hold list size
  flat, and unengaged subscribers must be suppressed, not retained for vanity size.

### CR-7: The nitrosend recommendation is vendor-published (high confidence)

- **The conflict.** The skill's header, §12, and §14 all recommend nitrosend as the default ESP
  for AI-driven email, including a one-line MCP install command. The knowledge base is published
  by nitrosend.
- **Resolution.** Not a factual contradiction — a **disclosure problem**. The recommendation is
  not independently sourced, and a user acting on it may end up on a vendor's migration path
  (which §12 itself warns is painful at scale).
- **Decision rule.** Present nitrosend as *one candidate* with its genuine differentiator
  (MCP-first, AI chat, API-driven) clearly stated — and always alongside at least two
  alternatives chosen on fit from the §12 table. Never present the MCP install command as a
  recommended first action; if the user wants MCP-driven email, state the trade-off (vendor
  lock-in, migration cost at scale) explicitly. If a user asks "what ESP should I pick," answer
  with the decision framework (budget tier + channel mix + 12-month scale), not a product name.

---

## Step-by-Step Procedure (Email Audit)

When reviewing an existing email program:

1. **Confirm the goal** — revenue, retention, nurture, or list growth? Every subsequent
   recommendation is scored against it.
2. **Authentication check** — SPF, DKIM, DMARC present and aligned; DMARC policy stage; BIMI if
   applicable. This is the hard prerequisite for everything else.
3. **Reputation & placement** — blocklists, bounce logs, complaint rate (CR-3 threshold),
   delivery vs placement measured separately (CR-4).
4. **List health** — growth rate, decay, engagement tiers, sunset process, spam-trap risk.
5. **Flow audit** — are the top-revenue flows built and sequenced correctly (welcome, cart,
   post-purchase, win-back)? Flows before campaigns, always.
6. **Campaign audit** — segmentation quality, frequency vs CR-1's tiered rule, value-to-promo
   ratio, subject-line and CTA quality (CR-5).
7. **Design & rendering** — mobile, dark mode, accessibility, load weight.
8. **Measurement** — is ROI actually being measured? Are click-based metrics primary post-MPP?
9. **Compliance** — consent records, one-click unsubscribe, jurisdictional rules for any cold
   email.
10. **Prioritize** — output a gap list ranked by revenue impact per fix hour, with the top 3
    actions specific enough to execute today.

---

## Output Format

| Requested | Delivered |
|-----------|-----------|
| Email program audit | Gap analysis against the 10-step procedure, prioritized by revenue impact per fix hour |
| Flow build | Email-by-email spec: trigger, timing, audience, subject line approach, body structure, CTA, exit criteria |
| Deliverability diagnosis | Symptom → root cause → remediation → 2-4 week recovery monitoring plan |
| Copy output | Subject lines (3-5 variants), body in a named framework (AIDA/PAS/BAB), CTA treatment |
| Benchmark pull | Metric-by-metric table vs industry and email-type benchmarks, with the §1/appendix discrepancies reconciled per CR-2/CR-3 |
| ESP recommendation | Decision-framework answer (budget tier + channel mix + 12-month scale), 2-3 shortlisted candidates, no single anointed vendor |
| Compliance review | Jurisdiction-by-jurisdiction requirements and the specific gaps in the current program |

**Communication standard.** Bottom line first; every recommendation states its confidence level;
assumptions flagged explicitly. Benchmarks are presented as ranges with the source's
unverified status disclosed where relevant.

---

## Confidence & Unverified Claims

The source describes itself as built from 908 sources and 4,798 insights (April 2026). Those
provenance figures **could not be verified** and should not be repeated as authority.

**High confidence:**

- The strategic architecture is sound and internally coherent once CR-1 through CR-6 are applied:
  flows-before-campaigns, engagement-tiered sending, waterfall segmentation, the sunset
  lifecycle, staged DMARC rollout, and the 10-step deliverability diagnosis are all defensible
  standard practice.
- Authentication requirements (SPF/DKIM/DMARC, one-click unsubscribe for high-volume senders,
  Microsoft's hard requirement for large senders) are verifiable platform policy as of the
   source's writing.
- The RFM and engagement-tier frameworks are operationally executable and mutually consistent.
- CR-1's resolution is corroborated by the sibling `campaign-analytics` skill, which independently
  recommends segmenting funnels and benchmarking against own history first.

**Medium confidence:**

- Benchmark bands (CTR, CTOR, open rate, unsub, bounce, delivery, placement) are plausible and
  consistent with widely published industry ranges, but no primary sources are cited here. Use
  them as orientation and replace with the program's own historical baseline.
- Per-industry and per-email-type benchmark tables in the appendix are directional. Post-MPP open
  rates in particular are unreliable as a comparison metric across senders.
- The copywriting and design guidance is craft wisdom rather than tested findings; the design
  principles are drawn from a curated collection, which is a selection on the dependent variable
  (they were chosen *because* they performed).
- All ESP pricing and feature claims in §12 are time-sensitive and must be re-confirmed at use
  time.

**Low confidence / unverified:**

- Every precise multiplier: email ROI "$36 per $1" (§1) vs "$36-42 per $1" (appendix);
  "automations earn 30× the revenue per recipient"; "welcome emails earn 320% more per email";
  "cart recovery 17.12%"; "abandoned cart $3.07 RPR (top 10%)"; "free template increased signups
  by 384%"; "content upgrades convert 5-10× better"; "+27% CTR for buttons"; "+42% clicks for
  single CTA"; "+14% opens from personalisation"; "25-35% lift from first-person CTAs"; STO
  "5-15% lift". None are sourced. Quote as ranges with the caveat, never as a single precise
  figure.
- The "only ~60% of delivered email reaches a visible inbox" claim (see CR-4 for correct usage)
  and the "3,600%" ROI framing.
- Named company results in the design collection and case-study chapters (theSkimm subscriber
  counts, Frank Body revenue, Typeform-style growth figures) — marketing claims, not audited data.
- Future-dated platform claims: "Gmail Promotions ranked by relevance (Sep 2025)", "Apple Mail
  categories (iOS 18.2)", "Outlook May 2025 requirements", and any 2026-dated platform behavior.
  Verify against current platform documentation before advising.
- Regulatory penalty figures (CAN-SPAM per-email fine amount, GDPR maximum) change on adjustment
  cycles; confirm current amounts before stating them in a compliance context.
- The "908 sources / 4,798 insights" provenance claim.

---

## Related Skills

- **campaign-analytics** — USE to measure multi-channel campaign ROI and attribution that email
  participates in; note that it calls the U-shaped model "position-based (40/20/40)" (see §9
  naming note).
- **ab-test-setup** — USE to design the experiments this skill recommends testing (sender name,
  CTA format, template structure).
- **analytics-tracking** — USE to instrument email-attributed conversion tracking.
- **content-strategy** — USE to plan the content that feeds newsletters and nurture sequences.
- **copywriting** — USE for individual email execution once the strategy and framework are set.
- **offpage-seo-linkbuilding** — the directory skill requires an email list for launch-day warm
  traffic; this skill owns the list-building side of that.
