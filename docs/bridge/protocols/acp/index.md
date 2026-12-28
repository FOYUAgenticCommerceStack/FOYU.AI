# ACP door

**Pinned:** ACP folder `spec/2026-04-17` at commit `7fdd78d` (no release tag). Adapter: `packages/adapters/acp`. Routes: `apps/bridge-edge/src/doors/acp.ts`.

ACP traffic becomes FOYU orders that pass FOYU Magister's policy engine and are paid through FOYU Pay. Nothing is live with any assistant until partners sign.

## Discovery and identity
`GET /m/{merchant}/.well-known/acp.json` names the seller endpoint `/acp/{merchant}`.
- Agents send an OAuth bearer token from `POST /oauth/token` (client credentials with `private_key_jwt`). No token gives 401 (G4).
`API-Version`, when sent, must be `2026-04-17`.

## Routes
| Route | Notes |
|---|---|
| `POST /acp/{m}/checkout_sessions` | Items and quantities only. Prices come from the merchant's catalogue |
| `GET`, `POST /acp/{m}/checkout_sessions/{id}` | Read or update |
| `POST …/{id}/complete` | Needs `Idempotency-Key`. A retry returns the same session and never makes a second order |
| `POST …/{id}/cancel` | Cancel |
| `POST /acp/{m}/agentic_commerce/delegate_payment` | Always refused: card data goes to FOYU Pay's payment partner, never to Bridge (G2) |

## The requests
Open a session with items and quantities:

```http
POST /acp/m_demo_grocer/checkout_sessions
Authorization: Bearer <access token>
Content-Type: application/json

{ "line_items": [{ "item": { "id": "sku-oat-1l" }, "quantity": 2 }], "currency": "usd" }
```

The answer holds the session's `id`, the priced lines and the totals. Complete it with a payment token:

```http
POST /acp/m_demo_grocer/checkout_sessions/<id>/complete
Authorization: Bearer <access token>
Content-Type: application/json
Idempotency-Key: order-1042
FOYU-End-User: shopper-77

{
  "payment_data": {
    "handler_id": "foyu_pay_spt",
    "instrument": { "type": "card", "credential": { "type": "spt", "token": "spt_1TestOnlyAbCdEf123456" } }
  }
}
```

| Header | When |
|---|---|
| `Idempotency-Key` | Always on complete. One key names one order |
| `FOYU-End-User` | Your own id for the shopper, so Bridge finds the limits that shopper signed for your assistant. Not an email or a real name |
| `FOYU-Mandate-Id` | Only when you hold a mandate that is not from a link, such as `mdt_demo_1` on a local Bridge |
| `FOYU-Repeat-Of` | Only to buy the same basket again on purpose: the id of the finished order ([the order path](https://foyu.ai/docs/bridge/protocols/order-path/#buying-the-same-basket-again)) |

`own-assistant.mjs` in [the examples](https://foyu.ai/docs/bridge/examples/) sends these requests.

## Rules
`metadata` is refused on create, update and complete. It is free text and could reach policy (G6).
- Payment is a Stripe SPT (`spt_…`). A card number is refused (G2), and so is any other token: FOYU Pay cannot charge it, and never takes the shopper's saved method in its place.
- ACP uses lowercase currency codes and canonical uses uppercase; the adapter converts both ways.
- Order webhooks are signed `Merchant-Signature: t=…,v1=<hex HMAC-SHA256 of "t.body">`, with a five-minute window.

## Status map
| ACP | Canonical order state |
|---|---|
| not_ready_for_payment, incomplete | incomplete |
| requires_escalation, authentication_required, pending_approval | needs_shopper (`continue_url` is the shopper's approval link) |
| ready_for_payment | ready |
| complete_in_progress, in_progress | placing |
| completed | placed |
| canceled, expired | cancelled |

---
Source: https://foyu.ai/docs/bridge/protocols/acp/
