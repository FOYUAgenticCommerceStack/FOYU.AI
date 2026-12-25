# Listen for order events

Magister posts an event to your https endpoint when an order changes, so your system does not have to poll.

The endpoint must be a public https address. A Magister on your own machine takes an address there too when it is
started with `MAGISTER_WEBHOOK_ALLOW_LOCAL=1`, as below; without it, an address on this machine is refused with `422`.

## Run the whole guide

One script does every step below, with its own key, mandate and ids. Start Magister, then run it:

```bash
pnpm build && MAGISTER_WEBHOOK_ALLOW_LOCAL=1 pnpm serve        # http://localhost:8080, three fictional demo stores, kept in memory
node examples/guides/webhooks.mjs   # in a second terminal
```

**The whole script: examples/guides/webhooks.mjs**

```js
// Listen for order events: receive one signed delivery on your own machine and check it.
//   node examples/guides/webhooks.mjs
// Needs Node 22 and a Magister on this machine started with MAGISTER_WEBHOOK_ALLOW_LOCAL=1.
// FOYU_MAGISTER_URL and FOYU_MAGISTER_KEY default to the local sandbox.
import { createServer } from "node:http";
import { createHmac, generateKeyPairSync, randomUUID, sign, timingSafeEqual } from "node:crypto";

const BASE = process.env.FOYU_MAGISTER_URL ?? "http://localhost:8080";
const KEY = process.env.FOYU_MAGISTER_KEY ?? "test_shopper_ana";

// One API call. Every POST carries an Idempotency-Key; anything but a 2xx stops the script with the answer.
async function call(method, path, body) {
  const res = await fetch(BASE + path, {
    method,
    headers: {
      Authorization: `Bearer ${KEY}`,
      ...(method === "POST" ? { "Idempotency-Key": randomUUID() } : {}),
      ...(body ? { "Content-Type": "application/json" } : {}),
    },
    ...(body ? { body: JSON.stringify(body) } : {}),
  });
  const answer = await res.json().catch(() => null);
  if (!res.ok) throw new Error(`${method} ${path} answered ${res.status}: ${JSON.stringify(answer)}`);
  return answer;
}

// Canonical JSON: keys sorted at every level, no spaces. Signatures cover exactly these bytes.
const canonical = (v) =>
  v === null || typeof v !== "object" ? JSON.stringify(v)
  : Array.isArray(v) ? `[${v.map(canonical).join(",")}]`
  : `{${Object.keys(v).filter((k) => v[k] !== undefined).sort()
      .map((k) => `${JSON.stringify(k)}:${canonical(v[k])}`).join(",")}}`;

// The shopper's key and a signed mandate, new on every run. An Ed25519 key stands in for the passkey.
const shopper = "did:foyu:shopper:ana";
const verificationMethod = `${shopper}#guide-${randomUUID().slice(0, 8)}`;
const { publicKey, privateKey } = generateKeyPairSync("ed25519");
const signBody = (body) => ({
  body, verificationMethod, signature: sign(null, Buffer.from(canonical(body)), privateKey).toString("base64"),
});
const { kty, crv, x } = publicKey.export({ format: "jwk" });
await call("POST", "/magister/v1/keys", { verificationMethod, publicKeyJwk: { kty, crv, x } });
const day = 24 * 60 * 60 * 1000;
const mandateId = `mnd_${randomUUID().slice(0, 8)}`;
await call("POST", "/magister/v1/mandates", signBody({
  id: mandateId,
  principal: shopper,
  agent: "did:foyu:agent:ana-assistant",
  scope: { categories: ["footwear"] },
  limits: [
    { kind: "per_order", max: { amountMinor: 50_000, currency: "SGD" } },
    { kind: "auto_approve_below", max: { amountMinor: 50_000, currency: "SGD" } },
  ],
  validFrom: new Date(Date.now() - day).toISOString(),
  validTo: new Date(Date.now() + 30 * day).toISOString(),
}));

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

// 1. A small endpoint on this machine that hands over the first delivery it gets.
let deliver;
const first = new Promise((resolve) => { deliver = resolve; });
const server = createServer((req, res) => {
  let raw = "";
  req.on("data", (d) => { raw += d; });
  req.on("end", () => { res.end("ok"); deliver({ raw, header: req.headers["foyu-signature"] }); });
});
await new Promise((ready) => server.listen(0, "127.0.0.1", ready));

// 2. Subscribe. The secret is in this answer only.
const hook = await call("POST", "/magister/v1/webhooks", {
  url: `http://127.0.0.1:${server.address().port}/hook`, events: ["order.created"],
});

// 3. Place an order, and wait for its event.
const { proposals } = await call("POST", "/magister/v1/intents", { mandateId, intent: "running shoes size 43" });
const order = await call("POST", "/magister/v1/orders", { proposalId: proposals[0].id });
const late = setTimeout(() => { console.error("no delivery within 30 seconds"); process.exit(1); }, 30_000);
const { raw, header } = await first;
clearTimeout(late);
const valid = verifyFoyuWebhook(raw, header, hook.secret);
console.log(`order ${order.id}: received ${JSON.parse(raw).type}, signature valid: ${valid}`);
if (!valid || verifyFoyuWebhook(raw + " ", header, hook.secret)) throw new Error("the signature check failed");

// 4. Remove the subscription.
await call("DELETE", `/magister/v1/webhooks/${hook.id}`);
server.close();
```

## Subscribe

The signing secret is in this answer only. Store it as a secret; the answer shown here hides it.

POST `/magister/v1/webhooks` · [reference](https://foyu.ai/docs/magister/reference/rest/#createwebhook)

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/webhooks" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://hooks.example.com/foyu","events":["order.created"]}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/webhooks`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "url": "https://hooks.example.com/foyu",
    "events": [
      "order.created"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/webhooks",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "url": "https://hooks.example.com/foyu",
        "events": [
            "order.created",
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
  "id": "whk_7fbbc3cf19dac9901740",
  "tenant": "cell-sg-1",
  "ownerId": "did:foyu:shopper:ana",
  "url": "https://hooks.example.com/foyu",
  "events": [
    "order.created"
  ],
  "secret": "••••",
  "createdAt": "2026-12-24T02:03:59.074Z",
  "active": true
}
```

## Check every delivery's signature

Each delivery carries `Foyu-Signature: t=<unix seconds>,v1=<hex HMAC-SHA256 of "<t>.<raw body>">`. Check it over
the raw body, before you parse it, and refuse anything signed more than 5 minutes ago. Then answer with any 2xx.
A failed delivery is retried up to 8 times, backing off each time.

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

## List and remove subscriptions

GET `/magister/v1/webhooks` · [reference](https://foyu.ai/docs/magister/reference/rest/#listwebhooks)

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/webhooks" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/webhooks`, {
  method: "GET",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/webhooks",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "items": [
    {
      "id": "whk_f11e0fb688f20d000628",
      "tenant": "cell-sg-1",
      "ownerId": "did:foyu:shopper:ana",
      "url": "http://127.0.0.1:45135/hook",
      "events": [
        "order.created",
        "order.accepted_by_store"
      ],
      "createdAt": "2026-12-20T06:23:32.876Z",
      "active": true
    }
  ]
}
```

DELETE `/magister/v1/webhooks/{webhookId}` · [reference](https://foyu.ai/docs/magister/reference/rest/#deletewebhook)

**curl**

```bash
curl -X DELETE "$FOYU_MAGISTER_URL/magister/v1/webhooks/whk_7fbbc3cf19dac9901740" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/webhooks/whk_7fbbc3cf19dac9901740`, {
  method: "DELETE",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
  },
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
```

**Python**

```python
import os

import requests

res = requests.delete(
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/webhooks/whk_7fbbc3cf19dac9901740",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
    },
    timeout=10,
)
res.raise_for_status()
```

Answer `204`

No body.

---
Source: https://foyu.ai/docs/magister/guides/webhooks/
