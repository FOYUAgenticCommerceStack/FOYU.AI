# Payment gateways (30 Nov 2026)

FOYU Pay can now route a payment to any of five gateways. Each one is an adapter behind the same
`PaymentPartner` interface, so the kernel, the ledger, Pay-on-Proof and the dispute desk work the same whichever
gateway carries the payment. The register in `src/providers/registry.ts` says what each gateway can do, and the
router picks from it (`capableProviders`). Failover is unchanged: Pay moves to the next gateway only when the first
one definitely did not take the request.

**Sandbox hosts only.** Every adapter accepts its gateway's sandbox host only, and `src/runtime/config.ts` refuses live
hosts, live keys and `PAY_MODE=live`. The live switch (gate E7 in `config/live-readiness.json`) is written only after
the partner contract, counsel's sign-off and the owner's written go-ahead (CLAUDE.md rule 3).

## What each gateway does

| Gateway | `PAY_PARTNERS` | Rails | Holds a card for Pay-on-Proof | How the store, not FOYU, holds the money | Status |
|---|---|---|---|---|---|
| Stripe Connect | `stripe` | card, PayNow, ACH, SEPA | yes | Direct charge on the store's own account; FOYU gets `application_fee_amount` | Working on staging since 26 Nov |
| Adyen for Platforms | `adyen` | card | yes | Split at authorisation; FOYU gets the Commission line | Built; needs an Adyen test account |
| Checkout.com for Platforms | `checkout` | card | yes | Store is the sub-entity in `amount_allocations`; FOYU's fee is the commission | Built 30 Nov; needs a sandbox |
| PayPal multiparty | `paypal` | card (PayPal wallet) | yes | Store is the payee (`PayPal-Auth-Assertion`); FOYU's fee is `platform_fees` | Built 30 Nov; needs partner approval |
| HitPay platform | `hitpay` | PayNow | no (settles at once) | Store's own HitPay account is paid; FOYU gets `platform_commission_amount` | Built 30 Nov; needs a platform account |

Routing rules (`capableProviders`):
- a card payment goes only to a gateway that can hold it, because FOYU captures only on a signed delivery proof;
- PayNow can go to HitPay or Stripe; it settles at once, and the protection is a refund on a non-delivery proof;
- the order of preference is `PAY_ROUTE_ORDER` (provider ids), else the `PAY_PARTNERS` order;
- the market and currency lists in the register are a starting list. Check them with each provider before routing a
  store in a new market to it.

## Webhooks

| Gateway | Endpoint | How Pay checks it | Secret the owner types |
|---|---|---|---|
| Stripe | `/pay/v1/partner-events/stripe` | `Stripe-Signature` HMAC-SHA256 | `STRIPE_WEBHOOK_SECRET` |
| Adyen | `/pay/v1/partner-events/adyen` | `hmacSignature` HMAC | `ADYEN_HMAC_KEY_HEX` |
| Checkout.com | `/pay/v1/partner-events/checkout` | `Cko-Signature` HMAC-SHA256 (hex) of the raw body | `CHECKOUT_WEBHOOK_KEY` |
| PayPal | `/pay/v1/partner-events/paypal` | Posted back to PayPal's `verify-webhook-signature` | `PAYPAL_WEBHOOK_ID` |
| HitPay | `/pay/v1/partner-events/hitpay` | `Hitpay-Signature` HMAC-SHA256 of the raw body | `HITPAY_WEBHOOK_SALT` |

Each secret may hold the old and the new value, comma-separated, during a roll. Every event is applied once
(duplicates are recognised by event id).

## To confirm in each sandbox (VERIFY)

The adapters follow the providers' official docs as read on 30 Nov 2026 (sources below). These points were not
stated on the pages read, so the first sandbox call must confirm them. Each one is gate `<GATEWAY>-3` in
`config/live-readiness.json`.

- **Checkout.com:** the Authorization header form (the docs' example sends the secret key alone, with no "Bearer");
  the amount field on a partial refund; that a webhook's `data.id` is the payment id; that a sub-entity is merchant of
  record in Singapore (counsel and partner).
- **PayPal:** whether `payee.merchant_id` belongs in the AUTHORIZE create body (the docs show it in answers);
  `disbursement_mode` (the page's text says DELAYED, its sample says INSTANT); where the order id sits in each webhook
  resource (the sample shows `supplementary_data.related_ids.order_id`); saved PayPal for shopper-away orders (declined
  until confirmed).
- **HitPay:** that `refunded_amount` on a payment is in dollars like `amount`; that `Idempotency-Key` on a refund is on for
  the account (HitPay turns it on in the sandbox first); the `Hitpay-Signature` encoding (hex assumed); the payment-request webhook body; connecting stores by
  HitPay OAuth instead of typed business keys.
- **Adyen:** field names against the current API reference, and the refund split shape.

## What only the owner can do, per gateway

- **Checkout.com:** apply for a Checkout.com for Platforms sandbox; create a processing channel; type
  `CHECKOUT_SANDBOX_SECRET_KEY`, `CHECKOUT_PROCESSING_CHANNEL_ID`, `CHECKOUT_API_BASE` (your
  `https://{prefix}.api.sandbox.checkout.com`) and `CHECKOUT_WEBHOOK_KEY` into Render.
- **PayPal:** become an approved PayPal partner; onboard each store with the PARTNER_FEE feature; create a sandbox
  app and type `PAYPAL_SANDBOX_CLIENT_ID`, `PAYPAL_SANDBOX_CLIENT_SECRET`, `PAYPAL_WEBHOOK_ID` (and `PAYPAL_BN_CODE` if
  PayPal gives one) into Render.
- **HitPay:** ask HitPay support to turn on a platform account (sandbox first); each store connects its HitPay account;
  type `HITPAY_SANDBOX_PLATFORM_KEY`, `HITPAY_SANDBOX_BUSINESS_KEYS` and `HITPAY_WEBHOOK_SALT` into Render.
- **Adyen:** open an Adyen for Platforms test account; type `ADYEN_TEST_API_KEY` and `ADYEN_HMAC_KEY_HEX`.
- Then add the gateway to `PAY_PARTNERS` on Render. Nothing else changes.

Live keys are never typed until every gate for that gateway and gates L1-L4 are done.

## Sources read (30 Nov 2026)

- Checkout.com: accept-payments/accept-a-payment-using-the-payments-api, accept-payments/authorize-a-payment,
  manage-payments/capture-a-payment, manage-payments/void-a-payment, refund-a-payment-with-a-reference,
  developer-resources/api/api-endpoints, developer-resources/api/idempotency, receive-webhooks,
  configure-your-webhook-server, platforms/for-saas/process-sub-entity-payments,
  platforms/for-payfac/process-sub-entity-payments/process-payments-on-a-full-account (www.checkout.com/docs).
- PayPal: multiparty/checkout/standard/customize/auth-capture, multiparty/checkout/immediate-capture,
  api/orders/v2/orders-capture, api/payments/v2/captures-refund, api/payments/v2/authorizations-void,
  api/webhooks/v1/verify-webhook-signature-post, api/rest/webhooks/rest, api/rest/webhooks/event-names,
  api/rest/authentication (developer.paypal.com).
- HitPay: apis/guide/online-payments, apis/guide/events, apis/guide/platform-apis, apis/guide/payment-methods-reference,
  apis/refund/refund, apis/payment-request/get-payment-status (docs.hitpayapp.com).

---
Source: https://foyu.ai/docs/pay/providers/
