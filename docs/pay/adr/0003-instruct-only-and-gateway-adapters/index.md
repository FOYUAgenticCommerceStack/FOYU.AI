# ADR 0003: Instruct only, never hold funds (G1); one adapter interface for every gateway

- Status: Accepted
- Date: 1 Dec 2026
- Related: DR 0001 (direct charges, zero custody), DR 0006 (x402 off), DR 0007 (bank rails settle at the partner),
  guardrails G1 and G2

## Context
FOYU has no licence to hold client money or stored value. Guardrail G1: licensed partners only, FOYU holds no
funds. G2: no raw credentials, so no card numbers or bank details in FOYU's systems. At the same time FOYU Pay must
work with several gateways (Stripe Connect, Adyen for Platforms, Checkout.com, PayPal, HitPay) and fail over between
them, without each one bending the kernel.

## Decision
1. **FOYU Pay sends instructions; the partner moves the money.** Charges are direct charges on the merchant's own
   account at the partner, with FOYU's fee as an application fee (Stripe) or a split commission (Adyen and the
   others). The gross never passes through a FOYU balance.
2. **A code guard refuses custody.** `assertZeroCustody` rejects any outgoing request with `transfer_data`,
   `on_behalf_of`, `transfer_group`, `destination`, `reverse_transfer`, or a call to `/transfers`, `/payouts` or
   `/balance/transfers`. Every adapter runs its body through it.
3. **A code guard refuses card data.** `assertNoCardData` rejects a request where any token, account, debit mandate
   or metadata value looks like a 13-19 digit card number. Adapters receive only partner tokens and references.
4. **One interface.** Every gateway implements `PaymentPartner` (`authorise`, `capture`, `void`, `refund`, optional
   `retrieve`, `prepareSavedMethod`, `submitDisputeEvidence`), declares `mode: "test"`, and throws one of three error
   classes the kernel acts on: `PartnerDeclinedError`, `PartnerUnavailableError` (definite, may fail over),
   `PartnerOutcomeUnknownError` (may have happened, never fail over).
5. **Routing by capability.** `src/providers/registry.ts` lists each provider's markets, currencies, rails, whether
   it can hold an authorisation, its test host and webhook check. Routing reads that register; adding a gateway is
   one adapter plus one register entry. `FailoverPartner` wraps several adapters.
6. **Payouts to merchants are the partner's job.**

## Consequences
- The ledger never needs a client-money account (ADR 0001), and a property test can assert that over a million
  random sequences.
- Some products are impossible by design: stored balances, cash-out rewards, x402 or stablecoin rails (DR 0004,
  DR 0006).
- Adapter field names for providers other than Stripe still carry VERIFY notes in the register until each is
  checked against the provider's sandbox.

## Where it lives
`src/partner.ts` (`PaymentPartner`, error classes, `assertZeroCustody`, `assertNoCardData`, `SandboxPartner`,
`StripeConnectTestPartner`), `src/adyen.ts`, `src/providers/checkout.ts`, `src/providers/paypal.ts`,
`src/providers/hitpay.ts`, `src/providers/registry.ts`, `src/routing.ts`, `src/rails.ts`, `src/kernel.ts`.

## How it is tested
`test/custody.property.test.ts`: 1,000,000 random sequences in CI; "sampled sequences through the real adapters
  never use destination charges or platform-held splits"; "Stripe calls after authorisation are made on the
  merchant's account, and refuse without it"; "no file in src/ sends transfer_data, on_behalf_of, reverse_transfer
  or a /transfers call".
`test/pay.test.ts` "refuses anything that looks like a card number".
`test/w4.gateways.test.ts` every gateway: authorise only on the store's sub-entity with FOYU's fee as commission,
  "card numbers and bank rails never reach it", routing by capability, failover.
`test/m7.reach.test.ts` failover over real HTTP; x402 stays off.
`test/w1.stripe-staging.test.ts` "refuses a custody call even during set-up".

---
Source: https://foyu.ai/docs/pay/adr/0003-instruct-only-and-gateway-adapters/
