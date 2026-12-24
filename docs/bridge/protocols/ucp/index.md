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

## Status map
| UCP | Canonical order state |
|---|---|
| incomplete | incomplete |
| requires_escalation | needs_shopper (`continue_url` is the shopper's approval link) |
| ready_for_complete | ready |
| complete_in_progress | placing |
| completed | placed |
| canceled | cancelled |

Payment tokens are opaque; a card number is refused (G2).

---
Source: https://foyu.ai/docs/bridge/protocols/ucp/
