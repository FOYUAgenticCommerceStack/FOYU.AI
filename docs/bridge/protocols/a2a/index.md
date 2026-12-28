# A2A door

**Pinned:** A2A v1.0.1 (protocol version 1.0), JSON-RPC binding. Adapter: `packages/adapters/a2a`. Routes: `apps/bridge-edge/src/doors/a2a.ts`.

## Discovery
`GET /.well-known/agent-card.json` returns FOYU's agent card, signed with Bridge's Ed25519 key (detached JWS over the card's canonical JSON; the key is in `/.well-known/jwks.json`).

## Identity (G4)
`securitySchemes.foyu_oauth`: client credentials with a signed client assertion at `/oauth/token`. Every `/a2a` call needs the bearer token.

## Methods
| Method | What Bridge does |
|---|---|
| `SendMessage` with a `application/vnd.foyu.cart+json` data part | Places the order; returns `{ task }` |
| `SendMessage` with text | Searches; returns `{ message }` with a `application/vnd.foyu.search+json` part |
| `GetTask`, `CancelTask` | Reads or cancels the caller's own order |
| `GetExtendedAgentCard` | Returns the signed card |
| Streaming and push methods | Error -32004 (not supported) |

Mandate id and idempotency key travel in the message metadata under the FOYU extension `https://foyu.ai/a2a/ext/commerce/v1` as `mandateId` and `idempotencyKey`.

## The requests
Search with text:

```http
POST /a2a
Authorization: Bearer <access token>
Content-Type: application/json

{
  "jsonrpc": "2.0", "id": 1, "method": "SendMessage",
  "params": { "message": { "messageId": "msg-1", "role": "ROLE_USER", "parts": [{ "text": "oat milk" }] } }
}
```

Place an order with a cart. The cart is the whole object that `create_cart` returned over [MCP](https://foyu.ai/docs/bridge/protocols/mcp/):

```http
POST /a2a
Authorization: Bearer <access token>
Content-Type: application/json
FOYU-End-User: shopper-77

{
  "jsonrpc": "2.0", "id": 2, "method": "SendMessage",
  "params": { "message": {
    "messageId": "msg-2",
    "role": "ROLE_USER",
    "parts": [{ "mediaType": "application/vnd.foyu.cart+json", "data": { "...": "the cart" } }],
    "metadata": { "https://foyu.ai/a2a/ext/commerce/v1": { "idempotencyKey": "order-1042" } }
  } }
}
```

`FOYU-End-User` is your own id for the shopper, so Bridge finds the limits that shopper signed for your assistant.
`mandateId` in the metadata is only for a mandate that is not from a link, such as `mdt_demo_1` on a local Bridge.
`repeatOf` in the metadata, or the header `FOYU-Repeat-Of`, buys the same basket again on purpose
([the order path](https://foyu.ai/docs/bridge/protocols/order-path/#buying-the-same-basket-again)).
`own-assistant.mjs` in [the examples](https://foyu.ai/docs/bridge/examples/) sends the order.

## Task states
| Order state | Task state |
|---|---|
| placed | TASK_STATE_COMPLETED |
| needs_shopper | TASK_STATE_AUTH_REQUIRED |
| ready, placing | TASK_STATE_WORKING |
| cancelled | TASK_STATE_CANCELED (TASK_STATE_REJECTED when policy denied) |

---
Source: https://foyu.ai/docs/bridge/protocols/a2a/
