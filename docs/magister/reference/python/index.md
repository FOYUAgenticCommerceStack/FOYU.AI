# Python SDK

`foyu-magister-client` is a small client for the [REST API](https://foyu.ai/docs/magister/reference/rest/) with no dependencies. It needs Python
3.11 or later. A test fails if the API gains a route this client does not cover, so the two cannot drift.

## Install

The client comes with the Magister repository, which is open by invitation:
[ask for access](https://foyu.ai/business/developers/register-interest).

```bash
git clone https://github.com/FOYUAgenticCommerceStack/foyu-magister.git
pip install ./foyu-magister/sdk-public/python
```

## Create a client

```python
from magister_client import MagisterClient, MagisterError

client = MagisterClient("http://localhost:8080", "test_shopper_ana")

mandate_id = "mnd_..."  # the mandate your shopper signed: see the guide "Place an order"
result = client.create_intent({"mandateId": mandate_id, "intent": "running shoes size 43"})
order = client.create_order({"proposalId": result["proposals"][0]["id"]})
```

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
try:
    client.approve_order(order_id, approval)
except MagisterError as e:
    if e.kind == "policy-denied":
        print(e.problem.get("detail"))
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
