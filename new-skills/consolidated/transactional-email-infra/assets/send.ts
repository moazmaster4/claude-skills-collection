// emails/lib/send.ts
//
// One typed entry point for all outbound transactional email.
//
// Design notes:
//   - Renders BOTH html and plain text from the same component. Plain text is
//     not optional: it is on the deliverability checklist and every provider
//     supports a text field.
//   - UTM tracking is applied to the HTML only (plain text links are the raw
//     URL; many text clients mangle query strings — keep them short).
//   - Provider is chosen by config, not by import. Resend is fully implemented
//     below; Postmark / SendGrid / SES fill in the same Provider contract
//     (see SKILL.md "Providers" — those adapters are NOT verified against
//     current SDK versions and must be checked against provider docs).

import { Resend } from "resend"
import { render } from "@react-email/render"
import { WelcomeEmail } from "../templates/welcome"
import { InvoiceEmail } from "../templates/invoice"
import { addTrackingParams } from "./tracking"

// ---------------------------------------------------------------------------
// 1. The email catalogue — one entry per template type.
//    `props` is derived from the component, so the catalogue can never drift
//    from the template signature.
// ---------------------------------------------------------------------------

export type EmailPayload =
  | { type: "welcome"; props: Parameters<typeof WelcomeEmail>[0] }
  | { type: "invoice"; props: Parameters<typeof InvoiceEmail>[0] }

type TemplateEntry = {
  component: (props: any) => JSX.Element
  subject: string
}

const TEMPLATES: Record<EmailPayload["type"], TemplateEntry> = {
  welcome: {
    component: WelcomeEmail,
    subject: "Welcome to MyApp — confirm your email",
  },
  invoice: {
    component: InvoiceEmail,
    subject: "Invoice from MyApp",
  },
}

// ---------------------------------------------------------------------------
// 2. Provider contract
// ---------------------------------------------------------------------------

export interface SendArgs {
  to: string
  from: string
  subject: string
  html: string
  text: string
  tags?: { name: string; value: string }[]
}

export type EmailProvider = "resend" | "postmark" | "sendgrid" | "ses"

const ACTIVE_PROVIDER = (process.env.EMAIL_PROVIDER ?? "resend") as EmailProvider

const resend = new Resend(process.env.RESEND_API_KEY!)

async function sendWithResend(args: SendArgs) {
  return resend.emails.send({
    from: args.from,
    to: args.to,
    subject: args.subject,
    html: args.html,
    text: args.text,
    tags: args.tags,
  })
}

// Stubs — same contract, provider-specific SDK calls. Verify the exact call
// shape against the provider's current SDK docs before use.
async function sendWithPostmark(_args: SendArgs) {
  throw new Error("Postmark adapter not implemented — see SKILL.md 'Providers'")
}
async function sendWithSendGrid(_args: SendArgs) {
  throw new Error("SendGrid adapter not implemented — see SKILL.md 'Providers'")
}
async function sendWithSES(_args: SendArgs) {
  throw new Error("AWS SES adapter not implemented — see SKILL.md 'Providers'")
}

const PROVIDERS: Record<EmailProvider, (args: SendArgs) => Promise<unknown>> = {
  resend: sendWithResend,
  postmark: sendWithPostmark,
  sendgrid: sendWithSendGrid,
  ses: sendWithSES,
}

// ---------------------------------------------------------------------------
// 3. The single send function
// ---------------------------------------------------------------------------

export async function sendEmail(to: string, payload: EmailPayload) {
  const template = TEMPLATES[payload.type]

  const element = template.component(payload.props)
  const html = render(element)
  const text = render(element, { plainText: true })
  const trackedHtml = addTrackingParams(html, { campaign: payload.type })

  const args: SendArgs = {
    from: "MyApp <hello@yourapp.com>",
    to,
    subject: template.subject,
    html: trackedHtml,
    text,
    tags: [{ name: "email-type", value: payload.type }],
  }

  return PROVIDERS[ACTIVE_PROVIDER](args)
}
