# Python SDK

`foyu_pay` is a client for the [REST API](https://foyu.ai/docs/pay/reference/rest/) that uses only the standard library (Python 3.9 or later). It
is generated from the OpenAPI file (`pnpm gen`), and CI fails if it is out of date.

## Install

The client comes with the Pay repository, which is open by invitation:
[join the waiting list](https://foyu.ai/business/developers/register-interest).

```bash
git clone https://github.com/FOYUAgenticCommerceStack/foyu-pay.git
pip install ./foyu-pay/sdk-public/python
```

## Create a client

```python
import os
from foyu_pay import FoyuPayClient, FoyuPayError

pay = FoyuPayClient(
    os.environ.get("FOYU_PAY_URL", "http://localhost:8080"),
    api_key=os.environ.get("FOYU_PAY_KEY", "local_demo_shopper_key"),
)

quote = pay.create_fee_quote({
    "merchant": "demo-shoes",
    "total": {"amountMinor": 15900, "currency": "SGD"},
})
print(quote["feeQuote"]["lines"])
```

This runs as it stands against the sandbox: `pnpm build && node scripts/sandbox.mjs` in the Pay repository starts it with
[its two keys](https://foyu.ai/docs/pay/guides/accept-a-payment/#keys).

| Argument | What it does | Default |
|---|---|---|
| `base_url` | Where FOYU Pay answers | required |
| `api_key` | Sent as `Authorization: Bearer <key>` | `None` |
| `timeout` | Time limit for one request, in seconds | `30.0` |

Every method that sends a `POST` sends an `Idempotency-Key` (a new UUID unless you pass `idempotency_key=`). Send
the same key again and Pay returns the first answer instead of doing the work twice.

## Take a first payment

A charge needs signed evidence. On your machine a stand-in signs it; in FOYU's own flows FOYU ID and FOYU Magister do.

```python
import json
import urllib.request

evidence = os.environ.get("FOYU_PAY_EVIDENCE_URL", "http://localhost:8090")
wanted = {"merchant": "demo-shoes", "amountMinor": 15900, "currency": "SGD", "approval": "passkey_tap"}
request = urllib.request.Request(
    f"{evidence}/sim/v1/orders",
    data=json.dumps(wanted).encode(),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(request) as answer:
    order = json.load(answer)

created = pay.create_charge(order["charge"])
charge_id = created["instruction"]["id"]
print(charge_id, created["charge"]["status"])  # authorised: held until the goods ship
```

[Accept a payment](https://foyu.ai/docs/pay/guides/accept-a-payment/) goes on from here to the delivery proof and the capture.

## Errors

Any HTTP error raises `FoyuPayError`. `status` is the HTTP status and `problem` is the RFC 9457 body.

```python
try:
    pay.capture_charge(charge_id)
except FoyuPayError as e:
    if e.status == 409:
        print("held: Pay captures when a signed delivery proof arrives")
    else:
        raise
```

## Check a webhook

```python
from foyu_pay import verify_webhook

def receive(secret: str, raw_body: bytes, headers: dict) -> int:
    """The HTTP status to answer. secret: the answer when you registered the endpoint."""
    return 200 if verify_webhook(secret, raw_body, headers.get("FOYU-Signature", "")) else 400
```

Anything older than five minutes (`tolerance=300`) is refused.

## Methods

| Method | Route | What it does |
|---|---|---|
| `health` | `GET /healthz` | Liveness and readiness |
| `ready` | `GET /readyz` | Readiness: the database answers and the key directory is loaded (same checks as /healthz) |
| `get_version` | `GET /v1/version` | Git commit, build time, package and API version, pinned contract hash and mode |
| `get_open_api` | `GET /pay/v1/openapi.json` | This document |
| `list_signing_keys` | `GET /pay/v1/keys` | Public keys that verify FOYU Pay's signed records (active and retired) |
| `create_fee_quote` | `POST /pay/v1/fee-quotes` | Preview every fee before authorisation |
| `list_charges` | `GET /pay/v1/charges` | List this tenant's charges |
| `create_charge` | `POST /pay/v1/charges` | Instruct the partner to authorise a charge |
| `get_charge` | `GET /pay/v1/charges/{id}` | Get a charge |
| `confirm_charge` | `POST /pay/v1/charges/{id}/confirm` | After 3-D Secure: ask the partner whether the shopper finished |
| `capture_charge` | `POST /pay/v1/charges/{id}/capture` | Capture an authorised charge |
| `void_charge` | `POST /pay/v1/charges/{id}/void` | Void an authorisation |
| `create_refund` | `POST /pay/v1/refunds` | Refund all or part of a captured charge |
| `list_returns` | `GET /pay/v1/charges/{id}/returns` | Returns and exchanges on a charge, with its order lines |
| `create_return` | `POST /pay/v1/charges/{id}/returns` | Return lines of a captured charge: refund their value less any restocking fee |
| `create_exchange` | `POST /pay/v1/charges/{id}/exchanges` | Exchange lines: charge the replacement under the same mandate, then refund the lines (needs refunds:write and charges:write) |
| `list_disputes` | `GET /pay/v1/disputes` | Disputes on this tenant's charges |
| `get_dispute` | `GET /pay/v1/disputes/{id}` | Get a dispute by its partner id |
| `get_evidence_pack` | `GET /pay/v1/disputes/{id}/evidence-pack` | Preview the evidence pack FOYU would send for this dispute |
| `submit_dispute_evidence` | `POST /pay/v1/disputes/{id}/evidence` | Build the evidence pack and submit it through the partner's dispute API now |
| `get_signed_receipt` | `GET /pay/v1/receipts/{id}/signed` | Signed receipt of a completed order: what was asked, decided, charged and refunded, with its ledger entry hashes |
| `get_order_part` | `GET /pay/v1/receipts/{id}/order-part` | FOYU Pay's own signed part of the order file: what was captured and given back for this order and cart |
| `get_receipt` | `GET /pay/v1/receipts/{id}` | Get the receipt of a charge (by receipt or charge id) |
| `list_ledger` | `GET /pay/v1/ledger` | Ledger entries for this tenant's mandates |
| `get_ledger_proof` | `GET /pay/v1/ledger/entries/{id}/proof` | Merkle inclusion proof of a ledger entry in its day's root |
| `list_ledger_anchors` | `GET /pay/v1/ledger/anchors` | Daily signed Merkle anchors of the ledger, in chain order |
| `list_webhook_endpoints` | `GET /pay/v1/webhook-endpoints` | List webhook endpoints |
| `create_webhook_endpoint` | `POST /pay/v1/webhook-endpoints` | Register an https endpoint for events (the secret is shown once) |
| `delete_webhook_endpoint` | `DELETE /pay/v1/webhook-endpoints/{id}` | Disable a webhook endpoint |
| `list_events` | `GET /pay/v1/events` | Events for this tenant (the same ones webhooks deliver) |
| `submit_proof` | `POST /pay/v1/proofs` | Apply a signed delivery proof: capture on shipment, refund on non-delivery |
| `reauthorise_charge` | `POST /pay/v1/charges/{id}/reauthorise` | Re-authorise a held charge as a merchant-initiated transaction under its mandate |
| `list_pools` | `GET /pay/v1/pools` | Pools this tenant opened |
| `create_pool` | `POST /pay/v1/pools` | Open a pool: members authorise on join, capture on fill, void on expiry (not used by FOYU Magister pools, which hold each member's own charge) |
| `get_pool` | `GET /pay/v1/pools/{id}` | Get a pool |
| `join_pool` | `POST /pay/v1/pools/{id}/members` | Join a pool with an authorised charge (not used by FOYU Magister pools) |
| `get_wallet` | `GET /pay/v1/wallet` | Mandate Wallet: mandates, orders, dividend grants and claims (no balance) |
| `list_dividends` | `GET /pay/v1/dividends` | Result Dividend grants, one by one (never a total) |
| `submit_price_observation` | `POST /pay/v1/price-observations` | Price-Guard: a Magister-signed lower price refunds the difference automatically |
| `list_claims` | `GET /pay/v1/claims` | Auto-Claims paid for the shopper (price drops, non-delivery, partial delivery) |
| `get_vault` | `GET /pay/v1/vault` | Commerce Vault with Merkle inclusion proofs |
| `export_vault` | `GET /pay/v1/vault/export` | Download the Commerce Vault as JSON |
| `list_trust_scores` | `GET /pay/v1/trust` | Trust Scores of every merchant and agent (partner risk signal only) |
| `get_merchant_trust` | `GET /pay/v1/trust/merchants/{id}` | A merchant's Trust Score (partner risk signal only) |
| `get_agent_trust` | `GET /pay/v1/trust/agents/{id}` | An agent's Trust Score (partner risk signal only) |
| `list_referrals` | `GET /pay/v1/referrals` | Referrals made with this key |
| `create_referral` | `POST /pay/v1/referrals` | Refer a new merchant (hook: referral.qualified after its first settled orders) |

---
Source: https://foyu.ai/docs/pay/reference/python/
