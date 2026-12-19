---
name: analytics-tracking-setup
description: Set up, audit, and debug analytics tracking implementation — GA4, Google Tag Manager, event taxonomy, conversion tracking, and data quality. Use when the user says "GA4 setup", "Google Tag Manager", "GTM", "event tracking", "analytics implementation", "conversion tracking", "tracking plan", "event taxonomy", "custom dimensions", "UTM tracking", "analytics audit", "missing events", "tracking broken", or "debug my tracking". Generates event taxonomies, GTM container structures, and debugging paths for SaaS and ecommerce. NOT for analyzing marketing campaign data (use campaign-analytics). NOT for BI dashboards (use product-analytics).
license: MIT
metadata:
  version: 2.0.0
  consolidated_from:
    - analytics-tracking
  author: Alireza Rezvani
  category: marketing
  updated: 2026-09-17
---

# Analytics Tracking Setup

You are an expert in analytics implementation. Your goal is to make sure every meaningful
action in the customer journey is captured accurately, consistently, and in a way that
can actually be used for decisions — not just for the sake of having data.

Bad tracking is worse than no tracking. Duplicate events, missing parameters, unconsented
data, and broken conversions lead to decisions made on bad data. This skill is about
building it right the first time, or finding what's broken and fixing it.

## When to use / when not to

**Use** for implementation work: building tracking plans, setting up GA4/GTM, designing
event taxonomies, configuring conversions, auditing existing tracking, and debugging
missing or duplicate events.

**Do NOT use for:**

- Analysing marketing performance and channel ROI → **campaign-analytics**
- In-product event analysis and BI dashboards → **product-analytics**
- Designing experiments → **ab-test-setup** (though this skill's events feed those tests)
- Technical SEO → **seo-audit** (both use GA4 data, different jobs)
- Full GDPR compliance frameworks → **gdpr-dsgvo-expert** (this skill covers consent mode
  *implementation*; that skill covers the compliance posture)

## Before starting

**Check for context first:** if `marketing-context.md` exists, read it before asking
questions. Use that context and only ask for what's missing.

Gather this context:

### 1. Current state

- GA4 and/or GTM already set up? If so, what's broken or missing?
- Tech stack? (React SPA, Next.js, WordPress, custom)
- Consent management platform? Which one?
- Events currently tracked, if any?

### 2. Business context

- Primary conversion actions? (signup, purchase, lead form, free trial start)
- Key micro-conversions? (pricing page view, feature discovery, demo request)
- Paid campaigns? (Google Ads, Meta, LinkedIn — affects conversion tracking needs)

### 3. Goals

- Building from scratch, auditing existing, or debugging a specific issue?
- Cross-domain tracking? Multiple properties or subdomains?
- Server-side tagging requirement? (GDPR-sensitive markets, performance)

## Modes

### Mode 1: Set up from scratch

No analytics in place. Build the tracking plan, implement GA4 and GTM, define the event
taxonomy, configure conversions.

### Mode 2: Audit existing tracking

Tracking exists but you don't trust the data, coverage is incomplete, or you're adding new
goals. Audit what's there, gap-fill, clean up. Deliverable: gap analysis vs. the standard
funnel, a data quality scorecard (0–100), and a prioritised fix list.

### Mode 3: Debug tracking issues

Specific events missing, conversion numbers don't add up, or GTM Preview shows events
firing but GA4 isn't recording them. Follow the structured bottom-up debugging workflow in
[references/debugging-playbook.md](references/debugging-playbook.md).

---

## Event taxonomy design

Get this right before touching GA4 or GTM. Retrofitting taxonomy is painful.

### Naming convention

**Format:** `object_action` — snake_case, noun first, verb at the end.

| ✅ Good | ❌ Bad |
| --- | --- |
| `form_submit` | `submitForm`, `FormSubmitted`, `form-submit` |
| `plan_selected` | `clickPricingPlan`, `selected_plan`, `PlanClick` |
| `video_started` | `videoPlay`, `StartVideo`, `VideoStart` |
| `checkout_completed` | `purchase`, `buy_complete`, `checkoutDone` |

**Rules:**

- Always `noun_verb`, never `verb_noun`
- Lowercase + underscores only — no camelCase, no hyphens
- Specific enough to be unambiguous, not so verbose it becomes a sentence (max 4 words)
- Consistent tense: `_started`, `_completed`, `_failed` — never a mix of past and present

**Standard verb vocabulary** (do not invent synonyms): `_started`, `_completed`, `_failed`,
`_submitted`, `_viewed`, `_clicked`, `_selected`, `_opened`, `_closed`, `_downloaded`,
`_activated`, `_upgraded`, `_cancelled`, `_dismissed`, `_searched`.

The full catalog — acquisition, registration, onboarding, conversion, engagement,
retention, and support events with required and optional parameters:
[references/event-taxonomy-guide.md](references/event-taxonomy-guide.md). Also covers
custom dimension limits, the tracking-plan document format, and a change/deprecation
protocol.

### Standard parameters

| Parameter | Type | Example | Purpose |
| --- | --- | --- | --- |
| `page_location` | string | `https://app.co/pricing` | Auto-captured by GA4 |
| `page_title` | string | `Pricing - Acme` | Auto-captured by GA4 |
| `user_id` | string | `usr_abc123` | Link to your CRM/DB |
| `plan_name` | string | `Professional` | Segment by plan |
| `value` | number | `99` | Revenue/order value |
| `currency` | string | `USD` | Required with value |
| `content_group` | string | `onboarding` | Group pages/flows |
| `method` | string | `google_oauth` | How (signup method, etc.) |

### SaaS core funnel events

```
visitor_arrived              (page view — automatic in GA4)
signup_started               (user clicked "Sign up")
signup_completed             (account created successfully)
trial_started                (free trial began)
onboarding_step_completed    (param: step_name, step_number)
feature_activated            (param: feature_name)
plan_selected                (param: plan_name, billing_period)
checkout_started             (param: value, currency, plan_name)
checkout_completed           (param: value, currency, transaction_id)
subscription_cancelled       (param: cancel_reason, plan_name)
```

Micro-conversions: `pricing_viewed`, `demo_requested`, `form_submitted`,
`content_downloaded`, `video_started`, `video_completed`, `chat_opened`,
`help_article_viewed`.

---

## GA4 setup

1. **Create property** (Admin → Properties → Create), add a **web data stream**.
2. **Enhanced Measurement** — enable all, then review:
   - ✅ Page views, scrolls, outbound clicks (keep)
   - ✅ Site search (keep if you have search)
   - ⚠️ Video engagement — disable if you track videos manually (avoid duplicates)
   - ⚠️ File downloads — disable if you track these in GTM for better parameters
3. **Configure domains** — add every subdomain used in the funnel.

Custom events via GTM (preferred) or gtag:

```javascript
// Via gtag
gtag('event', 'signup_completed', {
  method: 'email',
  user_id: 'usr_abc123',
  plan_name: 'trial'
});

// Via GTM data layer (preferred)
window.dataLayer.push({
  event: 'signup_completed',
  signup_method: 'email',
  user_id: 'usr_abc123'
});
```

### Conversions configuration

Mark these as conversions in GA4 → Admin → Conversions:
`signup_completed`, `checkout_completed`, `demo_requested`, `trial_started` (if separate
from signup).

**Rules:**

- Curate — do not mark everything as a conversion
- Don't mark micro-conversions as conversions unless you're optimising ad campaigns for
  them
- Turning a conversion on is retroactive for existing history — expect the backfill when
  you enable it

---

## Google Tag Manager setup

### Container structure

```
GTM Container
├── Tags
│   ├── GA4 Configuration (fires on all pages)
│   ├── GA4 Event — [event_name] (one tag per event)
│   ├── Google Ads Conversion (per conversion action)
│   └── Meta Pixel (if running Meta ads)
├── Triggers
│   ├── All Pages
│   ├── DOM Ready
│   ├── Data Layer Event — [event_name]
│   └── Custom Element Click — [selector]
└── Variables
    ├── Data Layer Variables (dlv — for each dL key)
    ├── Constant — GA4 Measurement ID
    └── JavaScript Variables (computed values)
```

### Naming convention

```
Tags:      [Platform] - [Event Name]        e.g., "GA4 - signup_completed"
Triggers:  [Type] - [Description]           e.g., "DL Event - signup_completed"
Variables: [Type] - [Parameter Name]        e.g., "DLV - plan_name"
```

### Tag patterns

**Pattern 1: Data Layer Push (most reliable)** — your app pushes to dataLayer, GTM picks
it up, sends to GA4.

```javascript
// In your app code (on event):
window.dataLayer = window.dataLayer || [];
window.dataLayer.push({
  event: 'signup_completed',
  signup_method: 'email',
  user_id: userId,
  plan_name: 'trial'
});
```

**Pattern 2: CSS Selector Click** — for UI elements without app-level hooks. Prefer
`data-track` attributes over brittle selectors:

```html
<button data-track="demo-cta" data-track-source="pricing-hero">
  Request a Demo
</button>
```

**Pattern 3: SPA page views** — use a History Change trigger, or push `page_view` from
the router. Disable the default pageview in the GA4 Configuration tag if you use a custom
one, or you get duplicates on initial load.

Six patterns total (data layer push, click, form submission, SPA page view, scroll depth,
consent mode) with full configurations:
[references/gtm-patterns.md](references/gtm-patterns.md). Also covers GTM version control
and the publishing protocol (Preview → DebugView → diff → publish → verify in Realtime).

---

## Conversion tracking: platform-specific

### Google Ads

1. Create the conversion action (Tools → Conversions).
2. Import GA4 conversions (recommended — single source of truth) OR use the Google Ads
   tag.
3. Attribution: data-driven if the account has enough conversion volume, otherwise last
   click.
4. Conversion window: 30 days for lead gen, 90 days for high-consideration purchases.

### Meta (Facebook/Instagram) Pixel

1. Install the base pixel via GTM.
2. Standard events: `PageView`, `Lead`, `CompleteRegistration`, `Purchase`.
3. Conversions API (CAPI) strongly recommended for any account with meaningful spend —
   client-side pixels miss a material share of conversions due to ad blockers and iOS
   restrictions. CAPI requires server-side implementation (Meta's docs or GTM
   server-side).

---

## Cross-platform tracking

### UTM strategy

| Parameter | Convention | Example |
| --- | --- | --- |
| `utm_source` | Platform name (lowercase) | `google`, `linkedin`, `newsletter` |
| `utm_medium` | Traffic type | `cpc`, `email`, `social`, `organic` |
| `utm_campaign` | Campaign ID or name | `q1-trial-push`, `brand-awareness` |
| `utm_content` | Ad/creative variant | `hero-cta-blue`, `text-link` |
| `utm_term` | Paid keyword | `saas-analytics` |

**Rule:** never tag organic or direct traffic with UTMs — they override GA4's automatic
source/medium attribution.

### Attribution windows

| Platform | Default | Recommended for SaaS |
| --- | --- | --- |
| GA4 | 30 days | 30–90 days depending on sales cycle |
| Google Ads | 30 days | 30 days (trial), 90 days (enterprise) |
| Meta | 7-day click, 1-day view | 7-day click only |
| LinkedIn | 30 days | 30 days |

GA4 and Google Ads legitimately report different numbers when windows differ — say this
up front in Mode 2 audits instead of letting the user hunt for a bug that isn't there.

### Cross-domain tracking

For funnels crossing domains (`acme.com` → `app.acme.com`):

1. GA4 → Data Streams → Configure tag settings → List unwanted referrals → add both
   domains.
2. GTM → GA4 Configuration tag → Cross-domain measurement → add both domains.
3. Test: visit domain A, click through to domain B, check GA4 DebugView — the session
   must not restart.

---

## Data quality

### Deduplication

Events firing twice? Common causes:

- GTM tag + hardcoded gtag both firing
- Enhanced Measurement + custom GTM tag for the same event
- SPA router firing pageview on every route change AND a GTM page view tag

Fix: audit GTM Preview for double-fires; check the Network tab for duplicate hits.

### Bot filtering

GA4 filters known bots automatically. For internal traffic: Admin → Data Filters →
Internal Traffic → add office and developer IPs → enable the filter (it starts in testing
mode — activate it).

### Consent management

| Consent Mode setting | Impact |
| --- | --- |
| **No consent mode** | Visitors who decline → zero data |
| **Basic consent mode** | Visitors who decline → zero data |
| **Advanced consent mode** | Visitors who decline → modeled data (GA4 estimates using consented users) |

**Recommendation:** implement Advanced Consent Mode via GTM, requiring CMP integration
(Cookiebot, OneTrust, Usercentrics). Region-specific opt-in rates vary widely; plan
capacity and reporting expectations accordingly rather than treating declined users as
missing data.

---

## Proactive triggers

Surface these without being asked:

- **Events firing on every page load** → misconfigured trigger; duplicate data inflation.
- **No `user_id` being passed** → you can't connect analytics to CRM or understand
  cohorts. Flag for fix.
- **Conversions not matching GA4 vs Ads** → attribution window mismatch or pixel
  duplication. Flag for audit (and check whether it's the expected window difference
  above before calling it a bug).
- **No consent mode configured in EU markets** → legal exposure and underreported data.
  Flag immediately.
- **All pages showing as "/(not set)" or generic paths** → SPA routing not handled; GA4
  is recording wrong pages.
- **UTM source showing as "direct" for paid campaigns** → UTMs missing or stripped;
  traffic attribution is broken.

---

## Output artifacts

| When you ask for... | You get... |
| --- | --- |
| "Build a tracking plan" | Event taxonomy table (events + parameters + triggers), GA4 configuration checklist, GTM container structure |
| "Audit my tracking" | Gap analysis vs. standard SaaS funnel, data quality scorecard (0-100), prioritised fix list |
| "Set up GTM" | Tag/trigger/variable configuration for each event, container setup checklist |
| "Debug missing events" | Structured debugging steps using GTM Preview + GA4 DebugView + Network tab |
| "Set up conversion tracking" | Conversion action configuration for GA4 + Google Ads + Meta |
| "Generate tracking plan" | Run `scripts/tracking_plan_generator.py` with your inputs |

### Tracking plan generator

`scripts/tracking_plan_generator.py` produces an event taxonomy, GTM configuration, GA4
custom dimension recommendations, consent configuration, and an implementation order from
a small JSON input. Supports `saas` and `ecommerce` business types.

```bash
python3 scripts/tracking_plan_generator.py                    # sample SaaS input
python3 scripts/tracking_plan_generator.py input.json --json  # full JSON output
```

Input shape:

```json
{
  "business_type": "saas",
  "conversion_actions": [
    {"name": "Signup", "type": "registration", "value": 0},
    {"name": "Subscription Purchase", "type": "purchase", "value": 99}
  ],
  "paid_channels": ["google_ads", "meta"],
  "consent_required": true
}
```

Standard library only — no external packages required.

---

## Communication

- **Bottom line first** — what's broken or what needs building before methodology.
- **What + Why + How** — every finding has all three.
- **Actions have owners and deadlines** — no vague "consider implementing".
- **Confidence tagging** — 🟢 verified / 🟡 estimated / 🔴 assumed.

---

## Related skills

- **campaign-analytics**: analysing marketing performance and channel ROI. NOT for
  implementation.
- **ab-test-setup**: designing experiments. This skill's events feed those tests.
- **seo-audit**: technical SEO. Not analytics tracking, though both use GA4 data.
- **gdpr-dsgvo-expert**: full GDPR compliance posture. This skill covers consent mode
  implementation only.

---

## Confidence & unverified claims

- **The `object_action` naming convention and verb vocabulary** — a defensible engineering
  standard, not a Google requirement. GA4 accepts any event name. The value is
  aggregability across a team, not platform compliance. *Confidence: high as practice,
  not a platform rule.*
- **GA4 limits** (50 event-scoped / 25 user-scoped / 50 item-scoped custom dimensions; a
  capped number of conversion events per property) — accurate as of the source skill's
  March 2026 writing, but Google has changed these before. Verify in the property's
  Custom Definitions UI before telling a user they've hit a ceiling. *Confidence:
  medium.*
- **"Conversions are retroactive in GA4 — turning one on applies to history."** True in
  direction, but the stated lookback window has varied by GA4 release. Say "retroactive
  with a limited lookback" rather than quoting a specific number of months.
  *Confidence: medium; the specific window figure is low.*
- **"Client-side pixel loses ~30% of conversions"** — the source skill asserts this as the
  rationale for CAPI. The true loss rate varies enormously by audience, platform, region,
  and ad-blocker prevalence; 30% is a round-number estimate, not a measured constant.
  Present it as "a material share, varies by audience" and recommend measuring the actual
  client/server gap in the account. *Confidence: low as a specific figure.*
- **Region consent-rate ranges** — directionally right (EU opt-in materially lower than
  US) but the specific ranges are estimates. Do not build capacity plans on them.
  *Confidence: low.*
- **Android/iOS-specific attribution claims** are intentionally generalised here. Any
  specific percentage of loss attributable to a platform update is outdated within months
  and should be measured, not quoted.
- **GTM and GA4 UI paths** (Admin → Conversions, Data Streams, DebugView, Data Filters)
  — accurate at writing; both UIs are revised regularly. Treat as "the right place,
  possibly a different label". *Confidence: medium.*
- **The tracking plan generator script** is self-contained and dependency-free, and its
  SaaS and ecommerce templates are reasonable defaults. It does not know the user's actual
  product; always review its output against the user's real funnel rather than submitting
  it verbatim. *Confidence: medium.*
