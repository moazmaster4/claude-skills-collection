---
name: payments-integration
description: "Production-grade Stripe / payments integration: subscriptions with trials and proration, one-time payments, usage-based metered billing, checkout sessions, idempotent webhook handlers, customer portal, invoicing, dunning, and feature gating. Use when adding subscription or payment billing to a web app, implementing plan upgrades/downgrades with proration, building usage- or seat-based billing, debugging webhook delivery failures or duplicate processing, migrating between billing models, or wiring up the Stripe CLI for local webhook testing."
version: "1.1.0"
metadata:
  family: payments-integration
  domain: engineering
  tier: powerful
  category: engineering-team
  provenance:
    - source: stripe-integration-expert
      contribution: entire body (subscription lifecycle, webhook idempotency, usage billing, portal, CLI testing, feature gating)
  languages: ["typescript", "javascript", "python"]
  frameworks: ["next.js-app-router", "express", "django"]
---

# Payments Integration (Stripe)

**Domain:** Payments / Billing Infrastructure
**Covers:** Next.js App Router, Express, and Django. Patterns are client-agnostic — the state machine, idempotency, and proration rules apply to any stack.

---

## When to use

Use this skill when the user is:

- Adding subscription billing to any web app ("set up Stripe subscriptions", "billing for my SaaS")
- Implementing plan upgrades/downgrades with proration ("charge the difference when a user upgrades")
- Building usage-based (metered) or seat-based billing
- Debugging webhook delivery failures, duplicate charges, or out-of-sync subscription state
- Migrating from one billing model to another (one-time → subscription, flat → metered)
- Setting up the Customer Portal, trials, dunning emails, or feature gating by plan

Do **not** use for PCI-scope card-form tokenization advice beyond Stripe-hosted UIs (Checkout / Elements) — this skill always pushes sensitive card handling to Stripe.

---

## Modes / frameworks

This skill is a single consolidated body (source: `stripe-integration-expert`). Its techniques are organized into five named modes. Pick the mode(s) the task needs; they compose.

### Mode 1 — Subscription lifecycle (source: stripe-integration-expert)
Create/upgrade/downgrade/cancel/pause subscriptions, trials, and conversion tracking. Default mode for SaaS billing.

### Mode 2 — One-time payments & invoicing (source: stripe-integration-expert)
`mode: "payment"` checkout sessions, `stripe.invoices.create`, PDF access. Use for lifetime deals, top-ups, and manually-invoiced customers.

### Mode 3 — Usage-based / metered billing (source: stripe-integration-expert)
`usage_type: "metered"` prices with `subscriptionItems.createUsageRecord`. Use when the billable unit is events, seats, or storage consumed.

### Mode 4 — Idempotent webhook ingestion (source: stripe-integration-expert)
Signature verification + event-dedup table + retry-safe error handling. **Every** mode depends on this — build it first.

### Mode 5 — Customer portal & self-serve (source: stripe-integration-expert)
`stripe.billingPortal.sessions.create` so users manage cards/cancel without your support queue.

---

## Subscription lifecycle state machine

```
FREE_TRIAL ──paid──► ACTIVE ──cancel──► CANCEL_PENDING ──period_end──► CANCELED
     │                  │                                                    │
     │               downgrade                                            reactivate
     │                  ▼                                                    │
     │             DOWNGRADING ──period_end──► ACTIVE (lower plan)           │
     │                                                                        │
     └──trial_end without payment──► PAST_DUE ──payment_failed 3x──► CANCELED
                                          │
                                     payment_success
                                          │
                                          ▼
                                        ACTIVE
```

### DB subscription status values
`trialing | active | past_due | canceled | cancel_pending | paused | unpaid`

Notes on values not drawn in the diagram:
- `unpaid` — Stripe sets this (instead of `canceled`) when `subscription_settings.default_behavior` is `cancel` vs `mark_as_unpaid`; check your Stripe billing settings before assuming retries end in `canceled`.
- `paused` — applied via `stripe.subscriptions.update({ pause_collection: {...} })`; only resume from your own UI or the portal.
- `cancel_pending` — your local projection of Stripe's `cancel_at_period_end: true` (Stripe still reports the live status as `active` until period end).

---

## Step-by-step procedure

1. **Client setup** — one shared Stripe instance, price IDs in env, never in code.
2. **Webhook ingestion** — build Mode 4 before anything else; all downstream sync depends on it.
3. **Checkout** — get-or-create the Stripe customer, create the session, redirect on `session.url`.
4. **Sync on events** — `checkout.session.completed`, `customer.subscription.*`, `invoice.*` write local DB state.
5. **Plan changes** — preview proration first, then apply immediate (upgrade) or deferred (downgrade).
6. **Entitlement** — gate features via the gating helper, with a `past_due` grace window.
7. **Test** — Stripe CLI forwarding + known test cards before touching live keys.

---

## Stripe client setup

```typescript
// lib/stripe.ts
import Stripe from "stripe"

// Pin to a specific API version and refresh it deliberately (e.g. each quarter).
// Unpinned installs break silently when the SDK's default version jumps.
export const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!, {
  apiVersion: "2024-04-10",
  typescript: true,
  appInfo: { name: "myapp", version: "1.0.0" },
})

// Price IDs by plan (always in env — different per test/live mode)
export const PLANS = {
  starter: {
    monthly: process.env.STRIPE_STARTER_MONTHLY_PRICE_ID!,
    yearly: process.env.STRIPE_STARTER_YEARLY_PRICE_ID!,
    features: ["5 projects", "10k events"],
  },
  pro: {
    monthly: process.env.STRIPE_PRO_MONTHLY_PRICE_ID!,
    yearly: process.env.STRIPE_PRO_YEARLY_PRICE_ID!,
    features: ["Unlimited projects", "1M events"],
  },
} as const
```

---

## Checkout session (Next.js App Router)

```typescript
// app/api/billing/checkout/route.ts
import { NextResponse } from "next/server"
import { stripe } from "@/lib/stripe"
import { getAuthUser } from "@/lib/auth"
import { db } from "@/lib/db"

export async function POST(req: Request) {
  const user = await getAuthUser()
  if (!user) return NextResponse.json({ error: "Unauthorized" }, { status: 401 })

  const { priceId, interval = "monthly" } = await req.json()

  // Get or create Stripe customer
  let stripeCustomerId = user.stripeCustomerId
  if (!stripeCustomerId) {
    const customer = await stripe.customers.create({
      email: user.email,
      name: user.name ?? user.email, // never a hardcoded placeholder — Stripe rejects nothing here, but dirty customer names break support and dunning
      metadata: { userId: user.id },
    })
    stripeCustomerId = customer.id
    await db.user.update({ where: { id: user.id }, data: { stripeCustomerId } })
  }

  const session = await stripe.checkout.sessions.create({
    customer: stripeCustomerId,
    mode: "subscription", // use "payment" for one-time charges (Mode 2)
    payment_method_types: ["card"],
    line_items: [{ price: priceId, quantity: 1 }],
    allow_promotion_codes: true,
    subscription_data: {
      trial_period_days: user.hasHadTrial ? undefined : 14,
      metadata: { userId: user.id },
    },
    success_url: `${process.env.NEXT_PUBLIC_APP_URL}/dashboard?session_id={CHECKOUT_SESSION_ID}`,
    cancel_url: `${process.env.NEXT_PUBLIC_APP_URL}/pricing`,
    metadata: { userId: user.id },
  })

  return NextResponse.json({ url: session.url })
}
```

> Fix vs source: the original passed `name: "username-undefined"` (a leftover placeholder that also broke the following line's comma). Use a real name or fall back to email.

---

## Subscription upgrade / downgrade

```typescript
// lib/billing.ts

// Upgrade: immediate, with proration invoiced now
export async function upgradeImmediately(subscriptionId: string, newPriceId: string) {
  const subscription = await stripe.subscriptions.retrieve(subscriptionId)
  const currentItem = subscription.items.data[0]

  return stripe.subscriptions.update(subscriptionId, {
    items: [{ id: currentItem.id, price: newPriceId }],
    proration_behavior: "always_invoice",
    billing_cycle_anchor: "unchanged",
  })
}

// Downgrade: scheduled at period end, no proration, no surprise charge
export async function downgradeAtPeriodEnd(subscriptionId: string, newPriceId: string) {
  const subscription = await stripe.subscriptions.retrieve(subscriptionId)
  const currentItem = subscription.items.data[0]

  return stripe.subscriptions.update(subscriptionId, {
    items: [{ id: currentItem.id, price: newPriceId }],
    proration_behavior: "none",
    billing_cycle_anchor: "unchanged",
  })
}

// Preview proration before confirming the upgrade
export async function previewProration(subscriptionId: string, newPriceId: string) {
  const subscription = await stripe.subscriptions.retrieve(subscriptionId)
  const prorationDate = Math.floor(Date.now() / 1000)

  const invoice = await stripe.invoices.retrieveUpcoming({
    customer: subscription.customer as string,
    subscription: subscriptionId,
    subscription_items: [{ id: subscription.items.data[0].id, price: newPriceId }],
    subscription_proration_date: prorationDate,
  })

  return {
    amountDue: invoice.amount_due,
    prorationDate,
    lineItems: invoice.lines.data,
  }
}
```

### Conflict resolution — immediate vs deferred plan change

The two change strategies give opposite advice on proration. Both are conditionally correct:

- **Use immediate + `always_invoice` when** the customer is upgrading (moving up a tier) — they want the better plan now and expect a prorated charge. Always preview with `previewProration` and show the amount before confirming.
- **Use deferred (period end) + `proration_behavior: "none"` when** the customer is downgrading, or when your refund policy does not issue mid-cycle credits. Downgrades should never produce a surprise immediate charge.
- Never mix: flipping `proration_behavior` on the same call depending on direction is how customers get double-charged or double-credited.

---

## Idempotent webhook handler (Next.js)

```typescript
// app/api/webhooks/stripe/route.ts
import { NextResponse } from "next/server"
import { headers } from "next/headers"
import { stripe } from "@/lib/stripe"
import { db } from "@/lib/db"
import Stripe from "stripe"

// Idempotency table. REQUIRES a unique constraint on the event id:
//   model StripeEvent { id String @id ...  @@unique([id]) }
// The unique constraint — not the pre-check — is what makes this correct under
// Stripe's retries, which can deliver the same event twice concurrently.
async function hasProcessedEvent(eventId: string): Promise<boolean> {
  const existing = await db.stripeEvent.findUnique({ where: { id: eventId } })
  return !!existing
}

async function markEventProcessed(eventId: string, type: string) {
  await db.stripeEvent.create({ data: { id: eventId, type, processedAt: new Date() } })
}

export async function POST(req: Request) {
  const body = await req.text()
  // Next.js 15+: headers() is async. Omitting the await yields a Promise, and
  // the signature read silently becomes "[object Promise]" → every webhook 400s.
  const signature = (await headers()).get("stripe-signature")!

  let event: Stripe.Event
  try {
    event = stripe.webhooks.constructEvent(body, signature, process.env.STRIPE_WEBHOOK_SECRET!)
  } catch (err) {
    console.error("Webhook signature verification failed:", err)
    return NextResponse.json({ error: "Invalid signature" }, { status: 400 })
  }

  // Fast path for redeliveries
  if (await hasProcessedEvent(event.id)) {
    return NextResponse.json({ received: true, skipped: true })
  }

  try {
    switch (event.type) {
      case "checkout.session.completed":
        await handleCheckoutCompleted(event.data.object as Stripe.Checkout.Session)
        break

      case "customer.subscription.created":
      case "customer.subscription.updated":
        await handleSubscriptionUpdated(event.data.object as Stripe.Subscription)
        break

      case "customer.subscription.deleted":
        await handleSubscriptionDeleted(event.data.object as Stripe.Subscription)
        break

      case "invoice.payment_succeeded":
        await handleInvoicePaymentSucceeded(event.data.object as Stripe.Invoice)
        break

      case "invoice.payment_failed":
        await handleInvoicePaymentFailed(event.data.object as Stripe.Invoice)
        break

      default:
        console.log(`Unhandled event type: ${event.type}`)
    }

    await markEventProcessed(event.id, event.type)
    return NextResponse.json({ received: true })
  } catch (err) {
    console.error(`Error processing webhook ${event.type}:`, err)
    // Return 500 so Stripe retries — do NOT mark as processed.
    // If the error was a duplicate-insert on the unique constraint, the event
    // was already handled by a concurrent delivery; answer 200 instead.
    if (err instanceof Error && err.message.includes("Unique constraint")) {
      return NextResponse.json({ received: true, skipped: true })
    }
    return NextResponse.json({ error: "Processing failed" }, { status: 500 })
  }
}

async function handleCheckoutCompleted(session: Stripe.Checkout.Session) {
  if (session.mode !== "subscription") return

  const userId = session.metadata?.userId
  if (!userId) throw new Error("No userId in checkout session metadata")

  // session.subscription is an id string unless expanded — retrieve the object.
  const subscription = await stripe.subscriptions.retrieve(session.subscription as string)

  await db.user.update({
    where: { id: userId },
    data: {
      stripeCustomerId: session.customer as string,
      stripeSubscriptionId: subscription.id,
      stripePriceId: subscription.items.data[0].price.id,
      stripeCurrentPeriodEnd: new Date(subscription.current_period_end * 1000),
      subscriptionStatus: subscription.status,
      hasHadTrial: true,
    },
  })
}

async function handleSubscriptionUpdated(subscription: Stripe.Subscription) {
  // Primary lookup is by subscription id; customer-id is the fallback for the
  // window where a new subscription has replaced an old one for the same customer.
  let user = await db.user.findUnique({ where: { stripeSubscriptionId: subscription.id } })
  if (!user) {
    user = await db.user.findUnique({ where: { stripeCustomerId: subscription.customer as string } })
    if (!user) throw new Error(`No user found for subscription ${subscription.id}`)
  }

  // NOTE: key the update on user.id, never on stripeSubscriptionId — in the
  // fallback branch that id may not yet be stored, and the update would no-op
  // or throw instead of linking the new subscription to the customer.
  await db.user.update({
    where: { id: user.id },
    data: {
      stripeCustomerId: subscription.customer as string,
      stripeSubscriptionId: subscription.id,
      stripePriceId: subscription.items.data[0].price.id,
      stripeCurrentPeriodEnd: new Date(subscription.current_period_end * 1000),
      subscriptionStatus: subscription.status,
      cancelAtPeriodEnd: subscription.cancel_at_period_end,
    },
  })
}

async function handleSubscriptionDeleted(subscription: Stripe.Subscription) {
  await db.user.update({
    where: { stripeSubscriptionId: subscription.id },
    data: {
      stripeSubscriptionId: null,
      stripePriceId: null,
      stripeCurrentPeriodEnd: null,
      subscriptionStatus: "canceled",
    },
  })
}

async function handleInvoicePaymentFailed(invoice: Stripe.Invoice) {
  if (!invoice.subscription) return
  const attemptCount = invoice.attempt_count

  await db.user.update({
    where: { stripeSubscriptionId: invoice.subscription as string },
    data: { subscriptionStatus: "past_due" },
  })

  // Threshold should match your Stripe retry schedule (default max is 4 attempts);
  // make DUNING_FINAL_ATTEMPT env-configurable rather than hardcoding 3.
  const finalAttempt = Number(process.env.DUNING_FINAL_ATTEMPT ?? 3)
  if (attemptCount >= finalAttempt) {
    await sendDunningEmail(invoice.customer_email!, "final")
  } else {
    await sendDunningEmail(invoice.customer_email!, "retry")
  }
}

async function handleInvoicePaymentSucceeded(invoice: Stripe.Invoice) {
  if (!invoice.subscription) return

  await db.user.update({
    where: { stripeSubscriptionId: invoice.subscription as string },
    data: {
      subscriptionStatus: "active",
      stripeCurrentPeriodEnd: new Date(invoice.period_end * 1000),
    },
  })
}
```

### Conflict resolution — trust the event object vs re-fetch from the API

The source warns "always re-fetch from Stripe API, never trust event data alone" while its `handleSubscriptionUpdated` writes straight from the event object. Resolve as follows:

- **Re-fetch when the event object is id-only or incomplete.** `checkout.session.completed` carries `session.subscription` as a bare id → you must retrieve it.
- **Use the event object directly when it is the full resource.** For `customer.subscription.created/updated/deleted` and `invoice.*`, the event object *is* the authoritative resource snapshot; an extra retrieve on every event doubles your webhook latency and API quota for no gain.
- **Re-fetch anyway under rapid successive updates** (a customer changing plans twice in a minute can produce out-of-order delivery). Detect via a stored `stripeCurrentPeriodEnd`/`updatedAt` newer than the event's `current_period_end`, and skip the stale write.
- **Webhook delivery order is never guaranteed**, so never derive sequence-dependent state (e.g. "first trial conversion") from event arrival order — derive it from DB state and Stripe's `created` timestamps.

### Other webhook rules
- Return 500 (not 200) on handler failure so Stripe retries; never mark an unprocessed event as processed.
- Use a unique constraint on the event id as the real idempotency guarantee — a check-then-act race lets two concurrent deliveries through.
- Log `event.id` + `type` on every failure; it is the only way to replay a specific event later.

---

## Same pattern in Express and Django

The state machine and idempotency rules are identical; only raw-body handling differs.

**Express** — raw body must be captured before JSON parsing:

```javascript
// Stripe needs the exact request body to verify the signature.
app.post("/api/webhooks/stripe",
  express.json({ verify: (req, _res, buf) => { req.rawBody = buf.toString() } }),
  async (req, res) => {
    const sig = req.headers["stripe-signature"]
    let event
    try {
      event = stripe.webhooks.constructEvent(req.rawBody, sig, process.env.STRIPE_WEBHOOK_SECRET)
    } catch (err) {
      return res.status(400).send(`Invalid signature: ${err.message}`)
    }
    // same dedup + switch as above, then:
    res.json({ received: true })
  }
)
```

**Django** — `request.body` is already raw; disable CSRF:

```python
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, HttpResponse
import stripe

@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig = request.headers.get("stripe-signature", "")
    try:
        event = stripe.Webhook.construct_event(payload, sig, settings.STRIPE_WEBHOOK_SECRET)
    except (ValueError, stripe.error.SignatureVerificationError):
        return HttpResponse(status=400)

    if StripeEvent.objects.filter(id=event["id"]).exists():
        return JsonResponse({"received": True, "skipped": True})

    # dispatch on event["type"], record the event, return 200
    return JsonResponse({"received": True})
```

---

## Usage-based billing (Mode 3)

```typescript
// Report usage for metered subscriptions
export async function reportUsage(subscriptionItemId: string, quantity: number) {
  await stripe.subscriptionItems.createUsageRecord(subscriptionItemId, {
    quantity,
    timestamp: Math.floor(Date.now() / 1000),
    action: "increment",
  })
}

// Example: report API calls in middleware
export async function trackApiCall(userId: string) {
  const user = await db.user.findUnique({ where: { id: userId } })
  if (user?.stripeSubscriptionId) {
    const subscription = await stripe.subscriptions.retrieve(user.stripeSubscriptionId)
    const meteredItem = subscription.items.data.find(
      (item) => item.price.recurring?.usage_type === "metered"
    )
    if (meteredItem) {
      await reportUsage(meteredItem.id, 1)
    }
  }
}
```

> Cost warning (not in the original): `trackApiCall` does a DB read + a Stripe `retrieve` + a `createUsageRecord` **per call**. That is one Stripe API call per metered event — at high volume you will hit rate limits and add latency to every request. Queue and batch usage records (a periodic flush with summed quantities) for anything beyond low traffic.

---

## Customer portal (Mode 5)

```typescript
// app/api/billing/portal/route.ts
import { NextResponse } from "next/server"
import { stripe } from "@/lib/stripe"
import { getAuthUser } from "@/lib/auth"

export async function POST() {
  const user = await getAuthUser()
  if (!user?.stripeCustomerId) {
    return NextResponse.json({ error: "No billing account" }, { status: 400 })
  }

  const portalSession = await stripe.billingPortal.sessions.create({
    customer: user.stripeCustomerId,
    return_url: `${process.env.NEXT_PUBLIC_APP_URL}/settings/billing`,
  })

  return NextResponse.json({ url: portalSession.url })
}
```

Prerequisite: enable and configure the portal once in the Stripe Dashboard under **Billing → Customer portal settings**, or session creation fails.

---

## Feature gating helper

```typescript
// lib/subscription.ts
export function isSubscriptionActive(user: {
  subscriptionStatus: string | null
  stripeCurrentPeriodEnd: Date | null
}) {
  if (!user.subscriptionStatus) return false
  if (user.subscriptionStatus === "active" || user.subscriptionStatus === "trialing") return true
  // Grace period: past_due but the paid-through date hasn't passed
  if (user.subscriptionStatus === "past_due" && user.stripeCurrentPeriodEnd) {
    return user.stripeCurrentPeriodEnd > new Date()
  }
  return false
}

// Middleware usage
export async function requireActiveSubscription() {
  const user = await getAuthUser()
  if (!isSubscriptionActive(user)) {
    redirect("/billing?reason=subscription_required")
  }
}
```

Entitlement decisions belong on your server using this helper (or a cached projection of it) — do not gate client-side off Stripe status fetched in the browser.

---

## Testing with Stripe CLI

The CLI commands are also provided as a runnable script: [`stripe-cli-testing.sh`](./stripe-cli-testing.sh).

```bash
# Install Stripe CLI
brew install stripe/stripe-cli/stripe

# Login
stripe login

# Forward webhooks to local dev.
# IMPORTANT: this command prints a whsec_... secret — that is your local
# STRIPE_WEBHOOK_SECRET for dev, not the dashboard one. Set it in .env.local.
stripe listen --forward-to localhost:3000/api/webhooks/stripe

# Trigger specific events for testing
stripe trigger checkout.session.completed
stripe trigger customer.subscription.updated
stripe trigger invoice.payment_failed

# Test with a specific customer
stripe trigger customer.subscription.updated \
  --override subscription:customer=cus_xxx

# View recent events
stripe events list --limit 10
```

### Test cards (verified against Stripe's testing docs)

| Card | Result |
|---|---|
| `4242 4242 4242 4242` | Success |
| `4000 0025 0000 3155` | Requires authentication (3DS) for off-session payments |
| `4000 0000 0000 9995` | Decline — **insufficient funds** (`card_declined` / `insufficient_funds`) |
| `4000 0000 0000 0002` | Decline — **generic decline** (`card_declined` / `generic_decline`) |
| `4000 0000 0000 3220` | 3D Secure required, succeeds after authentication |

> Fix vs source: the original listed `4000 0000 0000 9995` for **both** "Decline" and "Insufficient funds" — a copy-paste error. Generic decline is `4000 0000 0000 0002`; `9995` is the insufficient-funds card. Confirmed against Stripe's testing documentation.

---

## Common pitfalls

- **Webhook delivery order not guaranteed** — never derive sequence-dependent state from arrival order; compare timestamps and stored state.
- **Double-processing webhooks** — Stripe retries on 500; the unique constraint on event id, not a pre-check, is the guarantee.
- **Trial conversion tracking** — store `hasHadTrial: true` on first checkout to prevent trial abuse across re-signups.
- **Proration surprises** — always preview proration before an upgrade and show the amount before the user confirms.
- **Customer portal not configured** — must be enabled in the Stripe dashboard under Billing → Customer portal settings.
- **Missing metadata on checkout** — always pass `userId` in `metadata`; without it the subscription cannot be linked to a user.
- **Forgetting `await headers()`** on Next.js 15+ — turns every webhook into a 400 signature failure.
- **One Stripe API call per metered event** — batch usage reporting before you hit rate limits.
- **Hardcoded customer names** (`"username-undefined"`) — pollute customer records and break dunning emails.

---

## Output format

When producing work from this skill, output:

1. **A short integration plan** naming the mode(s) in use and the events the handler will own.
2. **Copy-ready code files** with their paths as comments (`// app/api/...`), ready to drop in.
3. **A `.env` checklist** of every `STRIPE_*` / `NEXT_PUBLIC_APP_URL` variable the code reads.
4. **A test card table** for the scenarios the change affects, plus the `stripe trigger ...` commands that exercise them.
5. **A rollout note**: whether the change is safe against live keys, and what to watch in the Stripe Dashboard event log after deploy.

---

## Confidence & unverified claims

- **High confidence:** webhook idempotency design (unique constraint + 500-on-failure), proration decision rule, test card numbers (verified against Stripe docs), Next.js/Express/Django webhook signatures, feature-gating grace window. These are standard, widely validated Stripe patterns.
- **Medium confidence:** the exact API version string `"2024-04-10"` — it is a valid pinned version but is now dated; pin deliberately to a current version rather than trusting this string. `proration_behavior` and `invoices.retrieveUpcoming` parameter shapes are correct as of the pinned version but should be re-checked when you bump it.
- **Low / unverified:** the DB schema shape (`db.user`, `db.stripeEvent`, the `hasHadTrial` / `cancelAtPeriodEnd` field names) is illustrative Prisma-style pseudocode, not a real schema from the user's project — adapt to their actual models and migration setup before generating a migration. The `sendDunningEmail` function is referenced but not defined; the user must supply it (or replace with their notification service). The dunning threshold of 3 attempts is a default, not Stripe's retry schedule — confirm against the project's configured retry settings.
- **Not claimed:** anything about Stripe's current pricing, regional payment methods, or tax handling (Stripe Tax) — out of scope, unverified, and not covered by the source.
