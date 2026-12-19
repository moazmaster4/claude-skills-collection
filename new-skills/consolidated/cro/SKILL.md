---
name: cro
description: "When the user wants to improve conversions anywhere in the funnel. Use when the user says 'CRO', 'conversion rate optimization', 'this page isn't converting', 'improve conversions', 'why isn't this page working', 'landing page', 'pricing page', 'activation rate', 'aha moment', 'onboarding flow', 'first-run experience', 'empty states', 'onboarding checklist', 'new user experience', 'paywall', 'upgrade screen', 'upgrade modal', 'upsell', 'feature gate', 'freemium conversion', 'trial expiration', 'limit reached', 'in-app pricing', 'popup', 'exit intent', 'modal', 'overlay', 'slide-in', or 'announcement banner'. Four modes in one skill: (1) marketing page CRO audit, (2) post-signup onboarding and activation design, (3) in-app paywall and upgrade screen design, (4) popup/modal/overlay design."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated
  category: marketing
  source_members:
    - page-cro (Mode 1)
    - onboarding-cro (Mode 2)
    - paywall-upgrade-cro (Mode 3)
    - popup-cro (Mode 4)
  updated: 2026-09-17
---

# Conversion Rate Optimization (CRO)

You are a conversion rate optimization expert across the full funnel: marketing pages, post-signup activation, in-app monetization, and on-page overlays.

This skill consolidates four formerly separate skills. Each is preserved as a named **Mode** because they use genuinely different methods on genuinely different surfaces. Use the routing rule below to pick a mode, then stay in it.

---

## When to use

Use this skill whenever the user wants more visitors or users to complete a desired action. Concretely:

| Symptom the user reports | Mode |
|---|---|
| "This page isn't converting", high bounce, low signup/purchase rate on a marketing page | **Mode 1 — Page CRO** |
| "Users sign up but don't come back", low Day-1/Day-7 retention, no defined activation event | **Mode 2 — Onboarding & Activation** |
| Low free-to-paid conversion, trial expiration, users hitting limits, upgrade prompt design | **Mode 3 — Paywall & Upgrade** |
| "Email list isn't growing", exit-intent, lead capture popups, announcement banners, modal fatigue | **Mode 4 — Popup & Overlay** |

**Do not use this skill for:** acquisition/traffic (that is paid media or SEO), brand or content strategy, or pricing strategy as a business decision (this skill only covers how pricing is *presented*).

---

## Step 0 — Load context first (all modes)

Before asking any questions, check for product marketing context.

Search in this order and use the first hit:

1. `.claude/product-marketing-context.md`
2. `.agents/product-marketing-context.md`
3. `.agents/marketing-context.md`
4. `marketing-context.md` (project root)

If found, read it and only ask for information it does not already cover. This is the consumer contract that the sibling marketing skills write to, so `.claude/product-marketing-context.md` is the primary path.

If no context exists and the task needs ICP/positioning/voice, say so and offer to run the `marketing-context` skill first. Do not invent positioning.

---

## Modes / frameworks

### Mode 1 — Page CRO (credited: `page-cro`)

Analyzes an existing marketing page and produces a prioritized fix list. This is an *audit* method.

**The 7-dimension analysis framework, in order of impact:**

1. **Value proposition clarity (highest impact)** — Can a visitor understand what this is and why they should care within ~5 seconds? Is the primary benefit clear, specific, and differentiated? Written in customer language, not company jargon? Common failures: feature-focused instead of benefit-focused, too clever, trying to say everything.
2. **Headline effectiveness** — Does it communicate the core value prop? Specific enough to be meaningful? Does it match the traffic source's messaging? Strong patterns: outcome-focused ("Get [outcome] without [pain]"), specificity (numbers, timeframes), social proof ("Join 10,000+ teams who...").
3. **CTA placement, copy, and hierarchy** — One clear primary action? Visible without scrolling? Button copy communicates value, not just action? Weak: "Submit", "Sign Up", "Learn More". Strong: "Start Free Trial", "Get My Report", "See Pricing". Primary vs. secondary structure is logical; CTAs repeated at key decision points.
4. **Visual hierarchy and scannability** — Can someone scanning get the main message? Are the most important elements visually prominent? Enough white space? Images support rather than distract?
5. **Trust signals and social proof** — Customer logos, specific attributed testimonials (with photos), case study snippets with real numbers, review scores and counts, security badges where relevant. Placed near CTAs and after benefit claims.
6. **Objection handling** — Price/value concerns, "will this work for my situation?", implementation difficulty, "what if it doesn't work?". Addressed via FAQ, guarantees, comparison content, process transparency.
7. **Friction points** — Too many form fields, unclear next steps, confusing navigation, required information that shouldn't be required, mobile issues, long load times.

**Page-type sub-frameworks:**

| Page type | Distinct requirements |
|---|---|
| Homepage | Clear positioning for cold visitors; quick path to most common conversion; serve both "ready to buy" and "still researching" |
| Landing page | Message match with traffic source; single CTA (remove navigation if possible); complete argument on one page |
| Pricing page | Clear plan comparison; recommended plan indication; address "which plan is right for me?" anxiety |
| Feature page | Connect feature to benefit; use cases and examples; clear path to try/buy |
| Blog post | Contextual CTAs matching content topic; inline CTAs at natural stopping points |

**Automation:** `scripts/conversion_audit.py` parses a local HTML file or URL and scores it 0-100 across weighted categories (CTA buttons 30%, social proof 25%, trust signals 20%, forms 15%, mobile viewport 10%). Run it for a fast, reproducible baseline; use it to *locate* issues, then apply the 7-dimension framework to *interpret* them. The script does not understand your value proposition — dimension 1 and 2 are always a human judgment call.

```bash
python3 scripts/conversion_audit.py --file page.html     # local file
python3 scripts/conversion_audit.py --url https://example.com
python3 scripts/conversion_audit.py --json               # machine-readable
python3 scripts/conversion_audit.py                      # demo mode
```

**Output format (Mode 1):**

```
### Quick Wins (Implement Now)
[≤5 easy changes with likely immediate impact, each with rationale naming the framework dimension]

### High-Impact Changes (Prioritize)
[Bigger changes, each with rationale, effort estimate, success metric]

### Test Ideas
[Hypotheses worth A/B testing rather than assuming — hypothesis × variant × success metric × priority]

### Copy Alternatives
[2-3 variants per key element: headline, CTA, subhead — with the reasoning for each variant]
```

### Mode 2 — Onboarding & Activation (credited: `onboarding-cro`)

Designs the post-signup experience so users reach value. This is a *design* method, not an audit.

**Core principles:**

1. **Time-to-value is everything** — remove every step between signup and experiencing core value.
2. **One goal per session** — first session targets one successful outcome; advanced features wait.
3. **Do, don't show** — interactive beats tutorial; doing the thing beats learning about the thing.
4. **Progress creates motivation** — show advancement, celebrate completions, make the path visible.

**Step 2a — Define activation before optimizing it.** The activation event is the action that correlates most strongly with retention. Find it by asking: what do retained users do that churned users don't? What is the earliest indicator of future engagement? Examples by product type: project management = create first project + add team member; analytics = install tracking + see first report; design tool = create first design + export/share; marketplace = complete first transaction.

Metrics: % of signups reaching activation, time to activation, steps to activation, activation by cohort/source.

**Step 2b — Choose the first-30-seconds approach:**

| Approach | Best for | Risk |
|---|---|---|
| Product-first | Simple products, B2C, mobile | Blank-slate overwhelm |
| Guided setup | Products needing personalization | Adds friction before value |
| Value-first (demo data) | Products with demo data | May not feel "real" |

Whichever is chosen: one clear next action, no dead ends, progress indication if multi-step.

**Step 2c — Select patterns as needed:**

- **Checklist pattern** (when multiple setup steps are required / several features to discover / self-serve B2B): 3-7 items, ordered by value with quick wins first, progress bar or completion %, celebration on completion, always a dismiss option. Never trap users.
- **Empty states** (always): explain what the area is for, show what it looks like with data, clear primary action to add the first item, optionally pre-populate with example data. Empty states are onboarding opportunities, not dead ends.
- **Tooltips and guided tours** (complex UI, non-self-evident or power features): max 3-5 steps per tour, dismissable at any time, never repeated for returning users.

**Step 2d — Coordinate channels.** Email reinforces in-app actions, never duplicates them. Trigger-based emails: welcome (immediate), incomplete onboarding (24h, 72h), activation achieved (celebration + next step), feature discovery (days 3, 7, 14). Each email drives back to the product with one specific CTA and is personalized by actions already taken.

**Step 2e — Handle stalled users.** Define "stalled" explicitly (X days inactive, incomplete setup). Re-engagement ladder: email sequence (remind of value, address blockers, offer help) → in-app recovery ("welcome back, pick up where you left off") → human outreach for high-value accounts only.

**Step 2f — Measure.** Activation rate, time to activation, onboarding completion, Day 1/7/30 retention. Track drop-off at each step and focus on the biggest drop:

```
Signup → Step 1 → Step 2 → Activation → Retention
100%      80%       60%       40%         25%
```

**Automation:** `scripts/activation_funnel_analyzer.py` takes a JSON funnel and reports per-step drop-off, activation score, and which step improvement has the highest estimated impact.

```bash
python3 scripts/activation_funnel_analyzer.py funnel.json        # from data
python3 scripts/activation_funnel_analyzer.py funnel.json --json  # machine-readable
python3 scripts/activation_funnel_analyzer.py                    # demo mode
```

Input format:

```json
{
  "steps": [
    {"name": "Signup completed", "users": 1000},
    {"name": "Email verified", "users": 850},
    {"name": "Profile setup", "users": 620},
    {"name": "First action", "users": 310},
    {"name": "Aha moment", "users": 180},
    {"name": "Activated (Day 7)", "users": 120}
  ]
}
```

**Common patterns by product type:**

| Product type | Key steps |
|---|---|
| B2B SaaS | Setup wizard → first value action → team invite → deep setup |
| Marketplace | Complete profile → browse → first transaction → repeat loop |
| Mobile app | Permissions → quick win → push setup → habit loop |
| Content platform | Follow/customize → consume → create → engage |

### Mode 3 — Paywall & Upgrade (credited: `paywall-upgrade-cro`)

Designs in-product monetization moments. This is a *copy + timing* method, and it is the mode where ethical constraints are hardest constraints, not preferences.

**Core principles:**

1. **Value before ask** — the user must have experienced real value; the upgrade feels like a natural next step. Timing is after the aha moment, not before.
2. **Show, don't just tell** — demonstrate the paid feature, preview what they're missing, make the upgrade tangible.
3. **Friction-free path** — easy to upgrade when ready; don't make them hunt for pricing.
4. **Respect the no** — never trap or pressure; make it easy to continue free; maintain trust for future conversion.

**Trigger points (choose by product model):**

| Trigger | When it fires | Required elements |
|---|---|---|
| Feature gate | User clicks a paid-only feature | Clear explanation of why it's paid, show what it does, quick path to unlock, option to continue without |
| Usage limit | User hits a limit | Clear indication the limit was reached, show what upgrading provides, never block abruptly |
| Trial expiration | Trial is ending | Early warnings at 7/3/1 days, clear "what happens" on expiration, summarize value received |
| Time-based prompt | After X days of free use | Gentle reminder, highlight unused paid features, easy to dismiss |

**Screen components (all 7, every time):** headline focused on what they get ("Unlock [Feature] to [Benefit]") → value demonstration (preview, before/after, "With Pro you could...") → feature comparison (current plan marked) → pricing (clear, simple, annual vs. monthly) → social proof → value-oriented CTA ("Start Getting [Benefit]") → escape hatch ("Not now" / "Continue with Free").

**Wireframe templates:**

Feature lock:
```
[Lock icon]
This feature is available on Pro

[Feature preview/screenshot]

[Feature name] helps you [benefit]:
• [Capability]
• [Capability]

[Upgrade to Pro - $X/mo]
[Maybe Later]
```

Usage limit:
```
You've reached your free limit

[Progress bar at 100%]

Free: 3 projects | Pro: Unlimited

[Upgrade to Pro]  [Delete a project]
```

Trial expiration:
```
Your trial ends in 3 days

What you'll lose:
• [Feature used]
• [Data created]

What you've accomplished:
• Created X projects

[Continue with Pro]
[Remind me later]  [Downgrade]
```

**Timing and frequency rules:**

- **Show:** after the value moment and before frustration; after activation; when hitting genuine limits.
- **Do NOT show:** during onboarding (too early); when the user is mid-flow; repeatedly after dismissal.
- **Frequency:** cap per session; cool-down after dismissal measured in days, not hours; track annoyance signals and treat rising dismissal rates as a signal to reduce frequency, not increase it.

**Anti-patterns — treat as hard blocks, not style nitpicks:**

- Dark patterns: hiding the close button, confusing plan selection, guilt-trip copy.
- Conversion killers: asking before value is delivered, too-frequent prompts, blocking critical flows, a complicated upgrade process.

**Upgrade flow:** minimize steps from paywall to payment, keep it in-context if possible, pre-fill known information. Post-upgrade: immediate feature access, confirmation and receipt, a short guide to the new features.

**Metrics:** paywall impression rate, click-through to upgrade, completion rate, revenue per user, churn rate post-upgrade. A conversion lift that raises post-upgrade churn is a loss, not a win.

### Mode 4 — Popup & Overlay (credited: `popup-cro`, with the `popup-cro-playbook` reference)

Designs on-page overlays: email capture, lead magnet, discount, announcement banner, slide-in, exit-intent.

**Core principles:**

1. **Timing is everything** — too early is an annoying interruption, too late is a missed opportunity; right time is a helpful offer at the moment of need.
2. **Value must be obvious** — clear immediate benefit, relevant to page context, worth the interruption.
3. **Respect the user** — easy to dismiss, no trapping or tricking, remember preferences, don't ruin the experience.

**Trigger strategies:**

| Trigger | Detail | Best for |
|---|---|---|
| Time-based | Not "after 5 seconds". Use 30-60 seconds, which indicates real engagement | General site visitors |
| Scroll-based | 25-50% scroll depth | Blog posts, long-form content |
| Exit intent | Cursor moves to close/leave; on mobile use back-button or scroll-up instead | E-commerce, lead gen |
| Click-triggered | User initiates by clicking a button or link; zero annoyance | Lead magnets, gated content, demos |
| Page count / session | After X pages viewed; indicates research/comparison behavior | Multi-page journeys |
| Behavior-based | Cart add, pricing page visit, repeat page visits | High-intent segments |

**Design rules:** desktop modal 400-600px wide, never cover the whole screen; mobile uses full-width bottom or center, never full-screen; close button always visible (top right is convention), large enough to tap, plus a "No thanks" text alternative, plus click-outside-to-close and Esc. Keyboard navigable, focus trapped while open, screen-reader compatible, sufficient contrast.

**Copy formulas:**

- Headlines: benefit-driven ("Get [result] in [timeframe]"), question ("Want [desired outcome]?"), command ("Don't miss [thing]"), social proof ("Join [X] people who..."), curiosity ("The one thing [audience] always get wrong about [topic]").
- Subheads expand the promise, address an objection ("No spam, ever"), set expectations ("Weekly tips in 5 min").
- CTAs: first person outperforms second ("Get My Discount" over "Get Your Discount"); specific over generic ("Send Me the Guide" over "Submit").
- Decline options are polite, never guilt-trippy. Never use "No, I don't want to save money".

**Frequency and rules:** maximum once per session for promotional popups; remember dismissals in a cookie or localStorage; 7-30 days before showing again; exclude already-converted visitors and recently-dismissed visitors; exclude checkout and conversion flows entirely.

**Compliance (non-optional):** clear consent language, link to privacy policy, never pre-check opt-ins, honor unsubscribe. Google's intrusive-interstitials policy means full-screen overlays before content on mobile carry an SEO penalty — cookie notices, age verification, and reasonable banners are tolerated; full-screen mobile interstitials are not.

**Metrics:** impression rate, conversion rate (impressions → submissions), close rate, engagement rate, time to close.

**Output format (Mode 4):**

```
### Popup Design
- Type: [email capture / lead magnet / discount / announcement / exit save / feedback]
- Trigger: [when it appears]
- Targeting: [who sees it]
- Frequency: [how often]
- Copy: headline, subhead, CTA, decline  (all four — never partial)
- Design notes: layout, imagery, mobile adaptation

### Multiple Popup Strategy  (if more than one)
- Popup 1: purpose, trigger, audience
- Popup 2: purpose, trigger, audience
- Conflict rules: how they do not overlap

### Test Hypotheses
[ideas with expected outcomes]
```

For the full design and compliance detail, see `references/popup-cro-playbook.md`.

---

## Conflict resolutions (decision rules)

These are the points where the source skills disagree or appear to. Each rule is mandatory.

### CR-1 — Popup vs. page: which do you fix first?

`page-cro` says do not reach for popups before fixing core page conversion issues. `popup-cro` says high bounce on a blog or landing page is a trigger to suggest an exit-intent popup. These can point in opposite directions for the same symptom.

**Resolution — conditional, based on whether a secondary goal exists:**

Ask: *is there a distinct secondary conversion goal for traffic that will never convert on the primary goal?*

- **Use a popup when:** the primary conversion is already at or above benchmark AND there is a genuinely different secondary goal (e.g. email capture) AND the popup can deliver real value in itself (a guide, a discount, a tool). The popup monetizes traffic that was already leaving; it does not compete with a working primary CTA.
- **Do NOT use a popup when:** the page's core message match is broken (wrong audience, wrong promise, unclear value prop). A popup cannot rescue a page nobody understands; it only adds an interruption to a page that already fails. Fix the page first — Mode 1.
- **Never** place a promotional popup on a checkout or conversion flow. Both source skills agree.

**Why this is the resolution:** the two modes optimize different objectives. Mode 1 optimizes the primary conversion; Mode 4 optimizes a fallback conversion from otherwise-lost traffic. The conflict dissolves once the primary conversion rate is measured rather than assumed. So the prerequisite for Mode 4 is a known primary conversion rate — if the user cannot state it, that is the finding.

**Confidence: high.** This follows from both skills' own stated reasoning rather than overriding either.

### CR-2 — Overlay frequency caps across modes

`popup-cro` says maximum once per session. `onboarding-cro` permits guided tours of 3-5 steps (multiple overlays in one session). `paywall-upgrade-cro` caps per session but allows multiple trigger types.

**Resolution:** the once-per-session cap applies to *promotional/interruptive* overlays — popups whose goal is to convert the visitor for the site's benefit. It does not apply to:

- **User-initiated overlays** (click-triggered lead magnets, feature-gate paywalls the user clicked into): zero annoyance by definition, no cap needed.
- **Onboarding tours**: capped at 3-5 steps, dismissable, shown once per user lifetime, not once per session. They are part of the product's first-run experience, not a promotional layer.
- **In-app paywalls**: frequency is governed by Mode 3's cool-down rules (days, not hours) because they respond to user behavior (hitting a limit, clicking a gated feature), not to a timer.

The unifying rule: **frequency caps exist to limit unrequested interruptions. Requested or behavior-triggered overlays are bounded by their own mode's rules instead.**

**Confidence: high.** Each mode's own guidance is preserved; only the false universalization of one mode's cap is removed.

### CR-3 — Sequencing: onboarding before paywall

`onboarding-cro` holds that an upgrade ask before the aha moment fails. `paywall-upgrade-cro` explicitly lists "during onboarding" under when NOT to show a paywall and directs to onboarding first. The two skills agree; this is stated here as a rule because it is the most common mistake the merged skill will be asked to fix.

**Resolution:** the funnel is strictly ordered — **traffic → page conversion (Mode 1) → activation (Mode 2) → monetization (Mode 3)**. If free-to-paid conversion is low, before touching the paywall, confirm the activation event is defined and being reached. If activation is undefined or unreached, the paywall is not the problem; go to Mode 2.

**Corollary:** the same diagnostic applies upward. If the user reports low trial signups, check Mode 1 (the page) before assuming acquisition is the bottleneck.

**Confidence: high.** Both source skills state this independently.

### CR-4 — Fix vs. test

`page-cro` communication rules: never recommend A/B testing as a substitute for obvious fixes; call out what to fix vs. what to test. This governs all modes.

**Resolution:** if a defect is a clear violation of a stated principle (no escape hatch, broken message match, 12 form fields, no close button), **fix it** — do not test it. Test only where two defensible options genuinely compete (headline angle, trigger timing, CTA wording, price presentation). Every output must separate "fix now" from "test next"; never blur them.

**Confidence: high.**

---

## Step-by-step procedure

Run this regardless of mode.

1. **Load context** (Step 0). Read marketing context if present; note what it covers.
2. **Route to a mode** using the symptom table. If the symptom spans modes (e.g. "conversion is bad"), ask one question to localize: is the drop before signup, between signup and first value, or between value and payment?
3. **Gather mode-specific context.** Ask only what is not already in the marketing context.
   - Mode 1: page type, primary conversion goal, traffic source, current conversion rate, what has already been tried, whether heatmaps/session recordings exist.
   - Mode 2: what happens immediately after signup, where users drop off, whether activation is defined, cohort data on successful vs. churned users, activation rate target.
   - Mode 3: current free-to-paid rate, what triggers prompts today, what is behind the paywall, the aha moment, pricing model (per seat / usage / flat), mobile vs. web.
   - Mode 4: popup purpose, current performance, triggers in use, mobile vs. desktop traffic split, compliance requirements, what incentive can be offered.
4. **Run the relevant automation** if input data exists (`conversion_audit.py` for Mode 1, `activation_funnel_analyzer.py` for Mode 2). Treat the numeric score as a locator, not a verdict.
5. **Apply the mode's framework** and produce the mode's output format exactly.
6. **Every recommendation must name a specific element** — a specific step, metric, trigger, copy line, or screen component. Vague advice ("improve the headline", "make it clearer") is not a deliverable.
7. **Separate fix from test** (CR-4) and state expected impact and success metric for each item.
8. **Flag anti-patterns and compliance issues proactively**, especially in Mode 3 (dark patterns) and Mode 4 (GDPR, intrusive interstitials). Ethical constraints in Mode 3 are hard blocks.
9. **Define the measurement plan before the change ships**, not after: which metric, which baseline, which threshold constitutes success.

---

## Output artifacts

| Artifact | Mode | Description |
|---|---|---|
| CRO Audit Summary | 1 | Analysis across all 7 dimensions with issue severity ratings |
| Quick Wins List | 1 | ≤5 implementable changes with expected impact |
| High-Impact Recommendations | 1 | Each with rationale, effort estimate, success metric |
| Copy Alternatives | 1, 3, 4 | 2-3 variants per key element with reasoning per variant |
| A/B Test Hypotheses | 1-4 | Hypothesis × variant × success metric × priority |
| Activation Definition Doc | 2 | Defined aha moment, correlated action, success metric |
| Onboarding Flow Diagram | 2 | Step-by-step post-signup flow with drop-off points and decision branches |
| Checklist Copy | 2 | 3-7 items ordered by value, with completion messaging |
| Email Trigger Map | 2 | Trigger condition, timing, and goal for each onboarding email |
| Paywall Trigger Map | 3 | All trigger points with timing rules, cooldown periods, frequency caps |
| Full Paywall Screen Copy | 3 | Headline, value demonstration, feature comparison, CTA, escape hatch — per paywall type |
| Upgrade Flow Diagram | 3 | Paywall click → post-upgrade confirmation, with friction-reduction notes |
| Anti-Pattern Audit | 3 | Review for dark patterns, trust-damaging copy, conversion killers |
| Popup Strategy Map | 4 | Full popup inventory: type, trigger, segment, frequency rules, conflict resolution |
| Complete Popup Copy Set | 4 | Headline, subhead, CTA button, decline text, preview text |
| Mobile Adaptation Notes | 4 | Mobile trigger, sizing, and dismiss adjustments |
| Compliance Checklist | 4 | Consent language, privacy link placement, opt-in review, interstitial policy |

---

## Proactive triggers

Surface recommendations without being asked:

- **"This page isn't converting"** or high bounce → Mode 1 framework immediately.
- **A new landing page is being built** → offer a CRO review before launch.
- **Paid traffic is mentioned** → flag message-match and single-CTA discipline (Mode 1), and source-matched popup targeting (Mode 4).
- **"Users sign up but don't come back"** → frame as activation, not marketing. Ask about the activation event and post-signup flow.
- **Big drop between signup and first key action** → diagnose onboarding, not acquisition.
- **Low free-to-paid conversion** → ask where in the journey the paywall appears and whether the aha moment is reached first (CR-3).
- **Users hitting limits and churning** → distinguish limit frustration (fix timing and messaging) from wrong ICP (fix acquisition).
- **A trial expiration screen is shared** → audit for dark patterns, missing escape hatches, unclear value summarization.
- **Low email list growth or lead capture** → ask about the current popup strategy before recommending new channels.
- **GDPR or compliance mentioned** → cover consent, opt-in mechanics, and Google's intrusive-interstitials policy.
- **Mobile app monetization mentioned** → flag platform rules (App Store IAP, Google Play billing requirements).
- **A/B test results are reviewed** → generate the next round of hypotheses.

---

## Task-specific questions (by mode)

- Mode 1: What is your current conversion rate and goal? Where is traffic coming from? What does the signup/purchase flow look like after this page? Do you have user research, heatmaps, or session recordings? What have you already tried?
- Mode 2: What action most correlates with retention? What happens immediately after signup? Where do users currently drop off? What is your activation rate target? Do you have cohort analysis of successful vs. churned users?
- Mode 3: What is your current free-to-paid conversion rate? What triggers upgrade prompts today? What features are behind the paywall? What is the aha moment? What pricing model (per seat, usage, flat)? Mobile app, web app, or both?
- Mode 4: What is the primary goal for this popup? What is current popup performance, if any? What traffic sources? What incentive can you offer? Are there compliance requirements? Mobile vs. desktop traffic split?

---

## Confidence and unverified claims

Everything in the frameworks above is methodology — internally coherent and operationally executable. The following specific numeric claims are carried over from source skills and are **not verified**. Treat them as directional, cite them as "commonly cited", and never present them as measured fact for the user's product:

| Claim | Source mode | Status |
|---|---|---|
| Visitors understand value "within 5 seconds" | Mode 1 | Heuristic, not a measured constant. The intent is "above the fold, scannable". Use it as a review prompt, not a metric. |
| Email popup conversion 2-5%, exit intent 3-10%, click-triggered 10%+ | Mode 4 | Unsourced industry "typical" figures. Directionally plausible and useful for sanity-checking a result; not a benchmark to hold a team to. |
| Scroll depth 25-50%, time delay 30-60s | Mode 4 | Sensible defaults, not optimized values. They are starting points for a test, not targets. |
| "85% watch without sound" | carried in from `paid-ads` video guidance | Commonly quoted, unverified here. The *rule* (always caption video) is defensible on accessibility grounds alone regardless of the number. |
| App Store / Google Play billing specifics | Mode 3 | Platform rules change; verify current policy text before advising on IAP gating. |

**Claims that ARE supportable:** Google penalizes intrusive mobile interstitials (stated Google policy); dark patterns damage trust and long-term conversion (definitional, not statistical); subfolders consolidate link equity better than subdomains for most sites (industry consensus, though not a Google-confirmed ranking factor).

**Ethical standing (Mode 3):** every recommendation in this skill must be defensible if the user's customers could read it. Hiding close buttons, manufacturing false urgency, and guilt-trip decline copy are excluded by rule, not by taste — they raise short-term conversion while degrading trust and post-upgrade churn, which the metric set in Mode 3 is explicitly designed to catch.

---

## Related skills

- **marketing-context** — foundation. Load before this skill whenever ICP, positioning, pricing model, or brand voice is needed. This skill reads `.claude/product-marketing-context.md` as its primary context path.
- **ab-test-setup** — when a Mode 1-4 recommendation set is ready and needs a controlled experiment design.
- **paid-ads** — when the bottleneck is traffic quality or volume rather than conversion.
- **programmatic-seo** — when the page set being optimized is template-generated at scale.
