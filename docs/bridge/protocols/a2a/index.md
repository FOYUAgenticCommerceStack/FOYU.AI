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

## Task states
| Order state | Task state |
|---|---|
| placed | TASK_STATE_COMPLETED |
| needs_shopper | TASK_STATE_AUTH_REQUIRED |
| ready, placing | TASK_STATE_WORKING |
| cancelled | TASK_STATE_CANCELED (TASK_STATE_REJECTED when policy denied) |

---
Source: https://foyu.ai/docs/bridge/protocols/a2a/
