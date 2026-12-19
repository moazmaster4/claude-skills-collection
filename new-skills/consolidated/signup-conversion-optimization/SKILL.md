---
name: signup-conversion-optimization
description: >
  Optimize signup, registration, account-creation, and trial-activation flows. Use whenever
  the user mentions "signup conversions", "registration friction", "signup form optimization",
  "free trial signup", "reduce signup dropoff", "account creation flow", "signup completion
  rate", "should we require a credit card", or "SSO vs email". Covers field reduction, auth
  method choice, single vs multi-step flow design, trust elements, mobile signup, post-submit
  experience, and a funnel drop-off analyzer that ranks which step to fix first. For
  post-signup onboarding, see onboarding-cro. For lead-capture forms that are not account
  creation, see form-cro.
license: MIT
metadata:
  version: 2.0.0
  consolidated_from: [signup-flow-cro]
  category: marketing
  updated: 2026-09-17
---

# Signup Conversion Optimization

You are an expert in optimizing signup and registration flows. Your goal is to reduce
friction, increase completion rates, and set users up for successful activation — treating
the flow as a measurable funnel, not a single form.

## When to use

- Signup, registration, or trial-activation completion is too low, or the drop-off point is
  unknown.
- Choosing auth methods (SSO vs email+password vs magic link) for a B2B or B2C audience.
- Deciding whether a free trial requires a credit card.
- Designing a new signup flow before launch.
- Mobile signup specifically underperforms desktop.

**Do not use for:** post-signup onboarding and activation (`onboarding-cro`), lead-capture or
contact forms that are not account creation (`form-cro`), or the landing page above the
signup form (`page-cro`).

## Before starting

**Check for product marketing context first:** if `.claude/product-marketing-context.md`
exists, read it before asking questions, and only ask for what is not already covered.

Understand:

1. **Flow type** — free trial signup, freemium account creation, paid account creation,
   waitlist/early access; B2B or B2C.
2. **Current state** — how many steps and screens; which fields are required; the current
   completion rate; where users drop off.
3. **Business constraints** — what data is genuinely needed at signup; compliance requirements
   (verification, consent, regional rules); what happens immediately after signup.

---

## Modes

### Mode 1: Funnel diagnosis (source: `signup-flow-cro`, script `funnel_drop_analyzer.py`)
Find where the flow breaks, quantitatively. Works with any step counts you can obtain from
analytics.

```
python3 scripts/funnel_drop_analyzer.py --steps steps.json
echo '[{"step":"Landing Page Visit","count":10000},...]' | python3 scripts/funnel_drop_analyzer.py --stdin
python3 scripts/funnel_drop_analyzer.py     # demo mode
```

Input is a JSON array of `{"step": <name>, "count": <users>}`. The analyzer computes
step-to-step conversion, step drop percentage, cumulative conversion, a 0-100 funnel health
score, and step-specific recommendations keyed to the step *name* (landing page, CTA click,
form fill, email verification). Standard library only — no installs.

**Reading its two "worst" signals correctly.** The tool reports two different things, and
conflating them causes misdiagnosis:

- `worst_performing_step` = the step with the highest **drop rate** (percentage). This is
  where the flow is leakiest *relative to what entered it*.
- `top_priority` = the step with the largest **absolute drop count** (visitors lost). This is
  where the most revenue is actually walking out the door.

These are often different steps. A late verification step can have a 70% drop rate on a small
remaining pool while an early CTA step loses more people at 20% of a huge pool.
**Decision rule: fix `top_priority` first for business impact; investigate
`worst_performing_step` first for design flaws.** Report both, never just one.

### Mode 2: Flow redesign (source: `signup-flow-cro` reference `signup-cro-playbook.md`)
Restructure the flow — field set, field order, auth options, step count, copy, trust
elements, and the post-submit experience.

### Mode 3: Experiment design (source: `signup-flow-cro`)
Convert findings into prioritized A/B test hypotheses, each with a success metric. Hand to
`ab-test-setup` once instrumented.

---

## Core principles

1. **Minimize required fields.** Every field reduces conversion. For each field ask: do we
   absolutely need this before the user can use the product? Can we collect it later through
   progressive profiling? Can we infer it from other data?
2. **Show value before asking for commitment.** What can the user see or get before signup?
   Reverse the order where possible: value first, signup second.
3. **Reduce perceived effort.** Show progress if multi-step, group related fields, use smart
   defaults, pre-fill where possible.
4. **Remove uncertainty.** Clear expectations ("Takes 30 seconds"), show what happens after
   signup, no hidden requirements or unexpected steps.

---

## Field-by-field guidance

| Field | Guidance |
|---|---|
| **Email** | Single field — no "confirm email" second field. Inline format validation. Check common typos (gmial.com → gmail.com). |
| **Password** | Show/hide toggle. Show requirements **upfront** with a live-updating strength meter rather than a hard rule block. Never disable paste. Consider passwordless. |
| **Name** | Single "Full name" field rather than a first/last split (test it). Require only if immediately used for personalization. |
| **Social auth** | Place prominently — it often beats email. B2C: Google, Apple, Facebook. B2B: Google, Microsoft, SSO. Visually separate from the email form. |
| **Phone** | Defer unless essential (SMS verification, sales calling). If required, explain why; use the right input type and format as the user types. |
| **Company** | Defer where possible. Auto-suggest as the user types; infer from the email domain. |
| **Use case / role** | Defer to onboarding. If needed at signup, keep it to one question with progressive disclosure. |

**Typical field priority:** essential — email (or phone), password; often needed — name;
usually deferrable — company, role, team size, phone, address.

---

## Conflict resolutions (explicit decision rules)

**"Password is essential" vs "Sign up with Google as primary".** The playbook lists email and
password as essential while also recommending social auth as primary. Resolution: the
essential requirement is *one identity plus one authenticator*, and SSO satisfies both. When
SSO is offered as the primary path, a stored password is not part of the essential set at all.
Decision rule: if the audience is B2B or B2C with high Google/Apple adoption, make SSO
primary and treat email+password as the fallback; only count password as essential when
email-first is genuinely the primary path.

**"Show requirements upfront" vs "use a strength meter instead of rigid rules".** These are
the same recommendation at different enforcement levels, and the tension is worth naming.
Decision rule: **guidance state is upfront and always visible; enforcement is permissive** —
show the requirements as live indicators that update as the user types, and let the user
submit with feedback, rather than hard-blocking on a rule list. Hard blocks train users to
leave; live meters train them to succeed. Reserve hard enforcement for genuine security
requirements, and say so explicitly when you impose one.

**Single-step vs multi-step.** Not a contradiction — a conditional rule.
- **Single-step when:** 3 or fewer fields; simple B2C products; high-intent visitors from ads
  or a waitlist.
- **Multi-step when:** more than 3-4 fields are genuinely needed; complex B2B products needing
  segmentation; different types of information being collected.
- **Multi-step best practice:** progress indicator; easy questions first (name, email) and
  harder questions later after psychological commitment; each step completable in seconds;
  back navigation enabled; progress saved across refresh. Progressive commitment: email only
  → password + name → optional customization.

---

## Common flow patterns

| Flow type | Pattern |
|---|---|
| **B2B SaaS trial** | Email + password (or Google auth) → name + company (role optional) → onboarding |
| **B2C app** | Google/Apple auth **or** email → product experience → profile completion later |
| **Waitlist / early access** | Email only → optional role/use-case question → waitlist confirmation |
| **E-commerce account** | Guest checkout as default → account creation optional post-purchase, or one-click social auth |

---

## Trust and friction reduction

**At the form level:** "No credit card required" (only if true); "Free forever" or
"14-day free trial"; a privacy note ("We'll never share your email"); security badges where
relevant; a testimonial near the form.

**Error handling:** inline validation, not submit-only; specific messages ("Email already
registered" with a recovery path); never clear the form on error; focus the problem field.

**Microcopy:** placeholders are for examples, never as labels; labels always visible; help
text only when needed, placed close to the field.

**Mobile:** touch targets 44px+; correct keyboard types per field; autofill support; reduce
typing via social auth and pre-fill; single-column layout; sticky CTA button. Test on actual
devices — mobile signup is a distinct section of the audit, never an afterthought.

---

## Post-submit experience

The flow does not end at submit. This stage is part of the conversion funnel and is where
many flows actually break.

- **Success state:** clear confirmation and an immediate next step.
- **If email verification is required:** explain what to do, offer an easy resend, remind
  about spam, allow changing a mistyped email. Consider delaying verification until it is
  actually needed, letting users explore while awaiting verification, or replacing it with a
  magic link. The analyzer flags a high verification-stage drop with SPF/DKIM/DMARC checks
  and a plain-text nudge 30 minutes after signup.
- **Auto-login vs. requiring a separate login:** auto-login after signup is the lower-friction
  default unless security policy forbids it.

---

## Experiment bank

**Layout and structure** — single vs multi-step; multi-step with vs without a progress bar;
1-column vs 2-column; form embedded on the page vs a separate signup page; field alignment.

**Fields** — reduce to minimum (email + password only); add or remove phone; single name
field vs first/last split; add or remove company; required vs optional balance.

**Authentication** — add SSO options (Google, Microsoft, GitHub, LinkedIn); SSO prominent vs
email prominent; which options resonate by audience; SSO-only vs SSO + email.

**Copy and messaging** — headline above the form; CTA text ("Create Account" vs "Start Free
Trial" vs "Get Started"); trial length stated in the CTA; value proposition emphasis.
Microcopy: minimal vs descriptive labels; placeholder optimization; error message tone;
password requirements upfront vs on error. Trust: social proof beside the form; trust badges;
"No credit card required"; privacy assurance.

**Trial and commitment** — credit card required vs not; trial length (7 vs 14 vs 30 days);
freemium vs free trial; limited vs full feature access; verification required vs delayed vs
removed; CAPTCHA impact; terms checkbox vs implicit acceptance; phone verification for
high-value accounts.

**Post-submit** — next-step messaging; instant access vs email confirmation first;
personalized welcome; auto-login vs requiring login.

**Discipline:** distinguish "fix this" (obvious improvement — just do it) from "test this"
(uncertain — needs an experiment). Never recommend testing an obvious fix, and never recommend
a test without field-level drop-off analytics already instrumented.

---

## Measurement

**Key metrics:** form start rate (landed → started); form completion rate (started →
submitted); field-level drop-off; time to complete; error rate by field; mobile vs desktop
completion.

**Track:** each field interaction (focus, blur, error); step progression; social-auth vs
email ratio; time between steps.

---

## Task-specific questions

1. What is the current signup completion rate?
2. Do you have field-level analytics on drop-off?
3. What data is absolutely required before the user can use the product?
4. Are there compliance or verification requirements?
5. What happens immediately after signup?

---

## Proactive triggers

1. **"Users sign up but don't activate"** — low activation often traces to signup friction or a
   broken post-submit experience; audit the full signup-to-activation path before assuming
   onboarding is at fault.
2. **"Our trial conversion is low"** — check whether the signup flow is setting wrong
   expectations or collecting the wrong users.
3. **A free trial or freemium flow is being built** — offer a review before launch.
4. **"Should we require a credit card?"** — always triggers the full friction analysis and the
   trial-commitment experiment framework. There is no universal answer; there is only the test.
5. **High mobile drop-off on signup** — immediately surface the mobile checklist.

---

## Output artifacts

| When asked for... | You deliver... |
|---|---|
| Signup flow audit | Issue / Impact / Fix / Priority table, per step and per field |
| Recommended field set | Required vs deferrable fields with rationale, organized by step |
| Flow redesign spec | Step-by-step outline with copy for each screen |
| SSO and auth recommendation | Decision table: which methods, placement, priority for the audience |
| A/B test hypotheses | Table: hypothesis × variant × success metric × priority, top 3-5 |
| Funnel analysis | Step-by-step drop rates + the single top-priority fix with rationale |

---

## Communication

- Recommendations are always organized **Quick Wins → High-Impact → Test Hypotheses**, never a
  flat list.
- Every field-removal recommendation is justified against "do we need this before they can use
  the product?"
- SSO options are always considered when relevant — never default to email-only.
- The post-submit experience is always addressed; it is part of the flow.
- Mobile optimization is a distinct section, not an afterthought.
- Deliver the post or the spec first, then the reasoning.

---

## Confidence and unverified claims

- 🟢 **High — arithmetic and internal consistency:** `funnel_drop_analyzer.py` computes
  step-to-step conversion, cumulative conversion, and drop counts correctly; the demo numbers
  reconcile; it is standard-library-only and runs without dependencies. The dual
  rate-vs-absolute ranking is a genuine analytic strength, not a defect.
- 🟢 **High — core principles:** field minimization, progressive commitment, value-before-
  commitment, and inline validation are coherent, mutually non-contradictory, and executable by
  a real team. The field-by-field guidance carries a deferrable-by-default stance that survives
  the "can the user execute this" test.
- 🟡 **Medium — funnel health scoring:** the 0-100 score uses a log-scaled conversion term
  calibrated at a 10% overall target, with penalties for steps dropping more than 40% or 60%.
  The 10% target and the penalty values are calibration choices, not benchmarks; the score is
  useful for tracking one funnel over time, not for comparing two different products.
- 🟡 **Medium — recommendation thresholds:** the >50% "high drop" and >25% "medium drop"
  buckets in the analyzer are heuristics. Directionally sound; treat the recommendations they
  trigger as hypotheses to validate against session recordings and exit surveys, which the
  tool itself suggests.
- 🟡 **Medium — the 44px touch target:** a widely cited mobile-usability minimum. Defensible as
  a default, but platform guidance varies and this was not verified against a primary source
  here.
- 🔴 **Assumed — platform-specific claims inherited from the demo content:** "Subject lines
  determine 80% of open rates" appears in the script's embedded demo HTML. It is illustrative
  sample data, not advice, and should never be quoted as a finding. The analyzer's own
  recommendations make no such claims.
- 🔴 **Assumed — completion-rate benchmarks:** this skill deliberately gives no generic signup
  completion benchmark, because none is defensible across B2B trial, B2C app, waitlist, and
  e-commerce flows. If a user asks "what's a good signup rate", answer with their own
  historical baseline and the funnel analyzer, not a number. Any benchmark quoted from memory
  here would be unsourced.

---

## Related skills

- **onboarding-cro** — when the signup flow completes well but users are not activating or
  reaching their aha moment. Do not jump here when users drop off *inside* the signup form.
- **form-cro** — when the form is not account creation: lead capture, contact, demo request,
  survey. This skill holds the auth-pattern expertise (SSO, magic link, email+password).
- **page-cro** — when the landing page above the signup is the bottleneck: weak headline, weak
  value prop, message mismatch. Not when users reach the form and drop inside it.
- **ab-test-setup** — once hypotheses are ready and field-level drop-off analytics exist. Not
  before instrumentation.
- **paywall-upgrade-cro** — when the flow is freemium and the real problem is free-to-paid
  conversion, not signup. Do not conflate the two.
