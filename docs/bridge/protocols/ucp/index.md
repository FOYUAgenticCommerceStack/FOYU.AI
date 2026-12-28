# UCP door

**Pinned:** UCP v2026-08-25, REST transport. Adapter: `packages/adapters/ucp`. Routes: `apps/bridge-edge/src/doors/ucp.ts`.

## Discovery
Each FOYU merchant has a business profile at `/m/{merchant}/.well-known/ucp`. It names the shopping service (`/ucp/{merchant}`), the checkout and catalog capabilities, the AP2 mandate capability, the FOYU Pay payment handler (`ai.foyu.pay`, test mode) and the ES256 key that signs checkouts.

## Identity (G4)
Every request is signed with RFC 9421 HTTP Message Signatures and names the agent's profile in `UCP-Agent: profile="https://…/.well-known/ucp"`. Covered: `@method`, `@authority`, `@path`, `ucp-agent`, and `content-digest` (RFC 9530) when there is a body. A nonce is required; a replay is refused. Bridge only reads profiles that are registered in test mode; it never fetches an arbitrary URL.

## Routes
| Route | Notes |
|---|---|
| `POST /ucp/{m}/catalog/search`, `/catalog/lookup` | Search and lookup |
| `POST /ucp/{m}/checkout-sessions` | Agent sends items and quantities; prices come from the merchant |
| `GET`, `PUT /ucp/{m}/checkout-sessions/{id}` | Read or change |
| `POST …/{id}/complete` | Needs `Idempotency-Key`. Optional `ap2.checkout_mandate` |
| `POST …/{id}/cancel` | Cancel |

## The requests
Create a checkout with items and quantities:

```http
POST /ucp/m_demo_grocer/checkout-sessions
UCP-Agent: profile="https://agent.example/.well-known/ucp"
Content-Type: application/json
Content-Digest: sha-256=:<digest of the body>:
Signature-Input: sig1=("@method" "@authority" "@path" "ucp-agent" "content-digest");keyid="agent-key-1";alg="ed25519";created=<now>;nonce="<new each time>"
Signature: sig1=:<signature>:

{ "line_items": [{ "item": { "id": "sku-oat-1l" }, "quantity": 2 }] }
```

Complete it with the same signing headers and an `Idempotency-Key`. The body holds a payment token, the shopper's AP2
checkout mandate, or both:

```json
{
  "payment": { "instruments": [{ "credential": { "token": "spt_1TestOnlyAbCdEf123456" } }] },
  "ap2": { "checkout_mandate": "<SD-JWT presentation>" }
}
```

Without a mandate, send `FOYU-End-User` (your own id for the shopper), so Bridge finds the limits that shopper signed for
your assistant. `FOYU-Repeat-Of` buys the same basket again on purpose ([the order path](https://foyu.ai/docs/bridge/protocols/order-path/#buying-the-same-basket-again)).
`pnpm demo:six-doors` signs and sends these requests; the code is in `demo/six-doors.ts`.

## Status map
| UCP | Canonical order state |
|---|---|
| incomplete | incomplete |
| requires_escalation | needs_shopper (`continue_url` is the shopper's approval link) |
| ready_for_complete | ready |
| complete_in_progress | placing |
| completed | placed |
| canceled | cancelled |

The payment token is a Stripe shared payment token (`spt_…`). A card number is refused (G2), and so is any other token:
FOYU Pay cannot charge it, and never takes the shopper's saved method in its place. So is a request with two tokens, or
with a credential that has no `token`, or with the token anywhere else, such as in the request that creates the checkout. Send no credential to pay with the saved method.

`order.id` is the confirmation number. `FOYU-Repeat-Of` takes it as it is.

---
Source: https://foyu.ai/docs/bridge/protocols/ucp/
