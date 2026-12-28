# Returns and exchanges

FOYU Pay instructs the licensed partner to refund; it never holds the money
(G1). Code: `src/returns.ts` (planning and the restocking-fee rule), `src/kernel/returning.ts` (`returnLines`, `exchange`),
the `return_*` and `exchange_*` rows of `src/lifecycle.ts` ([docs/lifecycle.md](https://foyu.ai/docs/pay/lifecycle/)). Decision:
nothing new; returns reuse the ledger's refund postings.

## What a caller can do

| Route | Scope | What happens |
|---|---|---|
| `POST /pay/v1/charges/{id}/returns` | `refunds:write` | Return order lines of a captured charge. The partner refunds their value less any restocking fee. |
| `GET /pay/v1/charges/{id}/returns` | `charges:read`, `charges:write` or `refunds:write` | The charge's order lines and every return and exchange on it. |
| `POST /pay/v1/charges/{id}/exchanges` | `refunds:write` and `charges:write` | Charge a replacement under the same mandate, then refund the returned lines (no restocking fee). |
| `POST /pay/v1/refunds` | `refunds:write` | Unchanged: a plain refund by amount, not by line. |

Every POST takes an `Idempotency-Key`; for a return it is the return's key, so a retry returns the same record and
the partner refunds once. The same key with different lines is refused.

## Rules

1. **Order lines.** The first return on a charge declares the order's lines (`lineId`, `quantity`, `unitMinor`).
   They must add up to the charge total exactly, in minor units; later returns are checked against them and may
   repeat them only unchanged. No unit can come back twice.
2. **Refund.** `value = sum(quantity x unitMinor)` of the returned lines; `refund = value - restocking fee`. A
   refund is never more than is still refundable (total less every earlier refund and return).
3. **Restocking fee.** `floor(value x bps / 10 000)`, `bps` from the merchant's policy, 0 to 5,000 (50%). Waived for
   an exchange and for the reasons `defective`, `not_as_described`, `wrong_item` and `damaged_in_transit`. The fee is
   the merchant's money: the partner is told to refund less, and nothing about it reaches FOYU's books. FOYU's own
   fee is reversed pro rata on what is refunded, like any refund.
4. **Window.** A merchant policy may set `windowDays` after capture; a return after it is refused. Exchanges are
   not limited by the window.
5. **States.** A return that leaves units kept moves the charge to `partially_refunded`. The return that brings back
   the last kept units, or that uses up the refundable amount, moves it to `returned` (terminal), even if the
   merchant kept a restocking fee. A chargeback can still be opened on a `returned` charge (captured money).
6. **Exchange.** The replacement is an ordinary new charge: its own signed cart and policy decision, every check a
   new charge gets, and it must be under the same mandate, at the same merchant, in the same currency. It is
   instructed first; the returned lines are refunded only once the partner has authorised it. Refused replacement:
   nothing is refunded. Pending replacement: nothing is refunded; retry with the same keys.

Merchant policy lives in the seed (`config/seed.json`, `returns: { restockingFeeBps, windowDays }`); demo-shoes has
10% and 30 days.

## Proofs

| Claim | Test |
|---|---|
| Refunds never exceed the capture and every path can finish, with returns and exchanges in the alphabet | `test/wb.lifecycle.test.ts` explorer (23 events, depth 8) |
| The kernel follows the new rows exactly; kernel and model agree | `test/wb.lifecycle.test.ts` conformance and differential |
| Restocking-fee rule, line checks, idempotency, window, exchange ordering | `test/wc.returns.test.ts` |
| Any sequence of returns, exchanges and refunds keeps partner refunds = booked refunds and the ledger balanced | `test/wc.returns.test.ts` property (300 runs) |
| The routes, scopes, problem answers and schemas | `test/wc.returns.http.test.ts` |
| Replay rebuilds a log with returns and flags a forged amount | `test/wc.returns.test.ts` "replay of a log with returns and exchanges" |

## Mapping to UCP (order capability)

Mapping only. FOYU Bridge is unchanged; when its UCP adapter carries post-order events, these are the fields.
Names are from the UCP schemas vendored in FOYU-BRIDGE (`fixtures/specs/ucp/2026-08-25`): capability
`dev.ucp.shopping.order`, its `adjustments[]` (schema `shopping/types/adjustment.json`), and the policy type
`dev.ucp.shopping.policy.return` (`common/types/policy.json`).

| FOYU Pay | UCP | Notes |
|---|---|---|
| Merchant returns policy (`restockingFeeBps`, `windowDays`) | `policies[]` with `type: "dev.ucp.shopping.policy.return"` | UCP policies are display terms (`description`, `url`); the numbers stay FOYU-side |
| Order lines (`lineId`, `quantity`, `unitMinor`) | `dev.ucp.shopping.order` `line_items[]` (`id`, `quantity.total`, item price) | `lineId` = UCP line item `id` |
| `POST .../returns` (a return) | `adjustments[]` entry, `type: "return"` | one adjustment per return key |
| Return key | `adjustments[].id` | |
| Return `at` | `adjustments[].occurred_at` | |
| Return recorded (partner refund instructed) | `adjustments[].status: "completed"` | a refused return creates no adjustment |
| Returned lines | `adjustments[].line_items[]` `{ id, quantity: -n }` | negative = reduction, as UCP specifies |
| `refundMinor` | `adjustments[].totals[]` `{ type: "total", amount: -refundMinor }` | signed: negative is money back to the buyer |
| `restockingFeeMinor` | `adjustments[].totals[]` `{ type: "fee", amount: restockingFeeMinor }` | UCP requires `fee` amounts to be non-negative |
| `reason` | `adjustments[].description` | e.g. "defective" |
| `POST .../exchanges` | two adjustments: `type: "exchange"` for the returned lines (negative quantities, negative total), plus the replacement's line added to `line_items[]` (an order edit) | the replacement is a separate FOYU charge, `replacementChargeId` |
| `POST /pay/v1/refunds` (by amount) | `adjustments[]` entry, `type: "refund"`, no `line_items` | unchanged |
| Charge status `returned` | every `line_items[].quantity.total` reduced to 0 (UCP derives `status: "removed"`) | or nothing left to refund |
| Chargeback on a returned order | `adjustments[]` entry, `type: "dispute"` | dispute lifecycle unchanged |

Not mapped: UCP has no restocking-fee rate or return window field beyond the policy text, so they stay in FOYU
Pay's merchant policy. Amount units: both sides use signed integers in the currency's ISO 4217 minor unit
(`common/types/signed_amount.json`), so no conversion is needed. UCP carries `policies[]` on cart and catalog
responses; where the order response exposes them is for the Bridge adapter to settle when it is built.

---
Source: https://foyu.ai/docs/pay/returns/
