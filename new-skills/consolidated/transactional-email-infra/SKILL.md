---
name: transactional-email-infra
description: >
  Build, preview, and ship production transactional email infrastructure: React Email templates
  (welcome, verification, password reset, invoice, notification, digest), a single typed send()
  function across Resend / Postmark / SendGrid / AWS SES, local preview server with hot reload,
  i18n with compile-time-checked translation keys, dark mode, deliverability and spam-score
  optimization, and UTM open/click tracking. Invoke when: setting up transactional email for a
  new product, migrating off a legacy ESP, adding a new email type, debugging deliverability or
  emails landing in spam, wiring email analytics, or internationalizing email templates.
version: 2.0.0
metadata:
  family: transactional-email-infra
  domain: engineering
  tier: powerful
  category: engineering-team
  consolidated_from:
    - email-template-builder
  languages: [tsx, ts]
  frameworks: [react-email, mjml]
  providers: [resend, postmark, sendgrid, ses]
---

# Transactional Email Infrastructure

Build complete transactional email systems: React Email templates, provider integration, preview
server, i18n, dark mode, spam-score optimization, and analytics tracking.

**Self-contained.** All code this skill uses lives in `assets/` next to this file. Nothing is
referenced from the original member skill directories.

---

## When to Use

- Setting up transactional email for a new product
- Migrating from a legacy email system or ESP
- Adding a new email type (invoice, digest, notification, verification, password reset)
- Debugging email deliverability — emails landing in spam, low open rates
- Implementing i18n / localization for email templates
- Wiring open/click analytics onto existing email links

**Do not use for** bulk marketing campaigns or newsletter sends — that is a different deliverability
regime (see the "Transactional vs marketing" rule below).

---

## Modes

### Mode A — React Email (primary)

Default for any TypeScript/React codebase. Components compile to HTML with styles inlined
automatically, so you write React, not table markup.

- Layout: [`assets/email-layout.tsx`](assets/email-layout.tsx)
- Templates: [`assets/welcome.tsx`](assets/welcome.tsx), [`assets/invoice.tsx`](assets/invoice.tsx)
- Send: [`assets/send.ts`](assets/send.ts)
- Tracking: [`assets/tracking.ts`](assets/tracking.ts)
- i18n: [`assets/i18n/`](assets/i18n/)
- Scripts: [`assets/package-scripts.json`](assets/package-scripts.json)

### Mode B — MJML (compatibility fallback)

Use when the target audience is dominated by aggressive email clients (older Outlook, legacy
enterprise mail) or when the team is not on React. MJML compiles to battle-tested table HTML.

This mode is credited to the source member's capability list, but the source member shipped **no
MJML code** — only the React Email implementation. So no MJML templates are bundled here and none
are invented. Decision rule:

- **React Email when** the app is already React/TypeScript and you want typed props and hot-reload
  previews.
- **MJML when** non-React stack, or when a specific client renders React Email output incorrectly
  after testing in real clients.

If Mode B is needed, add MJML templates under `emails/mjml/` and export them via the same
`sendEmail()` contract in [`assets/send.ts`](assets/send.ts) — the send layer is markup-agnostic.

### Providers

`sendEmail()` takes a provider from `EMAIL_PROVIDER` env (`resend` default). Only the **Resend**
adapter is implemented in full. Postmark, SendGrid, and AWS SES are present as typed stubs that
throw — fill in the SDK call for your provider, then flip the env var. Do not ship a provider
adapter without verifying its SDK call shape against current provider docs (see Confidence).

---

## Conflict Resolutions

Four contradictions were found inside the source member. Each resolution is a decision rule.

### 1. Plain text: claimed but never sent — RESOLVED, keep the claim

The checklist says "Plain text version included alongside HTML", but the source `sendEmail()`
sent only `html`. That is a live bug, not a stylistic choice: some spam filters and all
text-only clients penalize HTML-only mail, and every provider in scope accepts a `text` field.

**Rule:** always send both, rendered from the same component. Implemented in
[`assets/send.ts`](assets/send.ts) via `render(element)` and
`render(element, { plainText: true })`. Never send a template without populating `text`.

### 2. Dark mode in `<Head>` vs "clients strip `<Head>` styles" — conditionally true

Both statements are correct and coexist. Most clients inline or strip `<style>` in `<head>`, but
the dark-mode block still works in the clients that do support `prefers-color-scheme` (Apple Mail,
some Gmail web paths) — it is **progressive enhancement**, not a guarantee.

**Rule:** keep the dark-mode `<style>` block, always with `!important` (it must beat React Email's
inlined styles), and treat dark mode as best-effort. Never rely on it for legibility — the light
mode must be fully readable on its own. If a client shows light mode, that is expected behavior,
not a defect.

### 3. "Add UTM to all links" vs compliance links — RESOLVED, exclude functional links

The source tracking function appended `utm_*` to **every** `href`, including Unsubscribe and
Privacy Policy. That is wrong twice over: it can break token-based unsubscribe flows (ESP merge
tokens end up with query params where they do not belong) and it corrupts compliance reporting.

**Rule:** skip unsubscribe, privacy, and preferences links, skip any already-tracked URL
(idempotency), and skip ESP merge placeholders (`{{...}}`) — which the http-anchored regex
excludes by construction. Implemented and commented in [`assets/tracking.ts`](assets/tracking.ts).

### 4. Money units — RESOLVED, documented

The invoice template divides every amount by 100, silently assuming **minor units** (cents). That
assumption was unstated in the source and is a 100x-displayed-amount bug waiting to happen.

**Rule:** all monetary values in the email contract are minor units, divided by 100 at render.
Now documented in the `InvoiceEmailProps` and `InvoiceItem` JSDoc in
[`assets/invoice.tsx`](assets/invoice.tsx). If your system stores major units, remove the
division — do not mix the two.

---

## Step-by-Step Procedure

1. **Scaffold the directory tree** exactly as below. Keeping this layout means the preview server
   and every import path work without configuration.

   ```
   emails/
   ├── components/
   │   ├── layout/
   │   │   ├── email-layout.tsx
   │   │   └── email-button.tsx
   │   └── partials/
   │       ├── header.tsx
   │       └── footer.tsx
   ├── templates/
   │   ├── welcome.tsx
   │   ├── verify-email.tsx
   │   ├── password-reset.tsx
   │   ├── invoice.tsx
   │   ├── notification.tsx
   │   └── weekly-digest.tsx
   ├── lib/
   │   ├── send.ts
   │   ├── tracking.ts
   │   └── providers/
   │       ├── resend.ts
   │       ├── postmark.ts
   │       └── ses.ts
   ├── i18n/
   │   ├── index.ts
   │   ├── en.ts
   │   └── de.ts
   └── preview/
       └── server.ts
   ```

2. **Install dependencies.** `npm i react-email @react-email/components @react-email/render`, plus
   the provider SDK (`resend`).

3. **Add preview scripts** from [`assets/package-scripts.json`](assets/package-scripts.json). Run
   `npm run email:dev` and confirm every template renders at `http://localhost:3001`.

4. **Copy in the layout** ([`assets/email-layout.tsx`](assets/email-layout.tsx)). Swap the logo URL,
   footer address, and brand colors before anything else.

5. **Write the template** as a component wrapping `<EmailLayout preview={...}>`. Keep exactly one
   CTA per email.

6. **Register the template** in the `TEMPLATES` map and the `EmailPayload` union in
   [`assets/send.ts`](assets/send.ts). Both must be updated together — the payload type is derived
   from the component props, so a mismatch fails to compile.

7. **Localize** by moving copy into [`assets/i18n/en.ts`](assets/i18n/en.ts) and mirroring in
   `de.ts`. The `Dictionary` type makes a missing key in any locale a compile error.

8. **Verify deliverability** against the checklist below before the first real send. Mail-Tester
   is the gate: do not send to production users below 9/10.

9. **Send through `sendEmail()` only.** Never call a provider SDK directly from application code —
   that bypasses tracking, tags, and the plain-text requirement.

---

## Deliverability Checklist

Run before first production send. Items 1–4 are infrastructure and block everything below them.

- [ ] Sender domain has **SPF, DKIM, and DMARC** records configured
- [ ] From address uses your **own domain** (never gmail.com/hotmail.com)
- [ ] **Transactional and marketing send on separate domains or IPs** — shared reputation means a
      bad blast takes your password resets down with it
- [ ] HTML **validates** — no broken tags
- [ ] Subject under ~50 characters, no ALL CAPS, no "FREE!!!"
- [ ] No red-flag words in subject: "guarantee", "no risk", "limited time offer"
- [ ] Text-to-image ratio at least ~60% text
- [ ] **Plain text version included** alongside HTML (non-negotiable — see conflict #1)
- [ ] Unsubscribe link in every marketing email (CAN-SPAM, GDPR)
- [ ] **No URL shorteners** — full branded links only
- [ ] **Single CTA** per email
- [ ] Alt text on every image
- [ ] Max container width **600px**
- [ ] Test with **Mail-Tester.com** — target 9+/10

---

## Common Pitfalls

- **Inline styles required** — most clients strip `<head>` styles; React Email inlines them for
  you, so write inline `style={...}` objects and let the tool handle it.
- **Max width 600px** — wider breaks on Gmail mobile.
- **No flexbox/grid** — use `<Row>` and `<Column>` from `@react-email/components`, never CSS grid.
- **Dark mode needs `!important`** — see conflict #2.
- **Missing plain text** — see conflict #1.
- **Transactional vs marketing on separate sending domains/IPs** — protects deliverability.

---

## Output Format

When implementing with this skill, produce in order:

1. The `emails/` directory tree from the procedure above.
2. One component per email type, each wrapping `EmailLayout`, with typed props.
3. An updated `TEMPLATES` map and `EmailPayload` union in `send.ts`.
4. The completed deliverability checklist (as a markdown task list in the PR), with the
   Mail-Tester score attached.
5. A preview-server URL or screenshot proving every template renders.

---

## Confidence & Unverified Claims

**High confidence**
- React Email component patterns, layout, and the 600px/inline-styles/Row-Column constraints —
  long-established email-client constraints, validated by the source member.
- The four conflict resolutions — each is a code-level contradiction in the source, resolved in
  favor of the version that is internally consistent and deliverability-correct.
- The directory layout and preview scripts — the `email dev --dir <dir> --port <port>` CLI shape
  was verified (flags `-d/--dir`, `-p/--port`, defaults `./emails` and port 3000). Option names
  vary slightly across react-email 2.x/3.x minor versions; run `npx react-email dev --help` if a
  flag is rejected.

**Medium confidence**
- `render(element, { plainText: true })` as the plain-text API — correct for `@react-email/render`,
  but confirm against the installed version if the option is not accepted.
- i18n typed-dictionary pattern — sound TypeScript, but the source member's i18n files contained
  malformed arrow functions; the versions in `assets/i18n/` are repaired, not copied verbatim.

**Low confidence / not verified**
- **Non-Resend provider adapters.** The source member advertised Postmark, SendGrid, and AWS SES
  support but shipped no adapter code for them. The stubs in `send.ts` are contracts, not
  implementations. Verify each SDK's current call shape before use.
- **MJML mode.** Claimed by the source member's capability list with zero accompanying code. No
  MJML output is bundled or invented here; treat the mode as a decision rule until real MJML
  templates are written and tested in actual clients.
- **Deliverability heuristics** (60% text ratio, 50-character subjects, 9/10 Mail-Tester target)
  are practitioner rules of thumb, not hard thresholds. They are useful gates, not laws — a 10/10
  score does not guarantee inbox placement and a lower score does not guarantee the spam folder.

---

## Provenance

Consolidated from a single member skill, `email-template-builder` (Engineering Team / Transactional
Email domain). No other members in this family. All bundled code is derived from that member's
listings, with the defects documented under Conflict Resolutions repaired: malformed TypeScript
type annotations (`name: "string"` → `name: string`), broken i18n arrow functions, the missing
plain-text render, and the over-broad UTM replacement. Nothing under `/root/.claude/skills` was
modified.
