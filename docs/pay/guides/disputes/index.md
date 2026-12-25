# Handle disputes

When a shopper disputes a charge with their bank, the partner tells Pay, and Pay builds the evidence for you: the
shopper's signed mandates, Magister's decision, the delivery proof and the ledger entries for that order. Scopes:
`disputes:read` to follow a dispute, `disputes:write` to submit evidence.

## Run the whole guide

One script does every step, with new orders and new signed evidence on every run. Start Pay, then run it:

```bash
pnpm build && node scripts/sandbox.mjs       # http://localhost:8080, kept in memory, no Docker
node examples/guides/disputes.mjs   # in a second terminal
```

**The whole script: examples/guides/disputes.mjs**

```js
// Handle a dispute: the partner reports one, Pay builds the evidence, you submit it.
//   node examples/guides/disputes.mjs
// Needs Node 22 and FOYU Pay on this machine: pnpm build && node scripts/sandbox.mjs, or docker compose up.
import { createHmac, randomUUID } from "node:crypto";

const PAY = process.env.FOYU_PAY_URL ?? "http://localhost:8080";
// Stands in for FOYU ID and FOYU Magister on your machine: it signs new mandates, decisions and delivery proofs.
const EVIDENCE = process.env.FOYU_PAY_EVIDENCE_URL ?? "http://localhost:8090";
const KEYS = { shopper: "local_demo_shopper_key", merchant: "local_demo_merchant_key" };

// One API call. Every POST carries an Idempotency-Key. Give expect to name the status you want; else any 2xx.
async function pay(method, path, { as = "shopper", body, expect, key = randomUUID() } = {}) {
  const res = await fetch(PAY + path, {
    method,
    headers: {
      Authorization: `Bearer ${KEYS[as]}`,
      ...(method === "POST" ? { "Idempotency-Key": key } : {}),
      ...(body ? { "Content-Type": "application/json" } : {}),
    },
    ...(body ? { body: JSON.stringify(body) } : {}),
  });
  const answer = await res.json().catch(() => null);
  if (expect ? res.status !== expect : !res.ok) {
    throw new Error(`${method} ${path} answered ${res.status}: ${JSON.stringify(answer)}`);
  }
  return answer;
}

// Fresh signed evidence. A decision is valid for 60 seconds, so ask for it just before the call that uses it.
async function evidence(path, body) {
  const res = await fetch(EVIDENCE + path, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`${path} answered ${res.status}: ${await res.text()}`);
  return res.json();
}
const newOrder = (amountMinor, more = {}) =>
  evidence("/sim/v1/orders", { merchant: "demo-shoes", amountMinor, currency: "SGD", approval: "passkey_tap", ...more });

// An order that was charged and shipped, so its money is captured.
async function paidOrder(amountMinor) {
  const order = await newOrder(amountMinor);
  const { instruction, charge } = await pay("POST", "/pay/v1/charges", { body: order.charge });
  const { orderId, cartHash } = order;
  const proof = await evidence("/sim/v1/proofs", { orderId, cartHash, outcome: "shipped" });
  await pay("POST", "/pay/v1/proofs", { body: proof });
  return { id: instruction.id, partnerChargeId: charge.chargeId, mandateId: order.charge.mandateId };
}

const { id, partnerChargeId } = await paidOrder(12_000);

// Play the partner's part: a signed "dispute created" event, as Stripe would send it to Pay.
const disputeId = `du_${randomUUID().slice(0, 8)}`;
const now = Math.floor(Date.now() / 1000);
const event = JSON.stringify({
  id: `evt_${disputeId}`, type: "charge.dispute.created", livemode: false,
  data: { object: {
    id: disputeId, payment_intent: partnerChargeId, amount: 12_000, status: "needs_response",
    reason: "product_not_received", evidence_details: { due_by: now + 5 * 24 * 60 * 60 },
  } },
});
const v1 = createHmac("sha256", "whsec_local_test").update(`${now}.${event}`).digest("hex");
const sent = await fetch(`${PAY}/pay/v1/partner-events/stripe`, {
  method: "POST", headers: { "Content-Type": "application/json", "Stripe-Signature": `t=${now},v1=${v1}` }, body: event,
});
if (!sent.ok) throw new Error(`the partner event answered ${sent.status}: ${await sent.text()}`);

// List, read, preview the pack, submit it.
const { data } = await pay("GET", "/pay/v1/disputes", { as: "merchant" });
console.log(`${data.length} dispute(s); charge ${id} is in dispute ${disputeId}`);
const dispute = await pay("GET", `/pay/v1/disputes/${disputeId}`, { as: "merchant" });
console.log(`status: ${dispute.dispute.state}`);
const pack = await pay("GET", `/pay/v1/disputes/${disputeId}/evidence-pack`, { as: "merchant" });
for (const line of pack.summary) console.log(`- ${line}`);
const result = await pay("POST", `/pay/v1/disputes/${disputeId}/evidence`, { as: "merchant" });
console.log(`evidence: ${result.action}`);
await pay("POST", `/pay/v1/disputes/${disputeId}/evidence`, { as: "merchant", expect: 409 });
console.log("a second submission: 409");
```

On your machine there is no bank, so the script also plays the partner's part: it sends Pay the signed event that
opens the dispute.

## List disputes

GET `/pay/v1/disputes` · [reference](https://foyu.ai/docs/pay/reference/rest/#listdisputes)

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/disputes" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/disputes`, {
  method: "GET",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
  },
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
console.log(await res.json());
```

**Python**

```python
import os

import requests

res = requests.get(
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/disputes",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "data": []
}
```

## Get one dispute

GET `/pay/v1/disputes/{id}` · [reference](https://foyu.ai/docs/pay/reference/rest/#getdispute)

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/disputes/dp_sim_ex1" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/disputes/dp_sim_ex1`, {
  method: "GET",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
  },
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
console.log(await res.json());
```

**Python**

```python
import os

import requests

res = requests.get(
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/disputes/dp_sim_ex1",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "chargeId": "pi_d77bad82131f3838f17f",
  "dispute": {
    "id": "dp_sim_ex1",
    "state": "open",
    "reason": "product_not_received",
    "openedAt": "2026-12-20T06:17:48.994Z",
    "amountMinor": 12000,
    "evidenceDueBy": "2026-12-25T06:17:48.993Z"
  }
}
```

## Preview the evidence pack

The pack is what the partner will receive. Each line of `summary` is a fact with its signed source.

GET `/pay/v1/disputes/{id}/evidence-pack` · [reference](https://foyu.ai/docs/pay/reference/rest/#getevidencepack)

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/disputes/dp_sim_1/evidence-pack" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/disputes/dp_sim_1/evidence-pack`, {
  method: "GET",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
  },
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
console.log(await res.json());
```

**Python**

```python
import os

import requests

res = requests.get(
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/disputes/dp_sim_1/evidence-pack",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "disputeId": "dp_sim_1",
  "instructionId": "pi_9d496d6ca47762d0a951",
  "chargeId": "pi_sim_58d1d043d4dd4c02b4cc",
  "summary": [
    "The shopper's agent placed this order under mandate im_73c8bd24-8ed.",
    "The shopper approved this exact basket (120.00 SGD, merchant demo-shoes) at 2026-12-20T06:18:03.139Z by a passkey tap on their own device.",
    "FOYU's deterministic policy engine returned \"ask\" (decision pd_4a9c8820933e1f9c521e) at 2026-12-20T06:18:03.139Z."
  ],
  "documents": [
    {
      "kind": "intent_mandate",
      "sha256": "3070ee8db961527918242e9d462a4cbc69887ea3876194373a0851d2759cbd1d",
      "body": {
        "id": "im_73c8bd24-8ed",
        "agent": "did:foyu:agent:demo",
        "scope": {
          "merchants": [
            "demo-shoes",
            "demo-grocer",
            "demo-books"
          ]
        },
        "limits": [
          {
            "max": {
              "currency": "SGD",
              "amountMinor": 5000000
            },
            "kind": "per_order"
          },
          {
            "max": {
              "currency": "SGD",
              "amountMinor": 20000
            },
            "kind": "auto_approve_below"
          }
        ],
        "validTo": "2027-12-20T06:18:03.139Z",
        "principal": "did:foyu:shopper:demo",
        "validFrom": "2026-12-19T06:18:03.139Z"
      }
    },
    {
      "kind": "cart_mandate",
      "sha256": "f25f20b72f59b2c6f0c0a3800a9b1f78a7acf1fb22485708002fb2e1bd0070a8",
      "body": {
        "id": "cm_4bd3e161-434",
        "type": "CartMandate",
        "agent": "did:foyu:agent:demo",
        "nonce": "42d48462-3e7f-4434-bad9-8442895c1e4c",
        "total": {
          "currency": "SGD",
          "amountMinor": 12000
        },
        "cartHash": "741868982c665de1ef56db658dc601f61ea1442526e6b2d1389db1869dbb65e2",
        "merchant": "demo-shoes",
        "expiresAt": "2026-12-20T06:33:03.139Z",
        "principal": "did:foyu:shopper:demo",
        "approvedAt": "2026-12-20T06:18:03.139Z",
        "proposalId": "prop_e9b85c65-98f",
        "approvalMethod": "passkey_tap",
        "intentMandateId": "im_73c8bd24-8ed"
      }
    },
    {
      "kind": "policy_decision",
      "sha256": "6ba0ad733f455d2f71b5dd2b40feee900c3c8b117870146f5893e24e56c6d67e",
      "body": {
        "id": "pd_4a9c8820933e1f9c521e",
        "proposalId": "prop_e9b85c65-98f",
        "mandateId": "im_73c8bd24-8ed",
        "outcome": "ask",
        "reasons": [],
        "decidedAt": "2026-12-20T06:18:03.139Z"
      }
    }
  ],
  "packHash": "1350d05f985abe7bb76971d42e7c76dbb5b0ba2f277d412bf038ae9505686665",
  "assembledAt": "2026-12-20T06:18:03.207Z"
}
```

## Submit the evidence

Pay submits the pack through the partner's dispute API by itself 72 hours before the deadline. Submit earlier if you
want to. A second submission answers `409`.

POST `/pay/v1/disputes/{id}/evidence` · [reference](https://foyu.ai/docs/pay/reference/rest/#submitdisputeevidence)

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/disputes/dp_sim_1/evidence" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/disputes/dp_sim_1/evidence`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
  },
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
console.log(await res.json());
```

**Python**

```python
import os, uuid

import requests

res = requests.post(
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/disputes/dp_sim_1/evidence",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "instructionId": "pi_9d496d6ca47762d0a951",
  "disputeId": "dp_sim_1",
  "action": "submitted",
  "dueBy": "2026-12-25T06:18:03.201Z",
  "packHash": "1350d05f985abe7bb76971d42e7c76dbb5b0ba2f277d412bf038ae9505686665",
  "assemblyMs": 1
}
```

The outcome arrives as `dispute.won` or `dispute.lost` on your [webhook](https://foyu.ai/docs/pay/guides/webhooks/).

---
Source: https://foyu.ai/docs/pay/guides/disputes/
