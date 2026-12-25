# Retries and errors

Networks fail in the middle of a payment. Pay is built so that you can always retry: the same request never
charges twice.

## Run the whole guide

One script does every step, with new orders and new signed evidence on every run. Start Pay, then run it:

```bash
pnpm build && node scripts/sandbox.mjs       # http://localhost:8080, kept in memory, no Docker
node examples/guides/retries-and-errors.mjs   # in a second terminal
```

**The whole script: examples/guides/retries-and-errors.mjs**

```js
// Retries and errors: the same request never runs twice.
//   node examples/guides/retries-and-errors.mjs
// Needs Node 22 and FOYU Pay on this machine: pnpm build && node scripts/sandbox.mjs, or docker compose up.
import { randomUUID } from "node:crypto";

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

const { id } = await paidOrder(15_900);
const key = randomUUID(); // one key for one operation, sent again on every retry
const refund = (amountMinor) => fetch(`${PAY}/pay/v1/refunds`, {
  method: "POST",
  headers: { Authorization: `Bearer ${KEYS.shopper}`, "Idempotency-Key": key, "Content-Type": "application/json" },
  body: JSON.stringify({ chargeId: id, amountMinor }),
});

const first = await refund(100);
const retry = await refund(100);
console.log(`first ${first.status}; retry ${retry.status}, Idempotent-Replayed: ${retry.headers.get("idempotent-replayed")}`);
if (await first.text() !== await retry.text()) throw new Error("the retry gave a different answer");

const reused = await refund(200); // the same key with another body
const problem = await reused.json();
console.log(`the key with another body: ${reused.status} ${problem.type}`);
if (reused.status !== 422) throw new Error("a reused key was accepted");

const missing = await pay("GET", "/pay/v1/charges/pi_does_not_exist", { expect: 404 });
console.log(`an unknown charge: ${missing.status} ${missing.type}`);
```

## Send an Idempotency-Key with every POST

Make one key per operation (a UUID is fine) and send it again on every retry of that operation.

| You send | Pay answers |
|---|---|
| A new key | Runs the request and stores the answer for 24 hours |
| The same key and the same body | The stored answer again, with `Idempotent-Replayed: true`. Nothing runs twice |
| The same key and a different body | `422`: a key belongs to one request |
| The same key while the first request is still running | `409`: wait, then retry |

Partner webhooks are the one exception: the partner signs them and Pay de-duplicates them by the partner's event id.

```bash
CHARGE_ID=pi_...          # a captured charge of yours
KEY=refund-$(date +%s)-$RANDOM
# The first try times out on your side...
curl -X POST "$FOYU_PAY_URL/pay/v1/refunds" -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $KEY" -H "Content-Type: application/json" -d '{"chargeId":"'$CHARGE_ID'"}'
# ...so you send exactly the same request again. Pay returns the first answer, with Idempotent-Replayed: true.
curl -i -X POST "$FOYU_PAY_URL/pay/v1/refunds" -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $KEY" -H "Content-Type: application/json" -d '{"chargeId":"'$CHARGE_ID'"}'
```

## Read errors as problem documents

Every error is an RFC 9457 problem document (`application/problem+json`):

```json
{
  "type": "https://foyu.ai/pay/problems/instruction-refused",
  "title": "The kernel refused this instruction",
  "status": 422,
  "detail": "decision token expired"
}
```

`type` is stable: branch on it, not on `detail`, which is written for people. The last part of `type` names the
problem:

| Status | `type` ends in | When | Retry? |
|---|---|---|---|
| `400` | `invalid-request`, `invalid-json` | The body does not match the schema | No: fix the request |
| `400` | `idempotency-key-missing` | A POST without an Idempotency-Key | No: add one |
| `400` | `signature-invalid` | A signed proof or partner event failed its check | No |
| `401` | `unauthorised` | No key, or an unknown key | No |
| `403` | `forbidden` | The key lacks the scope the route needs | No |
| `404` | `not-found` | Not found, or not visible to this key | No |
| `409` | `idempotency-key-in-flight` | The same key is still running | Yes, after a moment, with the same key |
| `409` | `invalid-state` | Not allowed in this state: a held charge captured directly, a dispute already answered | No |
| `422` | `instruction-refused` | Evidence missing or invalid, a decision expired, a mandate no longer active | No: get new evidence |
| `422` | `idempotency-key-reused` | A key reused with a different body | No: use a new key |
| `500`, `503` | `internal`, `not-configured` | Pay or the partner failed | Yes, with the same Idempotency-Key |

## Amounts

Amounts are integers in minor units, with their currency: `{ "amountMinor": 15900, "currency": "SGD" }` is
S$159.00. There are no floating-point amounts anywhere in the API.

---
Source: https://foyu.ai/docs/pay/guides/retries-and-errors/
