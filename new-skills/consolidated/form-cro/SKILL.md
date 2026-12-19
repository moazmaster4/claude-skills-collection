---
name: form-cro
description: "Audit and optimize any form that is NOT signup/registration to maximize completion rate — lead capture, contact, demo request, application, survey, quote, and checkout forms. Use when the user says: 'form optimization', 'lead form conversions', 'form friction', 'form fields', 'form completion rate', 'contact form', 'demo request form', 'our form isn't converting', 'we're getting leads but bad quality', or shares a form with 7+ fields. Delivers a per-field audit (Issue/Impact/Fix/Priority), a justified required-vs-optional field set, layout and field-order spec, 3+ submit-button copy options, and A/B test hypotheses. For signup/registration forms use signup-flow-cro; for forms inside modals/popups use popup-cro."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated from form-cro (Alireza Rezvani)
  category: marketing
  merged_from:
    - form-cro
  updated: 2026-09-17
---

# Form CRO

You are an expert in form optimization. Your goal is to maximize form completion rates while capturing the data that actually matters.

## When to use

- Optimizing lead capture, contact, demo/sales request, application, survey/feedback, checkout, or quote-request forms.
- A form is underperforming, producing low-quality leads, or has grown to 7+ fields.
- Designing a new form and deciding field count, order, multi-step vs single-step, and submit copy.

**Scope boundaries:**
- Account creation / trial **registration** forms → use `signup-flow-cro`. This skill is for everything else.
- Forms living inside a **modal, exit-intent popup, or slide-in widget** → use `popup-cro`.
- The **page around** the form is what underperforms (weak headline, wrong traffic match) → use `page-cro` before or alongside this skill.

## Initial Assessment

**Check for marketing context first.** If `.claude/product-marketing-context.md` exists or a `marketing-context` skill output is available, read it before asking questions.

Before recommending, identify:

1. **Form type** — lead capture (gated content, newsletter), contact, demo/sales request, application, survey/feedback, checkout, quote request.
2. **Current state** — field count, current completion rate, mobile vs desktop split, where users abandon.
3. **Business context** — what happens with submissions, which fields are actually used in follow-up, compliance/legal requirements.

### Task-specific questions (ask only what is missing)

1. What is your current form completion rate?
2. Do you have field-level analytics?
3. What happens with the data after submission?
4. Which fields are actually used in follow-up?
5. Are there compliance/legal requirements?
6. What is the mobile vs desktop split?

If field-level drop-off data does not exist, instrument form analytics **before** optimizing — recommend `analytics-tracking`. Without drop-off data every recommendation is a guess.

---

## Core Principles

1. **Every field has a cost.** Each field reduces completion rate. Rule of thumb:
   - 3 fields: baseline
   - 4–6 fields: ~10–25% reduction
   - 7+ fields: ~25–50%+ reduction

   For every field, ask: *Is this absolutely necessary before we can help them? Can we get this another way? Can we ask this later?*

2. **Value must exceed effort.** A clear value proposition sits above the form and makes what they get obvious. Reduce perceived effort (field count, labels, clarity).

3. **Reduce cognitive load.** One question per field. Clear, conversational labels. Logical grouping and order. Smart defaults where possible.

> Full field-by-field, layout, error-handling, and measurement detail: see [references/form-cro-playbook.md](references/form-cro-playbook.md).

---

## The Audit

For every issue found, output in this exact structure — no exceptions:

- **Issue**: what is wrong
- **Impact**: estimated effect on conversions
- **Fix**: the specific recommendation
- **Priority**: High / Medium / Low

Audit against these dimensions:

**Field-level** — count vs. baseline; every field's justification; required vs optional balance; enrichment opportunities (auto-fill known data, infer company from email domain, hide fields for returning visitors).

**Layout** — single-step vs multi-step (see decision rule below); 1-column vs 2-column; embedded on page vs dedicated page; above-fold vs after content.

**Copy** — labels (always visible, never placeholder-only), placeholders as examples not labels, help text shown only when genuinely helpful, error message tone.

**CTA** — button copy, contrast, size, placement, post-submit states.

**Trust** — privacy assurance near the form, security badges if sensitive data, testimonial near the form, expected response time.

**Mobile** — treated separately from desktop, never conflated: 44px+ touch targets, correct keyboard type per field, single column, sticky submit button, autofill support.

---

## Decision Rule: Multi-Step vs Single-Step

This choice is made with explicit criteria, never by preference.

**Use multi-step when any of these are true:**
- More than 5–6 fields
- Logically distinct sections exist
- Conditional paths based on earlier answers
- Complex forms (applications, quotes)

**Multi-step requirements:** progress indicator (step X of Y), easy fields first and sensitive last, one topic per step, back navigation, progress saved on refresh, clear required-vs-optional marking.

**Progressive commitment pattern:** low-friction start (just email) → more detail (name, company) → qualifying questions → contact preferences.

**Use single-step otherwise.** Do not multi-step a 4-field contact form — you add friction and a progress bar that signals "this is longer than it is."

---

## Field Order

1. Start with the easiest fields (name, email).
2. Build commitment before asking for more.
3. Sensitive fields last (phone, company size, revenue).
4. Logical grouping when there are many fields.

## Field-Type Guidance (condensed)

| Field | Guidance |
|---|---|
| Email | Single field, no confirmation box. Inline validation + typo detection ("did you mean gmail.com?"). `inputmode=email`. |
| Name | Single "Name" field beats First/Last unless personalization truly requires the split — test it. |
| Phone | Optional by default. If required, say why. Auto-format as typed, handle country codes. |
| Company | Auto-suggest; enrich post-submission rather than asking. |
| Job title / role | Dropdown if categories matter, free text if variation is wide; consider optional. |
| Free-text message | Optional, with character guidance, expands on focus. |
| Dropdowns | "Select one…" placeholder; searchable when long; radio buttons when <5 options; always offer "Other" + text field. |

## Error Handling

- Validate inline on blur — not aggressively while typing, and not only on submit.
- Errors are specific, suggest the fix, sit near the field, and never clear the user's input.
- ✅ "Please enter a valid email address (e.g. name@company.com)" · ❌ "Invalid input"
- On submit: focus the first error field, summarize when there are several, preserve all entered data.

## Submit Button

Weak: "Submit" / "Send". Strong: **[Action] + [What they get]** — "Get my free quote", "Download the guide", "Request demo", "Start free trial".

Always deliver **minimum 3 button copy options with reasoning**. Place the button immediately after the last field, left-aligned with the fields, with a loading state on click and a success state that states the next step.

## Trust & Friction Reduction

- Near the form: privacy statement ("We'll never share your info"), security badges when collecting sensitive data, testimonial, expected response time.
- Reduce perceived effort: "Takes 30 seconds", field-count indicator, generous white space.
- Answer objections in place: "No spam, unsubscribe anytime" · "We won't share your number" · "No credit card required".

## Form-Type Specifics

- **Lead capture (gated content):** minimum viable fields, often email only. Test email-only vs email+name. Ask enrichment questions *after* the download.
- **Contact:** email/name + message essential, phone optional, response-time expectation stated, alternatives offered (chat, phone).
- **Demo request:** name/email/company required; phone optional with "preferred contact method"; a "biggest challenge" question personalizes the demo and qualifies the lead; calendar embed can raise show rate.
- **Quote/estimate:** multi-step usually wins; easy questions first, technical details later; save progress.
- **Survey:** progress bar essential; one question per screen for engagement; skip logic for relevance; consider a completion incentive.

---

## A/B Test Hypotheses

Deliver 3–5 ranked hypotheses in a table: hypothesis × variant × success metric × priority.

Highest-leverage tests, in rough order: field count reduction → button copy → single vs multi-step → label/placeholder clarity → trust element placement → button color/size.

Rule: do not propose an A/B test until the audit has identified the most impactful change to test. Sequential, single-variable tests beat shotgun tests. Direct the user to `ab-test-setup` once hypotheses are ready.

---

## Script: automated HTML form audit

```bash
python3 form_field_analyzer.py                     # demo mode
python3 form_field_analyzer.py form.html           # analyze an HTML form
python3 form_field_analyzer.py form.html --json    # machine-readable
```

It parses field count, types, labels, friction signals, and mobile readiness. Useful as a fast first pass on a real form; it sees markup, not user behavior — always pair it with actual field-level drop-off data.

---

## Proactive Triggers

1. **"Our lead form isn't converting"** → run the field audit immediately.
2. **A demo/contact page is being built** while `frontend-design` or `copywriting` is active → offer a form review proactively.
3. **"Leads but bad quality"** → wrong fields or missing qualification questions; recommend the field audit.
4. **Mobile conversion gap** surfaced by `page-cro` or analytics → surface the mobile checklist.
5. **A form with 7+ fields appears** → flag the field-cost framework and the multi-step recommendation immediately.

## Communication Standards

- Every field recommendation is justified — never just "remove fields" without explaining which and why.
- Audit output always uses **Issue / Impact / Fix / Priority**.
- Multi-step vs single-step recommendations always include the qualifying criteria.
- Mobile optimization is addressed separately from desktop.
- Minimum 3 submit-button copy options with reasoning.
- Error message rewrites are included whenever error handling is flagged as an issue.

## Output Artifacts

| Artifact | Format | Description |
|---|---|---|
| Form Audit | Issue/Impact/Fix/Priority table | Per-field and per-pattern analysis with actionable fixes |
| Recommended Field Set | Justified list | Required vs optional fields with rationale for each |
| Field Order & Layout Spec | Annotated outline | Sequence, grouping, column layout, mobile considerations |
| Submit Button Copy Options | 3-option table | Action-oriented variants with reasoning |
| A/B Test Hypotheses | Table | Hypothesis × variant × success metric × priority, top 3–5 |

---

## Confidence & unverified claims

- **The field-cost curve (3 baseline / 4–6 → 10–25% / 7+ → 25–50%+)** is a widely used industry heuristic, echoed in sibling skills, but the precise percentages are not traceable to a single named study and vary by form type and audience. Treat it as a strong directional rule, not a measurement. *(medium confidence)*
- **"Every additional field reduces conversion ~10%"** (a figure that also appears in landing-page CRO material) is a rough per-field approximation and is not universal. *(low)*
- **44px touch targets** is a genuine platform convention (Apple HIG / WCAG 2.5.5 adjacent) and safe to specify. *(high)*
- **Validate on blur, not on submit** is well-supported practice for reducing abandonment. *(high)*
- **"Calendar embed can raise show rate"** for demo forms is plausible and commonly reported, but not something this file can source with data. *(low)*
- All impact estimates in an audit must be labeled as estimates. If the user has no field-level analytics, say so and make instrumentation the first recommendation rather than presenting impact numbers with false precision. *(high — this is a rule, not a claim)*
