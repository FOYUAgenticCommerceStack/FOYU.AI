# After the order: returns, exchanges and refunds inside the assistant

FOYU Bridge is FOYU's reach into every assistant: outside agents' traffic becomes FOYU orders that pass FOYU
Magister's policy engine and are paid through FOYU Pay with FOYU's take rate. This page covers what happens after
an order is placed: the shopper, through their assistant, sends lines back, swaps them, or gets money back.

**Status: test mode.** Built against FOYU Pay's test double, which keeps the contract FOYU Pay is adding in parallel
(FOYU-PAY `docs/returns.md`, routes `POST /pay/v1/charges/{id}/returns`, `/exchanges`, `POST /pay/v1/refunds`).
Bridge's HTTP client (`PayHttp`) speaks that contract but has not been run against a deployed Pay with these routes.

## Rules

- **Bridge never decides and never moves money.** FOYU Pay refunds through its licensed partner (G1). A return or a
  refund is bound to the order's original Magister decision: Bridge sends `Foyu-Policy-Decision-Id: <decision id>`
  and Pay refuses a return whose decision is not the charge's. An exchange's replacement is a new cart: Bridge
  prices it from the catalogue, Magister decides it under the same mandate (only `allow` goes ahead; `ask` goes to
  the shopper in FOYU), the Trust Profile gateway checks the token (TP-3, TP-4), and Pay charges it before it refunds.
- **Ids, numbers and codes only (G6).** A return names the order's line ids, whole quantities and a reason code from
  Pay's list (`changed_mind`, `wrong_size`, `no_longer_needed`, `defective`, `not_as_described`, `wrong_item`,
  `damaged_in_transit`). Free text is refused.
- **Once.** The agent's Idempotency-Key becomes `ret:<order id>:<key>`, which is also FOYU Pay's key: a retry gets
  the same record and Pay refunds once. The same key for other lines is refused (409).
- **Written ahead.** Bridge records the request as a `pending` adjustment (no Pay reference) before it asks Pay, so a
  crash or a lost answer leaves a trace; the agent's retry with the same key asks Pay again and records the answer.
  A refusal by Pay records it as `failed`.
- **Apart from the order body.** Adjustments live in their own table (`bridge.order_adjustments`) and only move
  forward (`pending` to `completed` or `failed`), so no later save of the order can drop one.
- **Status flows back as events.** `return.requested`, `return.recorded` (with Pay's status), `return.refused`,
  `return.settled` (Pay's signed status callback, `docs/protocols/pay-callback.md`, kind `return`),
  `return.update_ignored`, and `exchange.decided` for the replacement's decision. The order's own state stays
  `placed`, so replay of the order is unchanged.

## Operations

| Operation | Who | Bridge | FOYU Pay (contract) |
|---|---|---|---|
| Return by line (full or partial) | The agent that placed the order | `OrderPath.requestReturn` | `POST /pay/v1/charges/{charge}/returns` `{ lines: [{ lineId, quantity }], orderLines, reason }`; refund = value less the merchant's restocking fee (waived for `defective`, `not_as_described`, `wrong_item`, `damaged_in_transit`); FOYU's fee reversed pro rata |
| Exchange | The agent that placed the order | `OrderPath.requestExchange` | `POST /pay/v1/charges/{charge}/exchanges` `{ lines, orderLines, reason, replacement: <charge request with its own decision token> }`; replacement charged first, lines refunded with no fee |
| Refund by amount (partial) | The merchant's console (`POST /bridge/v1/console/orders/{id}/refunds`, console token) | `OrderPath.refundOrder` | `POST /pay/v1/refunds` `{ chargeId, amountMinor }`; never more than is still refundable |
| Pending outcome | FOYU Pay | `OrderPath.returnUpdate` via `POST /bridge/v1/pay/status` | signed callback, `kind: "return"`, `returnKey` |

`orderLines` are the order's cart lines (`lineId`, `quantity`, `unitMinor`, `sku`) plus, when the order paid for
delivery, one line `li_fulfillment` for the delivery fee, so they add up to the charge exactly as Pay requires. The
delivery line cannot be returned.

## UCP (v2026-08-25)

UCP's order capability (`dev.ucp.shopping.order`) reports post-order events as `adjustments[]` but defines no way for
a platform to ask for a return. FOYU adds one as a capability extension, advertised in each merchant's profile:

```json
"ai.foyu.shopping.order_returns": [{ "version": "2026-08-25", "spec": "{BRIDGE}/bridge/v1/ucp/ai.foyu.shopping.order_returns", "extends": "dev.ucp.shopping.order" }]
```

| Route (RFC 9421-signed, `UCP-Agent`) | What |
|---|---|
| `GET /ucp/{merchant}/orders/{id}` | The order as a UCP order (schema-valid against the pinned `order.json`), with every adjustment |
| `POST /ucp/{merchant}/orders/{id}/returns``Idempotency-Key` | `{ type: "return" \| "exchange", line_items: [{ id, quantity }], reason, replacement?: { line_items: [{ item: { id }, quantity }] } }`. 201 with the UCP order; 400 malformed or a text reason; 404 not this agent's order; 409 key reused; 422 not allowed (more units than kept, not placed, replacement needs the shopper, Pay refused) |

Mapping (adapter `packages/adapters/ucp/src/order.ts`):

| Canonical (`Order`, `Adjustment`) | UCP order | Notes |
|---|---|---|
| `cart.lines[].quantity` | `line_items[].quantity.original` | |
| bought less returned and exchanged (not failed) | `line_items[].quantity.total`; `status: "removed"` at 0 | `fulfilled` is 0: Bridge holds no fulfilment data (G7) |
| `Adjustment.id` (`ret:<order>:<key>`) | `adjustments[].id` | |
| `Adjustment.type` `return` / `exchange` / `refund` | `adjustments[].type` | |
| `Adjustment.status` | `adjustments[].status` (`pending`, `completed`, `failed`) | |
| `Adjustment.occurredAt` | `adjustments[].occurred_at` | |
| `Adjustment.lines[] { id, quantity }` | `adjustments[].line_items[] { id, quantity: -n }` | negative is a reduction, as UCP specifies; an added unit has no canonical home and is refused inbound |
| `Adjustment.totals` `fee` (restocking fee kept, >= 0), `total` (money back, negative) | `adjustments[].totals[]` | UCP requires `fee` >= 0 and allows a negative `total` |
| `Adjustment.reason` (Pay's code) | `adjustments[].description` | a description that is not a known code comes in as untrusted text, never as a reason |
| `Adjustment.decisionId`, `Adjustment.paymentRef` | `adjustments[]["ai.foyu.decision_id"]`, `["ai.foyu.payment_ref"]` | reverse-domain extension fields; for an exchange, the replacement's decision and charge |

An exchange's replacement is its own FOYU Pay charge (`paymentRef`); it is not added to the UCP order's
`line_items` (an order edit), which FOYU-PAY's mapping suggests. That is left for when Bridge tracks replacement
orders.

Conformance: `fixtures/samples/ucp/order-returns.json` (a return with a restocking fee, a pending exchange and a
refund) runs through the UCP suites: schema (sample and adapter output against the pinned UCP `order.json`),
canonical validity and round trip. `test/fuzz-adapters.test.ts` fuzzes the order and return-request parsers.

## ACP (2026-04-17)

ACP defines `Order.adjustments[]` (refund, return, exchange,...) delivered in `order_update` webhooks, and no request
for a return. Bridge maps every adjustment into the webhook's order (`packages/adapters/acp/src/webhook.ts`
`orderEvent`, `adjustmentOut`): `line_items` with positive quantities, `amount` = money credited to the buyer (the
negated canonical total), `currency` lower case, `reason` = Pay's code. Schema-valid against ACP's `$defs/Order`
(`test/returns.test.ts`). An ACP agent reads returns; it cannot ask for one through ACP.

## Not done

- No sweeper for a return left `pending` without a Pay reference (a crash between the write-ahead record and Pay's
  answer): the agent's retry with the same key finishes it. The order sweeper does not look at adjustments.
- The exactly-once harness does not drive returns yet; their idempotency rests on Pay's key and the unit tests.
- The replacement of an exchange is not its own canonical order.
- FOYU Pay's restocking-fee policy and return window live in Pay's merchant policy; Bridge does not show them.

---
Source: https://foyu.ai/docs/bridge/protocols/returns/
