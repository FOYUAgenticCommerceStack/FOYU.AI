# Using the FOYU Magister API

The full reference is `openapi/magister.v1.yaml` (OpenAPI 3.1). Clients: `sdk/typescript`, `sdk/python`.

## Start it

```bash
docker compose up            # http://localhost:8080, three fictional demo stores
./scripts/smoke.sh           # health, signed agent card, authentication, listing orders
```

Sandbox API keys are in `compose.yaml` (`MAGISTER_API_KEYS`). Replace them for anything but a local demo.

## Every call

`Authorization: Bearer <api key>`. The key fixes your role, your cell and, for an agent, its agent id.
  Nothing in a request body can change them.
`Idempotency-Key` on every POST. The same key with the same body replays the first answer, with
  `Idempotent-Replayed: true`. The same key with a different body is refused (422).
- Errors are RFC 9457 problems. Branch on `type`, for example
  `https://foyu.ai/problems/policy-denied`, never on `detail`.
`429` carries `Retry-After`. Limits apply per mandate, agent, partner and merchant.

## A shopper's first order

`node examples/guides/place-an-order.mjs` runs these calls start to finish with its own key, mandate and ids
([the guide](https://foyu.ai/docs/magister/guides/place-an-order/) explains each one). The shape of each call:

```bash
B=http://localhost:8080/magister/v1
K="authorization: Bearer test_shopper_ana"
I="idempotency-key: $(date +%s)-$RANDOM"

# 1. Register the shopper's public key, then store the mandate they signed with it.
curl -s "$B/keys" -H "$K" -H "$I" -H 'content-type: application/json' \
  -d '{"verificationMethod":"did:foyu:shopper:ana#passkey-1","publicKeyJwk":{"kty":"OKP","crv":"Ed25519","x":"..."}}'

# 2. Ask for proposals.
curl -s "$B/intents" -H "$K" -H "idempotency-key: $(date +%s)-$RANDOM" -H 'content-type: application/json' \
  -d '{"mandateId":"<your mandate>","intent":"running shoes size 43"}'

# 3. Place one. The answer says whether it went through or needs a tap.
curl -s "$B/orders" -H "$K" -H "idempotency-key: $(date +%s)-$RANDOM" -H 'content-type: application/json' \
  -d '{"proposalId":"prop_..."}'
```

An order whose decision was `ask` has `awaitingApproval: true`. The shopper approves it with a passkey
or, in the sandbox, with a signed body:

```json
{ "signed": { "body": { "orderId": "ord_...", "cartHash": "<64 hex>", "approvedAt": "2026-11-25T04:00:00.000Z" },
              "verificationMethod": "did:foyu:shopper:ana#passkey-1", "signature": "<base64>" } }
```

The cart hash binds the approval to that exact cart, so a changed cart invalidates it.

## Why an order asked instead of going through

The policy engine gives its reasons. Common ones, all from the shopper's own mandate:

| Reason | What it means |
|---|---|
| `new merchant for this shopper` | First order at this store. Since 29 Nov 2026 it never asks on its own: it is added only when another reason already asks, so one tap covers both. |
| `auto-approve is off` | The mandate has no `auto_approve_below` limit, so nothing goes through untapped. |
| `at or above the auto-approve limit of ...` | Over the ceiling the shopper signed. |
| `over the per-order limit of ...` | Over a `per_order` limit. |
| `price rose since last order` | Dearer than the last order of the same item at that store. |
| `listing text contained instructions; shopper should look` | The listing tried to give instructions (G6). It never reaches the policy engine. |

`deny` is different: a revoked or expired mandate, a category or merchant outside the mandate, an excluded
merchant, a failed authenticity check, or the kill switch. A denied order never reaches FOYU Pay.

## Webhooks

`POST /magister/v1/webhooks` returns a signing secret once. Each delivery carries

```
Foyu-Signature: t=<unix seconds>,v1=<hex HMAC-SHA256 of "<t>.<raw body>">
```

Check it with the raw body, reject a timestamp more than 5 minutes old, and answer 2xx. Deliveries retry up
to 8 times with exponential backoff. [Listen for order events](https://foyu.ai/docs/magister/guides/webhooks/) has the check in Node and Python.

## Evidence

`GET /magister/v1/orders/{id}/evidence` returns the signed decision, the decision token, the approval, every
event for that order, the Merkle root of those events, the chain head and whether the chain verifies. The
target is under 60 seconds; in practice it answers in milliseconds.

---
Source: https://foyu.ai/docs/magister/api/
