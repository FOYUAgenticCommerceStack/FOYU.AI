# FOYU Pay status callback: the contract Pay calls

FOYU Bridge is FOYU's reach into every assistant: outside agents' traffic becomes FOYU orders that pass FOYU
Magister's policy engine and are paid through FOYU Pay with FOYU's take rate.

**Status: test mode.** Built in Bridge on 2 Dec 2026. FOYU Pay does not send these callbacks yet; this page
is what it needs to send them. Code: `apps/bridge-edge/src/commerce/pay-callback.ts` (checks),
`apps/bridge-edge/src/doors/pay-status.ts` (route), `OrderPath.paymentUpdate` and `OrderPath.returnUpdate`
(effects). Tests: `test/pay-callback.test.ts`, `test/returns.test.ts`.

## Why

FOYU Pay answers some instructions `pending` (its partner has not decided yet). Bridge then holds the order as
`placing`. When the partner decides, Pay tells Bridge, and the order becomes `placed` or `cancelled`. The same holds
for a return or refund Pay answered `pending`. Bridge only records what Pay says. It never moves money and never
decides (CLAUDE.md rule 2).

## Request

`POST {BRIDGE_PUBLIC_URL}/bridge/v1/pay/status`, `Content-Type: application/json`. No bearer token: the signature is
the authentication. The body is one signed envelope, the same shape as Magister's decision tokens:

```json
{
  "body": {
    "type": "foyu.pay.status/1",
    "eventId": "evt_01JEXAMPLE0001",
    "audience": "did:foyu:bridge",
    "kind": "payment",
    "orderId": "ord_4f0c1b2a9e7d6c5b4a3f2e1d",
    "instructionId": "pi_test_17",
    "policyDecisionId": "pd_8a7b6c5d4e3f2a1b",
    "status": "sent_to_partner",
    "occurredAt": "2026-12-02T08:00:05.000Z"
  },
  "verificationMethod": "did:foyu:pay#status-key-1",
  "signature": "<base64 Ed25519 signature over canonicalJson(body)>"
}
```

| Field | Rule |
|---|---|
| `type` | `foyu.pay.status/1` |
| `eventId` | Pay's event id, 8 to 128 of `A-Z a-z 0-9 _ . : -`. Unique per event; a redelivery keeps it |
| `audience` | `did:foyu:bridge`. A callback signed for any other audience is refused |
| `kind` | `payment` (a charge Pay answered `pending`) or `return` (a return, exchange or refund Pay answered `pending`) |
| `orderId` | The Bridge order id Pay was given as `orderId` on `POST /pay/v1/charges` |
| `instructionId` | Pay's instruction (charge) id for that order |
| `policyDecisionId` | The Magister decision id the charge was made under. Must equal the order's decision |
| `status` | `payment`: `sent_to_partner`, `rejected` or `pending`. `return`: `completed`, `failed` or `pending` |
| `returnKey` | `return` only: the Idempotency-Key Bridge sent for the return (see `returns.md`) |
| `occurredAt` | RFC 3339 UTC. Must be within five minutes of Bridge's clock |

No other field is accepted, in the envelope or in the body. Identifiers, codes and times only (G6).

Signature: Ed25519 over `canonicalJson(body)` (keys sorted, no spaces; `packages/canonical/src/hash.ts`), base64.
`verificationMethod` must start with `did:foyu:pay#` and name a key in Pay's key directory:
`PAY_STATUS_PUBLIC_KEY_PEM_B64`: Pay's Ed25519 public key as a base64 PEM (verification method
  `did:foyu:pay#status-key-1`); or
`PAY_KEYS_URL`: Pay's JWKS. Bridge takes only `OKP`/`Ed25519` keys with `"foyu:use": "payment-status"`; `kid` is
  the full verification method. A key Bridge does not hold makes it read the JWKS again (at most once a minute), so
  Pay can rotate by publishing the new key first.
With the test double of Pay (no `PAY_URL`), Bridge checks the double's own key (`PayDouble.statusCallback`). With a
real Pay and neither setting, every callback is refused.

## Answers

| Status | `error` | Meaning | Pay should |
|---|---|---|---|
| 200 | - | Recorded. `{ ok, duplicate, order: { id, state, payment }, adjustment? }`. `duplicate: true` when this `eventId` was already seen in the window; nothing changed | Stop delivering |
| 400 | `invalid_request` | The envelope or body breaks the contract above (the message never echoes the input) | Fix and send a new event |
| 401 | `unsigned`, `invalid_signature`, `wrong_audience`, `stale`, `keys_unavailable` | Not authenticated, not for Bridge, outside the five-minute window, or Bridge could not read Pay's keys | Re-sign with a fresh `occurredAt` (same `eventId`) and deliver again |
| 404 | `not_found` | No such order (or return) at Bridge | Stop; raise it with FOYU |
| 409 | `idempotency_conflict` (`retry: true`) | Bridge has not recorded the payment (or return) yet: Pay's callback overtook Bridge's own save | Deliver again with back-off |
| 422 | `not_allowed` | The instruction, decision id or return key does not match the order | Stop; raise it with FOYU |

## Guarantees (and the tests that prove them)

| Guarantee | Test |
|---|---|
| A signed callback settles a `placing` order once; the same callback again answers `duplicate: true` and writes no second `order.placed` | `test/pay-callback.test.ts` "a signed callback settles..." |
| Order does not matter: stale `pending`, a late `rejected` after `placed`, a second event id with the same content change nothing | "reordered callbacks..." |
| `rejected` cancels a `placing` order; a later `sent_to_partner` cannot revive it | "a rejected callback cancels..." |
| Unsigned, forged (wrong key under Pay's id), tampered (body changed after signing), signed by another service: 401, nothing recorded | "refuses an unsigned callback..." |
| Replay protection: wrong audience, `occurredAt` more than five minutes old or ahead: 401 | "is replay-protected..." |
| Bound to the order's instruction and original decision id; not yet recorded is 409 so Pay retries | "is bound to the order..." |
| Duplicates and reordering under crashes and two instances, at scale | `test/exactly-once.test.ts` and `docs/proof/exactly-once.md` (the harness's webhooks call the same `paymentUpdate`) |

## Limits

- The window of seen event ids is kept per Bridge instance, in memory. A replay of a captured callback to another
  instance inside the five-minute window passes the signature check, but it can only repeat what Pay already said:
  `paymentUpdate` and `returnUpdate` are idempotent and order-insensitive, so it changes nothing.
- FOYU Pay does not send this callback yet, and Pay publishes no JWKS for it yet (FOYU-PAY has partner webhooks
  inbound only). Until it does, `pending` orders settle only through this route in tests.

---
Source: https://foyu.ai/docs/bridge/protocols/pay-callback/
