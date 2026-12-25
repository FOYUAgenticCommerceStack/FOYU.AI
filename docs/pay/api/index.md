# FOYU Pay API v1

The contract is `openapi/pay-v1.json` (OpenAPI 3.1), generated from
`src/api/spec.ts`. The server is also its own reference: `GET /pay/v1/openapi.json`.

## Rules every call follows
- **No real money yet.** Every object says `livemode: false`, and there is no switch for real money in the code.
- **Amounts** are integers in minor units (`{ "amountMinor": 15900, "currency": "SGD" }` is S$159.00).
- **Authentication:** `Authorization: Bearer <api key>`. A key belongs to one tenant and carries scopes
  (`charges:write`, `charges:read`, `refunds:write`, `ledger:read`, `receipts:read`, `disputes:read`,
  `disputes:write`, `webhooks:read`, `webhooks:write`). A merchant key also sees every charge made at that merchant.
- **Idempotency-Key on every POST.** Partner webhooks are the exception: the partner signs them and de-duplicates them by event id.
  - The same key with the same body returns the stored answer, with `Idempotent-Replayed: true`.
  - The same key with a different body gets `422`.
  - A repeat while the first request is still running gets `409`.
  - Keys are kept for 24 hours.
- **Errors** are RFC 9457 problem details (`application/problem+json`) with `type`, `title`, `status`, `detail`.
- **Strict mode.** A charge must carry signed evidence in `evidence`:
  - FOYU Magister's decision token, plus the canonical cart it decided on;
  - FOYU ID's signed intent mandate and cart mandate.

  Pay checks every signature against FOYU ID's published keys. A charge without valid evidence is refused with `422 instruction-refused`, and nothing reaches the partner.

## Money flow (zero custody)
- Charges are **direct charges** on the merchant's own partner account.
- FOYU's fee is an application fee (Route A).
`POST /pay/v1/fee-quotes` shows every fee before anything is authorised. The same quote is attached to the instruction and the receipt.

## Pay-on-Proof and pools
- A charge with `orderId` and `cartHash` is held (`hold.releaseOn: "shipment"`). `POST /charges/{id}/capture` answers
  409 for it. Submit the signed proof from FOYU Promise or Magister to `POST /pay/v1/proofs` (scope `proofs:write`).
  The answer says what happened: `captured`, `refunded`, `partially_refunded`, `recorded` or `already_done`.
`POST /pay/v1/charges/{id}/reauthorise`: a merchant-initiated re-authorisation under the same mandate. It answers
  409 when the mandate is no longer active.
`POST /pay/v1/pools` (scope `pools:write`), `POST /pay/v1/pools/{id}/members` with `{ chargeId }`, `GET /pay/v1/pools/{id}`.
  Other shoppers' charge ids in a pool are hidden.

## Shopper
The consumer app's key reads one shopper's records with `?principal=<FOYU ID principal>`. It answers 404 unless that
shopper ordered through the same key. Nothing here has a balance or a total.
`GET /pay/v1/wallet` (scope `wallet:read`): mandates with spend, orders, Result Dividend grants and claims.
`GET /pay/v1/dividends` (scope `wallet:read`): grants one by one. To use one, send
  `redeemDividend: { grantId, amountMinor }` on the charge; the total must already be cut by `amountMinor`.
  `POST /pay/v1/fee-quotes` accepts `dividendMinor` to preview it.
`POST /pay/v1/price-observations` (scope `prices:write`, FOYU Magister's key): a Magister-signed observation.
  Answers the claims it paid.
`GET /pay/v1/claims` (scope `claims:read`).
`GET /pay/v1/vault` and `GET /pay/v1/vault/export` (scope `vault:read`). Verify an item: hash the record
  (receipts: the receipt hash; others: sha256 of canonical JSON), fold the proof steps, compare with `root`.

## Merchant and partner
`GET /pay/v1/trust`, `/trust/merchants/{id}`, `/trust/agents/{id}` (scope `trust:read`: the licensed partner's
  risk key and FOYU's operator only). Every score has `use: "partner_risk_signal_only"`.
`GET /pay/v1/disputes/{id}/evidence-pack` previews the pack; `POST /pay/v1/disputes/{id}/evidence` submits it
  through the partner now (409 if already submitted). The worker submits by itself 72 h before the deadline.
`POST /pay/v1/referrals` with `{ referee }` (scope `referrals:write`) and `GET /pay/v1/referrals`. Event
  `referral.qualified` goes to the referrer.

## Reach
`POST /pay/v1/fee-quotes` takes `shopperCurrency`. The answer adds `fx`: mid rate, applied rate, spread (80 bps),
  the shopper's amount in their minor units (rounded up), the rate source and when the quote expires (60 s).
- Charges on bank rails: PayNow answers `202` with `needs_shopper` and a QR link in `nextAction.url`; ACH and SEPA
  answer `201` with `sent_to_partner` while the debit settles. The partner's `payment_intent.succeeded` books the
  capture; `payment_intent.payment_failed` voids it. `POST /charges/{id}/capture` is refused for a settling debit.

## Webhooks out
- Register an https endpoint with `POST /pay/v1/webhook-endpoints`. The signing secret is shown once.
- Deliveries carry `FOYU-Signature: t=<unix>,v1=<hex HMAC-SHA256(secret, "<t>.<body>")>` and `FOYU-Event-Id`. Reject anything older than 5 minutes.
- Failed deliveries are retried after 1 min, 5 min, 30 min, 2 h, 6 h, 12 h and 24 h.
`GET /pay/v1/events` lists the same events.
- Event types:

  | Charges | Disputes |
  |---|---|
  | `charge.authorised` | `dispute.inquiry_opened` |
  | `charge.needs_shopper` | `dispute.opened` |
  | `charge.pending` | `dispute.evidence_submitted` |
  | `charge.refused` | `dispute.won` |
  | `charge.captured` | `dispute.lost` |
  | `charge.voided` | `dispute.inquiry_closed` |
  | `charge.refunded` | |
  | `charge.held` | |

## SDKs
The SDKs are generated by `pnpm gen`, and CI fails if they are out of date.
- TypeScript: `sdk/typescript`, using fetch with no dependencies. `new FoyuPayClient({ baseUrl, apiKey })`, plus `verifyFoyuWebhook`.
- Python: `sdk/python`, standard library only. `FoyuPayClient(base_url, api_key)`, plus `verify_webhook`.

---
Source: https://foyu.ai/docs/pay/api/
