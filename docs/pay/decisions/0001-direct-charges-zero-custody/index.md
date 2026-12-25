# DR 0001: Direct charges, never destination charges (zero custody)

Status: accepted, 25 Nov 2026.

## Context
FOYU Pay must never hold funds (G1). Up to v0.3 the Stripe
adapter created **destination charges** (`transfer_data[destination]`). With a destination charge the
platform is the settlement merchant: the full amount lands in FOYU's platform balance and Stripe then
transfers the merchant's part. For a moment FOYU's balance holds the shopper's money. That is custody.

## Decision
1. **Stripe Connect: direct charges.** Every PaymentIntent is created on the merchant's connected account
   with the `Stripe-Account: acct_…` header. FOYU's fee is `application_fee_amount`. Only that fee ever
   reaches FOYU's platform balance. Capture, cancel, refund and retrieve calls are made on the same account.
   Refunds use `refund_application_fee=true`; `reverse_transfer` no longer exists because there is no transfer.
2. **Adyen for Platforms: split at authorisation.** The `/payments` request carries the split: the merchant's
   own balance account receives `amount - fee` and FOYU receives the fee as a `Commission` line. Splits must
   add up to the amount, and only `BalanceAccount` (with the merchant's account) and `Commission` lines are allowed.
   Refunds are booked against the merchant's balance account.
3. **A guard, not a convention.** `assertZeroCustody` runs on every outgoing adapter request and throws
   `CustodyViolationError` on `transfer_data*`, `on_behalf_of`, `transfer_group`, `destination`,
   `reverse_transfer`, and on calls to `/transfers` or `/payouts`. Tests prove each one is refused. A source
   scan fails CI if any file in `src/` builds one of those fields.
4. **Proof in CI.** `test/custody.property.test.ts` runs 1,000,000 random order lives (authorise, void, capture,
   up to five partial refunds, lost disputes with fees, developer result fees, payouts and sweeps) through the
   real ledger and posting rules. Every life must end with a zero trial balance, and no ledger line outside the
   off-balance memo (9000) may be larger than FOYU's own fee plus the costs FOYU owes. A sample also goes
   through the real Stripe and Adyen adapters, and 2,000 lives go through the real kernel.

## Consequences
- The merchant is merchant of record. The merchant's connected account bears refunds and disputes
  (plan decision D2: Standard-style accounts, or Custom accounts with "merchant bears losses").
- Saved payment methods and customers must live on, or be cloned to, the connected account.
  `prepareSavedPaymentMethod(mandateId, key, merchant)` creates the SetupIntent on that account.
- The kernel stores `partnerAccount` on every instruction, and the router remembers it per charge, so every
  later call reaches the right account even after a restart or a failover.
- **Counsel question:** confirm that direct charges with an application fee keep FOYU outside
  "money transmission" or "e-money" in each launch market. This is on the counsel question list.

---
Source: https://foyu.ai/docs/pay/decisions/0001-direct-charges-zero-custody/
