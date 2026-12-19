---
name: app-scaffolding
description: "Scaffolds complete, production-ready SaaS and web application boilerplate — authentication, database schemas, billing/subscriptions, API routes, dashboards, Docker and env config. Use when the user wants to create a new SaaS app, start a subscription-based web project, scaffold a Next.js application, bootstrap a project from a config file, or mentions terms like starter template, boilerplate, new project, wire up auth and payments, or multi-tenant setup. Supports an opinionated Next.js + Drizzle + Stripe full-stack mode and a polyglot Next.js/Express/FastAPI skeleton mode."
version: 2.0.0
license: MIT
metadata:
  category: engineering
  domain: full-stack development / project bootstrapping
  merged_from:
    - saas-scaffolder
  original_tier: powerful
  updated: 2026-09-17
---

# App Scaffolding — SaaS & Web Project Boilerplate Generator

Generates a complete, runnable project skeleton for a new SaaS or web app: auth,
database schema, billing, protected dashboard, marketing pages, API routes, env
templates, Docker config. Two deliberately different generation modes cover the
"opinionated full SaaS starter" and the "lightweight polyglot skeleton" jobs.

## When to Use

- "Scaffold a new SaaS app", "create a starter template", "bootstrap a new project"
- "Wire up auth and payments", "add Stripe subscriptions to my app"
- "Generate boilerplate for a Next.js / Express / FastAPI app"
- "Set up multi-tenant architecture" / "add organizations and teams"
- Starting from scratch and wanting a validated phase-by-phase checklist rather
  than improvising project structure

## When NOT to Use

- Adding a feature to an existing project that already has structure and conventions —
  follow the existing conventions instead.
- Greenfield but non-SaaS (pure static site, CLI tool, library) — only the polyglot
  skeleton mode applies; the SaaS phases do not.
- The user has already chosen a conflicting stack and asks for architecture advice
  rather than file generation.

## Input Format

Ask for (or infer) this spec before generating. Any field left blank falls back to
the **default** column.

```
Product: [name]
Description: [1-3 sentences]
Stack: nextjs(default) | express | fastapi
Auth: nextauth(default) | clerk | supabase | jwt
Database: neondb(default) | supabase | planetscale | postgresql | mysql | mongodb
Payments: stripe(default) | lemonsqueezy | none
Tenancy: single(default) | multi-tenant
Features: [comma-separated list, e.g. email, storage, redis]
```

---

## Modes

The source skill contained two generation paths that were never connected to each
other. Both are kept because they solve genuinely different jobs.

### Mode A — Opinionated Next.js SaaS Scaffold (default)

*Source: `saas-scaffolder` main body.*

Full-stack, batteries-included Next.js App Router starter with auth, Drizzle ORM,
Stripe billing, protected dashboard, marketing pages. Use when the user wants "a
SaaS app" with no stack preference, or explicitly names Next.js + auth + payments.
Follows the 5-phase checklist below. Produces the file tree in "Output Format".

### Mode B — Polyglot Skeleton Bootstrapper

*Source: `saas-scaffolder/scripts/project_bootstrapper.py`.*

Deterministic file generator driven by a JSON config; emits a minimal runnable
skeleton for **nextjs**, **express**, or **fastapi** plus README, `.env.example`,
`.gitignore`, `Dockerfile`, and `docker-compose.yml` (with Postgres/Mongo/Redis
services). No auth, no billing, no UI — just structure and dev tooling.

Use Mode B when: the user names a non-Next.js stack; they want a bare skeleton
without a billing system; they want reproducible scaffolding from a committed
config file; or they explicitly ask for Docker/env/CI boilerplate only.

```bash
python3 scripts/project_bootstrapper.py config.json --output-dir ./my-project
python3 scripts/project_bootstrapper.py config.json --format json --dry-run
```

```json
{
  "name": "my-saas",
  "description": "One-line product description.",
  "stack": "fastapi",
  "database": "postgresql",
  "auth": "jwt",
  "features": { "email": true, "storage": true, "redis": true }
}
```

### Mode C — Multi-Tenant Extension Layer

*Source: `references/saas-architecture-patterns.md` + `references/architecture-patterns.md`.*

Applies on top of Mode A when B2B/organizational tenancy is required. Adds
`tenants`, `memberships`, `plans`, `subscriptions`, `invoices`, `events_audit`
entities and tenant-scoped query guards. See "Multi-Tenancy Decision Rule" below.

---

## Conflict Resolutions (decision rules)

### 1. Next.js-only vs polyglot

The source body is Next.js-exclusive while its own bundled script and its own
tech-stack reference support Express/FastAPI/Remix/SvelteKit/Go. Both are
conditionally true.

**Rule:** Use Mode A (Next.js) when the user says "SaaS app" with no stack
preference, wants SEO/marketing pages, or asks for auth+payments wiring. Use Mode
B when they name Express/FastAPI or want a bare skeleton. If they ask for
Remix/SvelteKit/Go, do **not** invent a Mode A equivalent — use the decision
criteria in `references/tech-stack-comparison.md` to advise, then scaffold with
Mode B conventions adapted by hand. **Confidence: high** (both paths exist as
artifacts in the source).

### 2. Auth.js v5 vs NextAuth v4 API

The source's code samples use the v4 API (`getServerSession(authOptions)`,
`authOptions` export, `withAuth` middleware) while describing the skill as
"Next.js 14+ production-ready". As of 2026, Auth.js v5 is the current line and
v4's `getServerSession` is legacy.

**Rule:** Generate the **v5 form** shown under "Key Component Patterns" as the
default. Fall back to the v4 form only when the project is already pinned to
`next-auth@4` — say so explicitly in the generated code comment. **Confidence:
medium-high** (v5's `auth()`/`handlers`/`signIn` rewrite is confirmed; the
latest 2026 minor/major version numbers are not — do not state a specific
current version number in generated files, use `^15` or `latest` ranges).

### 3. Session schema vs session callback

The source's `session` callback reads `user.subscriptionStatus` but its `users`
table defines no such column — the code would not compile or would always yield
`undefined`. Also, Phase 2 requires `sessions` and `verification_tokens` tables
(the Drizzle adapter needs them) but the sample schema omits them.

**Rule:** The schema under "Key Component Patterns" is the **corrected** version:
it adds `subscriptionStatus`, plus `sessions` and `verification_tokens`. Always
emit all four tables. **Confidence: high** (this is an internal inconsistency in
the source, fixed by construction).

### 4. Single-tenant vs multi-tenant schema

The Mode A schema has no `tenant_id`; the architecture references prescribe a
tenant/membership model as the SaaS default.

**Rule:** Default to single-tenant (simpler schema, faster to market). Add the
tenant layer when the user says **team, organization, workspace, company,
multi-tenant, B2B, enterprise, or per-seat**. See the tenancy matrix below.
**Confidence: high.**

### 5. Auth provider: nextauth vs clerk vs supabase

The input spec lists them as co-equal, but only NextAuth has concrete code in
this skill.

**Rule:** NextAuth/Auth.js is the default with full copy-paste support. Clerk and
Supabase are supported variants — when chosen, still generate the same schema and
Stripe layer, but replace `lib/auth.ts` with the provider's own session accessor
and keep the entitlement-gating boundary in `lib/entitlements.ts` so the rest of
the scaffold does not change. **Confidence: medium** (variant code is not
included in the source; you must adapt, and should say so to the user).

### 6. Payments: stripe vs lemonsqueezy vs none

**Rule:** Stripe default (full webhook + portal code provided). LemonSqueezy:
swap provider client and webhook event names; the lifecycle, idempotency, and
entitlement layer stay identical. `none`: skip Phase 4 and drop `subscription*`
columns. **Confidence: medium** (LemonSqueezy mapping is by analogy, not from
source material).

### Multi-Tenancy Decision Rule

| Factor | Shared DB, shared schema | Schema-per-tenant | DB-per-tenant |
|---|---|---|---|
| Cost | Low | Medium | High |
| Isolation | Low | Medium | High |
| Tenant count | 10,000+ | 100–1,000 | 10–100 |
| Compliance | Basic | Moderate | Full |
| Complexity | Low | Medium | High |

**Default for a new scaffold: shared DB + `tenant_id`** with tenant filters
enforced in every query and audit logs carrying tenant context. Move up a column
only for regulated industries or when the customer is paying for isolation.

---

## Step-by-Step Procedure (Mode A)

Complete phases in order. **Validate at the end of each phase before
proceeding** — do not batch all five and debug at the end.

### Phase 1 — Foundation
1. Next.js initialized with TypeScript and App Router.
2. Tailwind CSS configured with custom theme tokens.
3. shadcn/ui installed and configured.
4. ESLint + Prettier configured.
5. `.env.example` created with all required variables.

**Validate:** `npm run build` — no TypeScript or lint errors.
**On failure:** check `tsconfig.json` path aliases and that all shadcn/ui peer
dependencies are installed.

### Phase 2 — Database
6. Drizzle ORM installed and configured (`drizzle.config.ts`).
7. Schema written: `users`, `accounts`, `sessions`, `verification_tokens`
   (+ tenant entities if Mode C).
8. Initial migration generated and applied.
9. DB client singleton exported from `lib/db.ts`.
10. DB connection tested locally.

**Validate:** run `db.select().from(users)` — returns an empty array without throwing.
**On failure:** verify `DATABASE_URL` includes `?sslmode=require` for Neon/Supabase;
confirm the migration applied via `drizzle-kit push` (dev) or `drizzle-kit migrate`
(prod).

### Phase 3 — Authentication
11. Auth provider installed (Auth.js v5 default; Clerk/Supabase if specified).
12. OAuth provider configured (Google and/or GitHub).
13. Auth route handler created from the exported `handlers`.
14. Session callback adds user ID and subscription status.
15. Middleware protects dashboard routes.
16. Login and register pages built with error states.

**Validate:** sign in via OAuth; confirm the session user carries `id` and
`subscriptionStatus`. Hit `/dashboard` unauthenticated — expect redirect to
`/login`.
**On failure:** ensure `AUTH_SECRET`/`NEXTAUTH_SECRET` is set and consistent across
deployments; add a `next-auth.d.ts` module augmentation if TypeScript rejects the
extended session shape.

### Phase 4 — Payments
17. Stripe client initialized with TypeScript types.
18. Checkout session route created.
19. Customer portal route created.
20. Stripe webhook handler with signature verification.
21. Webhook updates subscription status idempotently.

**Validate:** complete a Stripe test checkout with card `4242 4242 4242 4242`;
confirm `stripeSubscriptionId` is written. Replay the
`checkout.session.completed` event and confirm no duplicate DB writes.
**On failure:** run `stripe listen --forward-to localhost:3000/api/webhooks/stripe`
locally — never hardcode a raw webhook secret; verify `STRIPE_WEBHOOK_SECRET`
matches the listener output.

### Phase 5 — UI
22. Landing page with hero, features, pricing sections.
23. Dashboard layout with sidebar and responsive header.
24. Billing page showing current plan and upgrade options.
25. Settings page with profile update form and success states.

**Validate:** final `npm run build`; navigate every route manually and confirm no
broken layouts, missing session data, or hydration errors.

---

## Key Component Patterns

Corrected and updated from the source (v5 Auth.js API, complete schema).

### Auth Config (Auth.js v5) — `auth.ts`

```typescript
import NextAuth from "next-auth"
import Google from "next-auth/providers/google"
import { DrizzleAdapter } from "@auth/drizzle-adapter"
import { db } from "@/lib/db"

export const { handlers, auth, signIn, signOut } = NextAuth({
  adapter: DrizzleAdapter(db),
  providers: [
    Google({
      clientId: process.env.GOOGLE_CLIENT_ID!,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET!,
    }),
  ],
  callbacks: {
    session: async ({ session, user }) => ({
      ...session,
      user: {
        ...session.user,
        id: user.id,
        subscriptionStatus: (user as { subscriptionStatus?: string }).subscriptionStatus,
      },
    }),
  },
  pages: { signIn: "/login" },
})
```

### Route Handler — `app/api/auth/[...nextauth]/route.ts`

```typescript
export { GET, POST } from "@/auth"
```

> If the project is pinned to `next-auth@4`, use the v4 form instead: export
> `authOptions` from `lib/auth.ts`, `export default NextAuth(authOptions)` in the
> route, and read sessions with `getServerSession(authOptions)`. State the pin in
> a code comment.

### Database Schema (Drizzle + Postgres) — `db/schema.ts`

```typescript
import { pgTable, text, timestamp, integer } from "drizzle-orm/pg-core"

export const users = pgTable("users", {
  id: text("id").primaryKey().$defaultFn(() => crypto.randomUUID()),
  name: text("name"),
  email: text("email").notNull().unique(),
  emailVerified: timestamp("emailVerified"),
  image: text("image"),
  stripeCustomerId: text("stripe_customer_id").unique(),
  stripeSubscriptionId: text("stripe_subscription_id"),
  stripePriceId: text("stripe_price_id"),
  stripeCurrentPeriodEnd: timestamp("stripe_current_period_end"),
  subscriptionStatus: text("subscription_status"),   // required by the session callback
  createdAt: timestamp("created_at").defaultNow().notNull(),
})

export const accounts = pgTable("accounts", {
  userId: text("user_id").notNull().references(() => users.id, { onDelete: "cascade" }),
  type: text("type").notNull(),
  provider: text("provider").notNull(),
  providerAccountId: text("provider_account_id").notNull(),
  refresh_token: text("refresh_token"),
  access_token: text("access_token"),
  expires_at: integer("expires_at"),
})

export const sessions = pgTable("sessions", {
  id: text("id").primaryKey(),
  userId: text("user_id").notNull().references(() => users.id, { onDelete: "cascade" }),
  sessionToken: text("session_token").notNull().unique(),
  expires: timestamp("expires").notNull(),
})

export const verification_tokens = pgTable("verification_tokens", {
  identifier: text("identifier").notNull(),
  token: text("token").notNull().unique(),
  expires: timestamp("expires").notNull(),
})
```

For Mode C (multi-tenant), add `tenants`, `memberships`
(user↔tenant↔role), `plans`, `subscriptions`, `invoices`, `events_audit` per
`references/saas-architecture-patterns.md`, and enforce tenant filters on every
query — never rely on application logic alone.

### Stripe Checkout Route — `app/api/billing/checkout/route.ts`

```typescript
import { NextResponse } from "next/server"
import { auth } from "@/auth"
import { stripe } from "@/lib/stripe"
import { db } from "@/lib/db"
import { users } from "@/db/schema"
import { eq } from "drizzle-orm"

export async function POST(req: Request) {
  const session = await auth()
  if (!session?.user) return NextResponse.json({ error: "Unauthorized" }, { status: 401 })

  const { priceId } = await req.json()
  const [user] = await db.select().from(users).where(eq(users.id, session.user.id!))

  let customerId = user.stripeCustomerId
  if (!customerId) {
    const customer = await stripe.customers.create({ email: session.user.email! })
    customerId = customer.id
    await db.update(users).set({ stripeCustomerId: customerId }).where(eq(users.id, user.id))
  }

  const checkoutSession = await stripe.checkout.sessions.create({
    customer: customerId,
    mode: "subscription",
    payment_method_types: ["card"],
    line_items: [{ price: priceId, quantity: 1 }],
    success_url: `${process.env.NEXT_PUBLIC_APP_URL}/dashboard?upgraded=true`,
    cancel_url: `${process.env.NEXT_PUBLIC_APP_URL}/pricing`,
    subscription_data: { trial_period_days: 14 },
  })

  return NextResponse.json({ url: checkoutSession.url })
}
```

### Middleware — `middleware.ts`

```typescript
export { auth as middleware } from "@/auth"

export const config = {
  matcher: ["/dashboard/:path*", "/settings/:path*", "/billing/:path*"],
}
```

For custom redirect logic beyond "authenticated or not", write a wrapper
middleware that calls `auth()` and inspects `req.nextUrl.pathname`.

### Environment Variables — `.env.example`

```bash
NEXT_PUBLIC_APP_URL=http://localhost:3000
DATABASE_URL=postgresql://user:pass@ep-xxx.us-east-1.aws.neon.tech/neondb?sslmode=require
AUTH_SECRET=generate-with-openssl-rand-base64-32      # NEXTAUTH_SECRET on v4
AUTH_URL=http://localhost:3000                         # NEXTAUTH_URL on v4
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_test_...
STRIPE_PRO_PRICE_ID=price_...
```

---

## Output Format (Mode A)

```
my-saas/
├── app/
│   ├── (auth)/
│   │   ├── login/page.tsx
│   │   ├── register/page.tsx
│   │   └── layout.tsx
│   ├── (dashboard)/
│   │   ├── dashboard/page.tsx
│   │   ├── settings/page.tsx
│   │   ├── billing/page.tsx
│   │   └── layout.tsx
│   ├── (marketing)/
│   │   ├── page.tsx
│   │   ├── pricing/page.tsx
│   │   └── layout.tsx
│   ├── api/
│   │   ├── auth/[...nextauth]/route.ts
│   │   ├── webhooks/stripe/route.ts
│   │   ├── billing/checkout/route.ts
│   │   └── billing/portal/route.ts
│   └── layout.tsx
├── auth.ts                      # v5 config (lib/auth.ts on v4)
├── components/
│   ├── ui/
│   ├── auth/{login-form,register-form}.tsx
│   ├── dashboard/{sidebar,header,stats-card}.tsx
│   ├── marketing/{hero,features,pricing,footer}.tsx
│   └── billing/{plan-card,usage-meter}.tsx
├── lib/{auth,db,stripe,validations,utils,entitlements}.ts
├── db/schema.ts
├── db/migrations/
├── hooks/{use-subscription,use-user}.ts
├── types/index.ts
├── middleware.ts
├── .env.example
├── drizzle.config.ts
└── next.config.ts
```

Mode B output is whatever `project_bootstrapper.py` reports for the chosen stack
(run `--dry-run` to preview).

---

## Reference Files

Read these when the user's decision is not covered inline:

- `references/tech-stack-comparison.md` — Next.js vs Remix vs SvelteKit; Node vs
  Python vs Go; Postgres vs MySQL; Redis vs Memcached; recommended stacks by
  product type (B2B, dev tool, data-heavy, real-time).
- `references/architecture-patterns.md` — multi-tenancy models, API-first design,
  event-driven architecture, CQRS, monolith-vs-microservices matrix,
  infrastructure by growth stage (MVP → Enterprise).
- `references/saas-architecture-patterns.md` — tenant isolation checklist, auth
  patterns, billing event handling, API versioning, core SaaS entities and
  data-model guardrails.
- `references/auth-billing-guide.md` — OAuth2/OIDC flows, JWT best practices,
  RBAC vs ABAC, Stripe subscription lifecycle and dunning cadence, webhook
  handling, PCI SAQ-A basics, entitlement system design.
- `scripts/project_bootstrapper.py` — Mode B generator (nextjs / express /
  fastapi skeletons with Docker + env boilerplate).

---

## Best Practices (apply across all modes)

- **Stripe client singleton** — one `stripe` instance per process, never per request.
- **Server actions for form mutations**, route handlers only for webhooks and
  non-UI endpoints.
- **Idempotent webhook handlers** — verify signature, respond 200 immediately,
  process async, persist raw event payload for debugging, deduplicate by event ID.
- **Feature gating server-side** via `stripeCurrentPeriodEnd` and an
  `entitlements.ts` resolution layer; keep billing plans separate from feature
  entitlements and resolve per request.
- **Rate limit auth routes** with Upstash Redis + `@upstash/ratelimit`.
- **`Suspense` boundaries** around async dashboard data.
- **Never commit real secrets**; `.env.example` carries placeholders only.
- PCI SAQ-A: card data goes browser→Stripe; your servers handle tokens and
  customer IDs only.

## Common Pitfalls

- Missing/inconsistent `AUTH_SECRET` (v5) / `NEXTAUTH_SECRET` (v4) → sign-out
  loops in production.
- Webhook secret mismatch between Stripe dashboard and local `stripe listen`.
- Edge runtime conflicts with Drizzle's Node Postgres driver — keep DB-touching
  routes on the Node.js runtime.
- Unextended session types → TypeScript errors on `session.user.id`.
- Treating dev and prod migrations the same: `drizzle-kit push` for dev,
  `drizzle-kit migrate` for prod.

---

## Confidence & Unverified Claims

- **High:** the two-mode structure, schema corrections (missing
  `subscriptionStatus`/`sessions`/`verification_tokens`), multi-tenancy decision
  matrix, 5-phase validation gates, Stripe webhook idempotency guidance, and the
  `4242 4242 4242 4242` test card — all traceable to source material or direct
  fixes of internal inconsistencies.
- **Medium-high:** Auth.js v5 as the correct default API over v4
  `getServerSession` (v5's `auth()`/`handlers`/`signIn` rewrite is established;
  the *latest 2026* Next.js/Auth.js version numbers were not verifiable — the
  search backend returned no links, so generated files must use `^15`-style
  ranges and never assert a specific current version).
- **Medium:** Clerk/Supabase auth variants and the LemonSqueezy payment mapping —
  these are supported in the input spec but the source ships no code for them;
  adaptation is by reasoned analogy and should be flagged to the user as such.
- **Unverified, do not state as fact:** any claim about what the current
  Next.js major version is in September 2026, or that any specific package
  version is "latest". Also, `project_bootstrapper.py` mentions "CI/CD templates"
  in its docstring but generates none — treat that line as aspirational.

---

## Changes from the source member (`saas-scaffolder`)

1. Added `version` and full `metadata` to frontmatter; broadened the description
   with Mode B and multi-tenancy triggers.
2. Connected the previously orphaned `project_bootstrapper.py` as Mode B.
3. Connected the previously orphaned `references/` files (the old "Reference
   Files" section instructed generating `CUSTOMIZATION.md`, `PITFALLS.md`, and
   `BEST_PRACTICES.md`, **none of which existed** — their intent is now inlined
   as the "Best Practices" and "Common Pitfalls" sections, and the real
   reference files are listed instead).
4. Migrated auth code from NextAuth v4 to Auth.js v5, with an explicit v4
   fallback rule for pinned projects.
5. Fixed the schema: added `subscriptionStatus` (read by the session callback but
   never defined), and added `sessions` + `verification_tokens` (required by the
   Drizzle adapter and by Phase 2's own checklist).
6. Bumped the bootstrapper's stale `tsconfig` `target` from `es5` to `ES2022`.
