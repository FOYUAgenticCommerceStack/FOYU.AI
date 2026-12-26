# Python SDK

`foyu-magister-client` is a small client for the [REST API](https://foyu.ai/docs/magister/reference/rest/) with no dependencies. It needs Python
3.11 or later. A test fails if the API gains a route this client does not cover, so the two cannot drift.

## Install

The client comes with the Magister repository, which is open by invitation:
[join the waiting list](https://foyu.ai/business/developers/register-interest).

```bash
git clone https://github.com/FOYUAgenticCommerceStack/foyu-magister.git
pip install ./foyu-magister/sdk-public/python
```

## A first order

This runs as it is against a sandbox on your machine (`pnpm serve` in the Magister repository). An Ed25519 key made
on the spot stands in for the shopper's passkey; signing with it needs `pip install cryptography`.

```python
import base64
import json
import os
import secrets
from datetime import datetime, timezone

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from magister_client import MagisterClient, MagisterError

client = MagisterClient(
    os.environ.get("FOYU_MAGISTER_URL", "http://localhost:8080"),
    os.environ.get("FOYU_MAGISTER_KEY", "test_shopper_ana"),
)

# The shopper's key, and a signature over the canonical JSON of a body (keys sorted at every level, no spaces).
shopper = "did:foyu:shopper:ana"
verification_method = f"{shopper}#sdk-{secrets.token_hex(4)}"
private_key = Ed25519PrivateKey.generate()

def sign_body(body):
    text = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    signature = base64.b64encode(private_key.sign(text.encode())).decode()
    return {"body": body, "verificationMethod": verification_method, "signature": signature}

x = base64.urlsafe_b64encode(private_key.public_key().public_bytes_raw()).decode().rstrip("=")
client.register_key({"verificationMethod": verification_method, "publicKeyJwk": {"kty": "OKP", "crv": "Ed25519", "x": x}})

# What the shopper's agent may do: running shoes, SGD 500 an order at most, no tap under SGD 200.
mandate_id = f"mnd_{secrets.token_hex(4)}"
client.create_mandate(sign_body({
    "id": mandate_id,
    "principal": shopper,
    "agent": "did:foyu:agent:ana-assistant",
    "scope": {"categories": ["footwear"]},
    "limits": [
        {"kind": "per_order", "max": {"amountMinor": 50_000, "currency": "SGD"}},
        {"kind": "auto_approve_below", "max": {"amountMinor": 20_000, "currency": "SGD"}},
    ],
    "validFrom": "2026-01-01T00:00:00.000Z",
    "validTo": "2030-12-31T00:00:00.000Z",
}))

proposals = client.create_intent({"mandateId": mandate_id, "intent": "running shoes size 43"})["proposals"]
order = client.create_order({"proposalId": proposals[0]["id"]})
print(order["id"], order["decision"]["outcome"], order["state"])
```

An order that asks waits for the shopper. Their approval is a signature over that exact cart:

```python
if order["awaitingApproval"]:
    order = client.approve_order(order["id"], {"signed": sign_body({
        "orderId": order["id"],
        "cartHash": order["decisionToken"]["body"]["cartHash"],
        "approvedAt": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
    })})
```

## Client options

| Argument | What it does | Default |
|---|---|---|
| `base_url` | Where Magister answers | required |
| `api_key` | Sent as `Authorization: Bearer <key>` | required |
| `retries` | Retries on 429, 408, 5xx and network errors, waiting longer each time and honouring `Retry-After` | `2` |
| `timeout` | Time limit for one request, in seconds | `15.0` |

Every `POST` carries an `Idempotency-Key`. Methods that send a `POST` take an optional `key`: pass the same key
again and Magister returns the first answer instead of doing the work twice.

## Errors

Any answer that is not 2xx raises `MagisterError`. `status` is the HTTP status, `problem` is the RFC 9457 body,
and `kind` is the last part of the problem type, for example `policy-denied`.

```python
later = client.create_intent({"mandateId": mandate_id, "intent": "running shoes size 43"})
client.revoke_mandate(mandate_id)  # the shopper takes the mandate back
try:
    client.create_order({"proposalId": later["proposals"][0]["id"]})
except MagisterError as e:
    if e.kind == "policy-denied":
        print(e.problem.get("detail"))  # mandate revoked
    else:
        raise
```

## Methods

| Area | Methods |
|---|---|
| Keys and mandates | `register_key`, `create_mandate`, `get_mandate`, `revoke_mandate` |
| Intents and proposals | `create_intent`, `create_basket`, `get_intent`, `get_proposal`, `decide`, `approve_proposal` |
| Orders | `create_order`, `list_orders`, `get_order`, `approve_order`, `advance_order`, `record_delivery_event`, `cancel_order`, `refund_order`, `create_order_return`, `get_evidence`, `get_order_payment`, `get_order_receipt`, `get_order_file`, `add_order_part`, `get_shopper_rewards`, `send_dispute_evidence` |
| Pools | `create_pool`, `get_pool`, `join_pool`, `close_pool`, `submit_pool_bid`, `get_pool_award` |
| Procurement | `create_rfq`, `get_rfq`, `counter_rfq`, `accept_rfq`, `decline_rfq`, `replay_rfq` |
| Agents | `register_agent`, `get_agent`, `certify_agent`, `revoke_agent` |
| Webhooks and safety | `create_webhook`, `list_webhooks`, `delete_webhook`, `pause_all` |
| Stores | `register_store`, `list_stores`, `get_store`, `update_store`, `get_store_metrics` |
| Standing orders | `create_standing_order`, `list_standing_orders`, `get_standing_order`, `set_standing_order_status`, `run_standing_order`, `get_limits` |
| Sandbox | `get_sandbox_cases`, `run_sandbox`, `get_sandbox_run` |
| Protocols | `decide_cart`, `decide_tool_write`, `cart_paid`, `mcp`, `get_protocols` |
| Discovery | `agent_card`, `jwks`, `revocations`, `health`, `version`, `readiness` |

Each method maps to one route in the [REST API](https://foyu.ai/docs/magister/reference/rest/) and returns the decoded JSON answer.

---
Source: https://foyu.ai/docs/magister/reference/python/
