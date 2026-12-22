---
summary: Checkout flow, payment provider settings, what is live.
updated: 2026-12-10
---
# Checkout (fictional example)

## Flow
Cart, address, payment, confirmation mail. Orders are written to `orders.db` after the payment provider confirms.

## Payment provider
- Live since 2026-12-10, test mode off. Webhook secret lives in the `.env` file (never copy it anywhere).
- Refunds are done by the owner in the provider dashboard, not by code.

## Open
- Invoice PDF layout is still the default template.
