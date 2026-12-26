# Listen for events with webhooks

Pay posts an event to your https endpoint when a charge or a dispute changes. The same events can be read with
`GET /pay/v1/events`, so a missed delivery never loses one. An endpoint hears about the charges made with the same API
key that registered it.

A Pay on your own machine also takes `http://` addresses there. Pay inside `docker compose` cannot reach an address on
your machine, so use the command below, which runs without Docker.

## Run the whole guide

One script does every step, with new orders and new signed evidence on every run. Start Pay, then run it:

```bash
pnpm build && node scripts/sandbox.mjs       # http://localhost:8080, kept in memory, no Docker
node examples/guides/webhooks.mjs   # in a second terminal
```

**The whole script: examples/guides/webhooks.mjs**

```js
// Listen for events: receive one signed delivery on your own machine and check it.
//   node examples/guides/webhooks.mjs
// Needs Node 22 and FOYU Pay on this machine: pnpm build && node scripts/sandbox.mjs
// (inside docker compose, Pay cannot reach an address on your machine).
import { createHmac, randomUUID, timingSafeEqual } from "node:crypto";
import { createServer } from "node:http";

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

// The check from the guide, over the raw body.
function verifyFoyuWebhook(rawBody, header, secret, toleranceSeconds = 300) {
  const parts = Object.fromEntries(header.split(",").map((p) => p.split("=", 2)));
  const t = Number(parts.t);
  if (!Number.isFinite(t) || !parts.v1) return false;
  if (Math.abs(Date.now() / 1000 - t) > toleranceSeconds) return false;
  const expected = createHmac("sha256", secret).update(`${t}.${rawBody}`).digest();
  const given = Buffer.from(parts.v1, "hex");
  return given.length === expected.length && timingSafeEqual(given, expected);
}

// A small endpoint on this machine that hands over the first delivery it gets.
let deliver;
const first = new Promise((resolve) => { deliver = resolve; });
const server = createServer((req, res) => {
  let raw = "";
  req.on("data", (d) => { raw += d; });
  req.on("end", () => { res.end("ok"); deliver({ raw, header: req.headers["foyu-signature"], id: req.headers["foyu-event-id"] }); });
});
await new Promise((ready) => server.listen(0, "127.0.0.1", ready));

// Register it with the key that makes the charge: an endpoint hears about its own key's charges.
// The secret is in this answer only.
const endpoint = await pay("POST", "/pay/v1/webhook-endpoints", {
  body: { url: `http://127.0.0.1:${server.address().port}/hook`, events: ["charge.authorised"] },
});

// Charge an order, and wait for its event.
const order = await newOrder(15_900);
await pay("POST", "/pay/v1/charges", { body: order.charge });
const late = setTimeout(() => { console.error("no delivery within 30 seconds"); process.exit(1); }, 30_000);
const { raw, header, id } = await first;
clearTimeout(late);
const valid = verifyFoyuWebhook(raw, header, endpoint.secret);
console.log(`received ${JSON.parse(raw).type} (${id}), signature valid: ${valid}`);
if (!valid || verifyFoyuWebhook(raw + " ", header, endpoint.secret)) throw new Error("the signature check failed");

// The same events as a list, then remove the endpoint.
const events = await pay("GET", "/pay/v1/events");
console.log(`the list has it too: ${events.data.some((e) => e.id === id)}`);
await pay("DELETE", `/pay/v1/webhook-endpoints/${endpoint.id}`);
server.close();
```

## Register an endpoint

The signing secret is in this answer only. Store it as a secret; the answer shown here hides it. Scope:
`webhooks:write`.

POST `/pay/v1/webhook-endpoints` · [reference](https://foyu.ai/docs/pay/reference/rest/#createwebhookendpoint)

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/webhook-endpoints" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://hooks.test/foyu","events":["charge.captured"]}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/webhook-endpoints`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "url": "https://hooks.test/foyu",
    "events": [
      "charge.captured"
    ]
  }),
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
console.log(await res.json());
```

**Python**

```python
import os, uuid

import requests

res = requests.post(
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/webhook-endpoints",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "url": "https://hooks.test/foyu",
        "events": [
            "charge.captured",
        ],
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `201`

```json
{
  "id": "we_cf2d47ba0cc953c98d90",
  "url": "https://hooks.test/foyu",
  "events": [
    "charge.captured"
  ],
  "active": true,
  "secret": "••••",
  "createdAt": "2026-12-20T06:17:50.550Z"
}
```

## Event types

| Charges | Disputes |
|---|---|
| `charge.authorised` | `dispute.inquiry_opened` |
| `charge.needs_shopper` | `dispute.opened` |
| `charge.pending` | `dispute.evidence_submitted` |
| `charge.refused` | `dispute.won` |
| `charge.captured` | `dispute.lost` |
| `charge.voided` | `dispute.inquiry_closed` |
| `charge.refunded` | |
| `charge.held` | |

## Check every delivery's signature

Each delivery carries two headers:

`FOYU-Signature: t=<unix seconds>,v1=<hex HMAC-SHA256(secret, "<t>.<raw body>")>`
`FOYU-Event-Id`: the event's id. Use it to ignore a delivery you have already handled.

Check the signature over the raw body, before you parse it, and refuse anything signed more than 5 minutes ago.

**Node**

```js
import { createHmac, timingSafeEqual } from "node:crypto";

export function verifyFoyuWebhook(rawBody, header, secret, toleranceSeconds = 300) {
  const parts = Object.fromEntries(header.split(",").map((p) => p.split("=", 2)));
  const t = Number(parts.t);
  if (!Number.isFinite(t) || !parts.v1) return false;
  if (Math.abs(Date.now() / 1000 - t) > toleranceSeconds) return false;
  const expected = createHmac("sha256", secret).update(`${t}.${rawBody}`).digest();
  const given = Buffer.from(parts.v1, "hex");
  return given.length === expected.length && timingSafeEqual(given, expected);
}
```

**Python**

```python
import hashlib
import hmac
import time

def verify_foyu_webhook(raw_body: bytes, header: str, secret: str, tolerance_seconds: int = 300) -> bool:
    parts = dict(p.split("=", 1) for p in header.split(",") if "=" in p)
    try:
        t = int(parts["t"])
    except (KeyError, ValueError):
        return False
    if abs(time.time() - t) > tolerance_seconds or "v1" not in parts:
        return False
    expected = hmac.new(secret.encode(), f"{t}.".encode() + raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, parts["v1"])
```

The SDKs ship the same check: `verifyFoyuWebhook` in TypeScript and `verify_webhook` in Python.

## Retries

Answer with any 2xx within 10 seconds. A failed delivery is retried after 1 minute, 5 minutes, 30 minutes, 2 hours,
6 hours, 12 hours and 24 hours.

## Read events instead

GET `/pay/v1/events` · [reference](https://foyu.ai/docs/pay/reference/rest/#listevents)

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/events" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/events`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/events",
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
  "data": [
    {
      "id": "evt_b1c59b9d24999791c229",
      "tenant": "foyu-shopper-app",
      "type": "charge.authorised",
      "createdAt": "2026-12-20T06:18:08.268Z",
      "data": {
        "status": "authorised",
        "chargeId": "pi_sim_ac8c8998566f4d069ba6",
        "mandateId": "im_dada682a-2bc",
        "receiptId": "rcpt_636941eed63808531c14",
        "offSession": false,
        "instructionId": "pi_636941eed63808531c14"
      }
    },
    {
      "id": "evt_90288201bdbaf730028a",
      "tenant": "foyu-shopper-app",
      "type": "charge.captured",
      "createdAt": "2026-12-20T06:18:08.279Z",
      "data": {
        "reason": "shipped proven by foyu-promise (proof dp_f1632932-c2c)",
        "status": "captured",
        "mandateId": "im_dada682a-2bc",
        "fromPartner": false,
        "instructionId": "pi_636941eed63808531c14"
      }
    },
    {
      "id": "evt_807b9cddedf19098a300",
      "tenant": "foyu-shopper-app",
      "type": "charge.proof_applied",
      "createdAt": "2026-12-20T06:18:08.285Z",
      "data": {
        "issuer": "foyu-promise",
        "status": "captured",
        "outcome": "shipped",
        "proofId": "dp_f1632932-c2c",
        "mandateId": "im_dada682a-2bc",
        "proofHash": "442f263fb3aefb3c4128efc9996aa6bd898f4db362f3341d4ef2428ac86bcb1c",
        "instructionId": "pi_636941eed63808531c14"
      }
    }
  ]
}
```

## Remove an endpoint

DELETE `/pay/v1/webhook-endpoints/{id}` · [reference](https://foyu.ai/docs/pay/reference/rest/#deletewebhookendpoint)

**curl**

```bash
curl -X DELETE "$FOYU_PAY_URL/pay/v1/webhook-endpoints/we_cf2d47ba0cc953c98d90" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/webhook-endpoints/we_cf2d47ba0cc953c98d90`, {
  method: "DELETE",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
  },
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
```

**Python**

```python
import os

import requests

res = requests.delete(
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/webhook-endpoints/we_cf2d47ba0cc953c98d90",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
    },
    timeout=10,
)
res.raise_for_status()
```

Answer `200`

```json
{
  "id": "we_cf2d47ba0cc953c98d90",
  "url": "https://hooks.test/foyu",
  "events": [
    "charge.captured"
  ],
  "active": false,
  "createdAt": "2026-12-20T06:17:50.550Z"
}
```

---
Source: https://foyu.ai/docs/pay/guides/webhooks/
