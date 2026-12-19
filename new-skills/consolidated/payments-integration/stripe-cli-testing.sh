#!/usr/bin/env bash
# Stripe CLI local testing workflow — companion to the payments-integration skill.
# Usage: bash stripe-cli-testing.sh
set -euo pipefail

echo "== 1. Install (macOS/Homebrew; see https://github.com/stripe/stripe-cli for other platforms) =="
# brew install stripe/stripe-cli/stripe

echo "== 2. Log in =="
# stripe login

echo "== 3. Forward webhooks to local dev =="
echo "    NOTE: the printed whsec_... secret is your LOCAL STRIPE_WEBHOOK_SECRET."
echo "    Put it in .env.local — it is NOT the dashboard secret."
# stripe listen --forward-to localhost:3000/api/webhooks/stripe

echo "== 4. Trigger events =="
stripe trigger checkout.session.completed
stripe trigger customer.subscription.updated
stripe trigger customer.subscription.deleted
stripe trigger invoice.payment_succeeded
stripe trigger invoice.payment_failed

echo "== 5. Trigger with a specific customer =="
# stripe trigger customer.subscription.updated --override subscription:customer=cus_xxx

echo "== 6. Recent events =="
stripe events list --limit 10

cat <<'EOF'

== Test cards ==
  4242 4242 4242 4242  -> success
  4000 0025 0000 3155  -> requires authentication (off-session)
  4000 0000 0000 3220  -> 3D Secure required, succeeds after auth
  4000 0000 0000 9995  -> decline: insufficient_funds
  4000 0000 0000 0002  -> decline: generic_decline
EOF
