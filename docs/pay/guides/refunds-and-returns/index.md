# Refunds, returns and exchanges

Money goes back to the shopper through the same partner and the same mandate that paid. Pay books every refund in
the ledger and adds it to the order's signed receipt. Scope: `refunds:write`. The sandbox's keys are in
[Keys](https://foyu.ai/docs/pay/guides/accept-a-payment/#keys).

## Run the whole guide

One script does every step, with new orders and new signed evidence on every run. Start Pay, then run it:

```bash
pnpm build && node scripts/sandbox.mjs       # http://localhost:8080, kept in memory, no Docker
node examples/guides/refunds-and-returns.mjs   # in a second terminal
```

**The whole script: examples/guides/refunds-and-returns.mjs**

```js
// Refunds, returns and exchanges, each on its own new order.
//   node examples/guides/refunds-and-returns.mjs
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

// Refund part of a charge.
const a = await paidOrder(15_900);
const refund = await pay("POST", "/pay/v1/refunds", { body: { chargeId: a.id, amountMinor: 2_000 } });
console.log(`refund on ${a.id}: ${refund.status}`);

// Return one pair of socks out of two.
const orderLines = [
  { lineId: "shoe", sku: "RUN-43", quantity: 1, unitMinor: 11_900 },
  { lineId: "socks", quantity: 2, unitMinor: 2_000 },
];
const lines = [{ lineId: "socks", quantity: 1 }];
const b = await paidOrder(15_900);
const back = await pay("POST", `/pay/v1/charges/${b.id}/returns`, { body: { lines, orderLines, reason: "changed_mind" } });
console.log(`return: worth ${back.return.valueMinor}, restocking fee ${back.return.restockingFeeMinor}, refunded ${back.return.refundMinor}`);

// Exchange a pair. The replacement is a new order under the SAME mandate, with its own decision.
const c = await paidOrder(15_900);
const { charge: newCharge } = await newOrder(2_000, { mandateId: c.mandateId });
const replacement = { ...newCharge, idempotencyKey: randomUUID() }; // its own key, not this request's
const swap = await pay("POST", `/pay/v1/charges/${c.id}/exchanges`, { body: { lines, orderLines, reason: "wrong_size", replacement } });
console.log(`exchange: refunded ${swap.return.refundMinor}, replacement charge ${swap.return.replacementChargeId}`);

const history = await pay("GET", `/pay/v1/charges/${b.id}/returns`);
console.log(`returns on ${b.id}: ${history.data.map((r) => r.reason).join(", ")}`);
```

## Who can refund

Pay looks at the key, never at a person. A key with `refunds:write` can refund a charge it can see:

| Key | Charges it can refund |
|---|---|
| The app that created the charge (in the sandbox, `local_demo_shopper_key`) | Its own charges |
| The merchant (in the sandbox, `local_demo_merchant_key`) | Every charge made at that merchant |
| Any other key | None: the charge answers `404` |

The shopper key belongs to the shopping app, not to a shopper. A shopper never holds a Pay key: they ask the store, and
a person at the store gives the refund. An assistant cannot give one
([Who can give a refund](https://foyu.ai/docs/mcp/#refunds)).

## Refund all or part of a charge

Leave out `amountMinor` to refund the whole captured amount. A charge can be refunded in parts until its captured
amount is used up.

POST `/pay/v1/refunds` · [reference](https://foyu.ai/docs/pay/reference/rest/#createrefund)

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/refunds" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"chargeId":"pi_66a832ce964b458fbd0c"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/refunds`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "chargeId": "pi_66a832ce964b458fbd0c"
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/refunds",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "chargeId": "pi_66a832ce964b458fbd0c",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "id": "pi_66a832ce964b458fbd0c",
  "status": "refunded",
  "chargeId": "pi_sim_6e71b889a2af4a10b714",
  "partner": "stripe-connect",
  "mandateId": "im_68fc1bd7-506",
  "proposalId": "prop_b43bbf12-4f1",
  "orderId": "ord_fc41848b-87e",
  "merchant": "demo-grocer",
  "total": {
    "currency": "SGD",
    "amountMinor": 4850
  },
  "refundedMinor": 4850,
  "feeQuote": {
    "lines": [
      {
        "kind": "partner_processing",
        "label": "Card processing (merchant's own partner contract)",
        "payer": "merchant",
        "amountMinor": 205
      },
      {
        "kind": "dividend_redeemed",
        "label": "Result Dividend: the price and FOYU's fee are both cut by this amount",
        "payer": "shopper",
        "amountMinor": 150
      }
    ],
    "currency": "SGD",
    "quotedAt": "2026-12-20T06:17:56.239Z",
    "collection": "application_fee",
    "shopperTotalMinor": 4850
  },
  "receiptId": "rcpt_66a832ce964b458fbd0c",
  "hold": {
    "expiresAt": "2026-12-27T06:17:56.241Z",
    "releaseOn": "shipment"
  },
  "updatedAt": "2026-12-20T06:17:56.267Z",
  "livemode": false
}
```

## Return order lines

A return names the lines and quantities coming back. Pay works out their value from the order lines, keeps the
merchant's restocking fee when their terms have one, and refunds the rest.

POST `/pay/v1/charges/{id}/returns` · [reference](https://foyu.ai/docs/pay/reference/rest/#createreturn)

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/charges/pi_2514a50931b506ea0c5f/returns" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"lines":[{"lineId":"socks","quantity":1}],"orderLines":[{"lineId":"shoe","quantity":1,"unitMinor":11900,"sku":"RUN-43"},{"lineId":"socks","quantity":2,"unitMinor":2000}],"reason":"changed_mind"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/charges/pi_2514a50931b506ea0c5f/returns`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "lines": [
      {
        "lineId": "socks",
        "quantity": 1
      }
    ],
    "orderLines": [
      {
        "lineId": "shoe",
        "quantity": 1,
        "unitMinor": 11900,
        "sku": "RUN-43"
      },
      {
        "lineId": "socks",
        "quantity": 2,
        "unitMinor": 2000
      }
    ],
    "reason": "changed_mind"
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/charges/pi_2514a50931b506ea0c5f/returns",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "lines": [
            {
                "lineId": "socks",
                "quantity": 1,
            },
        ],
        "orderLines": [
            {
                "lineId": "shoe",
                "quantity": 1,
                "unitMinor": 11900,
                "sku": "RUN-43",
            },
            {
                "lineId": "socks",
                "quantity": 2,
                "unitMinor": 2000,
            },
        ],
        "reason": "changed_mind",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `201`

```json
{
  "return": {
    "key": "rt_888a49ae9c0844217f12",
    "kind": "return",
    "reason": "changed_mind",
    "lines": [
      {
        "lineId": "socks",
        "quantity": 1
      }
    ],
    "valueMinor": 2000,
    "restockingFeeBps": 1000,
    "restockingFeeMinor": 200,
    "refundMinor": 1800,
    "at": "2026-12-20T06:18:27.236Z"
  },
  "charge": {
    "id": "pi_2514a50931b506ea0c5f",
    "status": "partially_refunded",
    "chargeId": "pi_sim_d5679e51989b498e84ce",
    "partner": "stripe-connect",
    "mandateId": "im_099d2d75-6d9",
    "proposalId": "prop_0af89717-805",
    "orderId": "ord_409a9e13-c80",
    "merchant": "demo-shoes",
    "total": {
      "currency": "SGD",
      "amountMinor": 15900
    },
    "refundedMinor": 1800,
    "feeQuote": {
      "lines": [
        {
          "kind": "partner_processing",
          "label": "Card processing (merchant's own partner contract)",
          "payer": "merchant",
          "amountMinor": 559
        }
      ],
      "currency": "SGD",
      "quotedAt": "2026-12-20T06:18:27.191Z",
      "collection": "application_fee",
      "shopperTotalMinor": 15900
    },
    "receiptId": "rcpt_2514a50931b506ea0c5f",
    "hold": {
      "expiresAt": "2026-12-27T06:18:27.197Z",
      "releaseOn": "shipment"
    },
    "updatedAt": "2026-12-20T06:18:27.236Z",
    "livemode": false
  }
}
```

## Exchange order lines

An exchange charges the replacement under the same mandate, with its own decision from Magister, then refunds the
lines that came back. It needs `refunds:write` and `charges:write`. `replacement` is a charge body like any other, with
two rules: it uses the same `mandateId` as the first order, and it carries its own `idempotencyKey`, different from this
request's `Idempotency-Key` header. On your machine the stand-in signs it: ask for a new order with the first order's
`mandateId`, and send the answer's `charge` as `replacement`.

```bash
curl -s -X POST http://localhost:8090/sim/v1/orders -H "Content-Type: application/json" \
  -d '{"merchant":"demo-shoes","amountMinor":2000,"currency":"SGD","approval":"passkey_tap","mandateId":"<the first order's mandateId>"}'
```

POST `/pay/v1/charges/{id}/exchanges` · [reference](https://foyu.ai/docs/pay/reference/rest/#createexchange)

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/charges/pi_576a9125e2dea789b3d0/exchanges" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"lines":[{"lineId":"socks","quantity":1}],"orderLines":[{"lineId":"shoe","quantity":1,"unitMinor":11900,"sku":"RUN-43"},{"lineId":"socks","quantity":2,"unitMinor":2000}],"reason":"wrong_size","replacement":{"mandateId":"im_96637896-d80","policyDecisionId":"pd_4ecae3b7ad7c3fa19219","proposalId":"prop_0feda211-537","merchant":"demo-shoes","total":{"amountMinor":2000,"currency":"SGD"},"orderId":"ord_4f42b21c-057","cartHash":"815d02847629a6b503c7d40be0747346583cb633bf3baa8be6f26a8ef6b98cc7","shopperApprovedAt":"2026-12-20T06:18:30.442Z","evidence":{"decisionToken":{"body":{"decisionId":"pd_4ecae3b7ad7c3fa19219","proposalId":"prop_0feda211-537","mandateId":"im_96637896-d80","merchant":"demo-shoes","amount":{"amountMinor":2000,"currency":"SGD"},"cartHash":"815d02847629a6b503c7d40be0747346583cb633bf3baa8be6f26a8ef6b98cc7","outcome":"ask","reasonsHash":"64fc02a57267d5c9ea30aad791987fae49743f9f5d5ef063e156b61ed6671cde","issuedAt":"2026-12-20T06:18:30.442Z","expiresAt":"2026-12-20T06:19:30.442Z"},"verificationMethod":"did:foyu:policy#k1","signature":"LmKhZcp0byksmfL9E2FISIrtdSuV5DLe0u57jmE5EvpdGlQiC7ApjLxagD7Qo0VZ+kaNyPUCbhjjjSLA7hzXCQ=="},"cart":{"orderId":"ord_4f42b21c-057","merchant":"demo-shoes","lines":[{"sku":"DEMO-1","qty":1,"totalMinor":2000}],"currency":"SGD"},"intentMandate":{"body":{"id":"im_96637896-d80","principal":"did:foyu:shopper:demo","agent":"did:foyu:agent:demo","scope":{"merchants":["demo-shoes","demo-grocer","demo-books"]},"limits":[{"kind":"per_order","max":{"amountMinor":5000000,"currency":"SGD"}},{"kind":"auto_approve_below","max":{"amountMinor":20000,"currency":"SGD"}}],"validFrom":"2026-12-19T06:18:30.394Z","validTo":"2027-12-20T06:18:30.394Z"},"verificationMethod":"did:foyu:shopper:demo#passkey-1","signature":"drYQMGxHlfhrX4Bi2tVvj3up2YvROugzCOIDCNkEQWeoQLu7Z5pLIIKh090sfknCynetQneGnOVMiHpvXLKxAg=="},"cartMandate":{"body":{"type":"CartMandate","id":"cm_4754ee30-086","intentMandateId":"im_96637896-d80","principal":"did:foyu:shopper:demo","agent":"did:foyu:agent:demo","merchant":"demo-shoes","proposalId":"prop_0feda211-537","total":{"amountMinor":2000,"currency":"SGD"},"cartHash":"815d02847629a6b503c7d40be0747346583cb633bf3baa8be6f26a8ef6b98cc7","nonce":"cf6851c3-ff53-46e7-a14d-094c3de7bbd4","approvedAt":"2026-12-20T06:18:30.442Z","approvalMethod":"passkey_tap","expiresAt":"2026-12-20T06:33:30.442Z"},"verificationMethod":"did:foyu:shopper:demo#passkey-1","signature":"CheRidlrXWLF1L993XfNPfZn59nAaS6DmWWV8Hq/NEYalw1UpOTysF/X1w9/+pzARtJjLA0R2rEo7AwaedBPBQ=="}},"idempotencyKey":"replacement-1"}}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/charges/pi_576a9125e2dea789b3d0/exchanges`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "lines": [
      {
        "lineId": "socks",
        "quantity": 1
      }
    ],
    "orderLines": [
      {
        "lineId": "shoe",
        "quantity": 1,
        "unitMinor": 11900,
        "sku": "RUN-43"
      },
      {
        "lineId": "socks",
        "quantity": 2,
        "unitMinor": 2000
      }
    ],
    "reason": "wrong_size",
    "replacement": {
      "mandateId": "im_96637896-d80",
      "policyDecisionId": "pd_4ecae3b7ad7c3fa19219",
      "proposalId": "prop_0feda211-537",
      "merchant": "demo-shoes",
      "total": {
        "amountMinor": 2000,
        "currency": "SGD"
      },
      "orderId": "ord_4f42b21c-057",
      "cartHash": "815d02847629a6b503c7d40be0747346583cb633bf3baa8be6f26a8ef6b98cc7",
      "shopperApprovedAt": "2026-12-20T06:18:30.442Z",
      "evidence": {
        "decisionToken": {
          "body": {
            "decisionId": "pd_4ecae3b7ad7c3fa19219",
            "proposalId": "prop_0feda211-537",
            "mandateId": "im_96637896-d80",
            "merchant": "demo-shoes",
            "amount": {
              "amountMinor": 2000,
              "currency": "SGD"
            },
            "cartHash": "815d02847629a6b503c7d40be0747346583cb633bf3baa8be6f26a8ef6b98cc7",
            "outcome": "ask",
            "reasonsHash": "64fc02a57267d5c9ea30aad791987fae49743f9f5d5ef063e156b61ed6671cde",
            "issuedAt": "2026-12-20T06:18:30.442Z",
            "expiresAt": "2026-12-20T06:19:30.442Z"
          },
          "verificationMethod": "did:foyu:policy#k1",
          "signature": "LmKhZcp0byksmfL9E2FISIrtdSuV5DLe0u57jmE5EvpdGlQiC7ApjLxagD7Qo0VZ+kaNyPUCbhjjjSLA7hzXCQ=="
        },
        "cart": {
          "orderId": "ord_4f42b21c-057",
          "merchant": "demo-shoes",
          "lines": [
            {
              "sku": "DEMO-1",
              "qty": 1,
              "totalMinor": 2000
            }
          ],
          "currency": "SGD"
        },
        "intentMandate": {
          "body": {
            "id": "im_96637896-d80",
            "principal": "did:foyu:shopper:demo",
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
                "kind": "per_order",
                "max": {
                  "amountMinor": 5000000,
                  "currency": "SGD"
                }
              },
              {
                "kind": "auto_approve_below",
                "max": {
                  "amountMinor": 20000,
                  "currency": "SGD"
                }
              }
            ],
            "validFrom": "2026-12-19T06:18:30.394Z",
            "validTo": "2027-12-20T06:18:30.394Z"
          },
          "verificationMethod": "did:foyu:shopper:demo#passkey-1",
          "signature": "drYQMGxHlfhrX4Bi2tVvj3up2YvROugzCOIDCNkEQWeoQLu7Z5pLIIKh090sfknCynetQneGnOVMiHpvXLKxAg=="
        },
        "cartMandate": {
          "body": {
            "type": "CartMandate",
            "id": "cm_4754ee30-086",
            "intentMandateId": "im_96637896-d80",
            "principal": "did:foyu:shopper:demo",
            "agent": "did:foyu:agent:demo",
            "merchant": "demo-shoes",
            "proposalId": "prop_0feda211-537",
            "total": {
              "amountMinor": 2000,
              "currency": "SGD"
            },
            "cartHash": "815d02847629a6b503c7d40be0747346583cb633bf3baa8be6f26a8ef6b98cc7",
            "nonce": "cf6851c3-ff53-46e7-a14d-094c3de7bbd4",
            "approvedAt": "2026-12-20T06:18:30.442Z",
            "approvalMethod": "passkey_tap",
            "expiresAt": "2026-12-20T06:33:30.442Z"
          },
          "verificationMethod": "did:foyu:shopper:demo#passkey-1",
          "signature": "CheRidlrXWLF1L993XfNPfZn59nAaS6DmWWV8Hq/NEYalw1UpOTysF/X1w9/+pzARtJjLA0R2rEo7AwaedBPBQ=="
        }
      },
      "idempotencyKey": "replacement-1"
    }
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/charges/pi_576a9125e2dea789b3d0/exchanges",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "lines": [
            {
                "lineId": "socks",
                "quantity": 1,
            },
        ],
        "orderLines": [
            {
                "lineId": "shoe",
                "quantity": 1,
                "unitMinor": 11900,
                "sku": "RUN-43",
            },
            {
                "lineId": "socks",
                "quantity": 2,
                "unitMinor": 2000,
            },
        ],
        "reason": "wrong_size",
        "replacement": {
            "mandateId": "im_96637896-d80",
            "policyDecisionId": "pd_4ecae3b7ad7c3fa19219",
            "proposalId": "prop_0feda211-537",
            "merchant": "demo-shoes",
            "total": {
                "amountMinor": 2000,
                "currency": "SGD",
            },
            "orderId": "ord_4f42b21c-057",
            "cartHash": "815d02847629a6b503c7d40be0747346583cb633bf3baa8be6f26a8ef6b98cc7",
            "shopperApprovedAt": "2026-12-20T06:18:30.442Z",
            "evidence": {
                "decisionToken": {
                    "body": {
                        "decisionId": "pd_4ecae3b7ad7c3fa19219",
                        "proposalId": "prop_0feda211-537",
                        "mandateId": "im_96637896-d80",
                        "merchant": "demo-shoes",
                        "amount": {
                            "amountMinor": 2000,
                            "currency": "SGD",
                        },
                        "cartHash": "815d02847629a6b503c7d40be0747346583cb633bf3baa8be6f26a8ef6b98cc7",
                        "outcome": "ask",
                        "reasonsHash": "64fc02a57267d5c9ea30aad791987fae49743f9f5d5ef063e156b61ed6671cde",
                        "issuedAt": "2026-12-20T06:18:30.442Z",
                        "expiresAt": "2026-12-20T06:19:30.442Z",
                    },
                    "verificationMethod": "did:foyu:policy#k1",
                    "signature": "LmKhZcp0byksmfL9E2FISIrtdSuV5DLe0u57jmE5EvpdGlQiC7ApjLxagD7Qo0VZ+kaNyPUCbhjjjSLA7hzXCQ==",
                },
                "cart": {
                    "orderId": "ord_4f42b21c-057",
                    "merchant": "demo-shoes",
                    "lines": [
                        {
                            "sku": "DEMO-1",
                            "qty": 1,
                            "totalMinor": 2000,
                        },
                    ],
                    "currency": "SGD",
                },
                "intentMandate": {
                    "body": {
                        "id": "im_96637896-d80",
                        "principal": "did:foyu:shopper:demo",
                        "agent": "did:foyu:agent:demo",
                        "scope": {
                            "merchants": [
                                "demo-shoes",
                                "demo-grocer",
                                "demo-books",
                            ],
                        },
                        "limits": [
                            {
                                "kind": "per_order",
                                "max": {
                                    "amountMinor": 5000000,
                                    "currency": "SGD",
                                },
                            },
                            {
                                "kind": "auto_approve_below",
                                "max": {
                                    "amountMinor": 20000,
                                    "currency": "SGD",
                                },
                            },
                        ],
                        "validFrom": "2026-12-19T06:18:30.394Z",
                        "validTo": "2027-12-20T06:18:30.394Z",
                    },
                    "verificationMethod": "did:foyu:shopper:demo#passkey-1",
                    "signature": "drYQMGxHlfhrX4Bi2tVvj3up2YvROugzCOIDCNkEQWeoQLu7Z5pLIIKh090sfknCynetQneGnOVMiHpvXLKxAg==",
                },
                "cartMandate": {
                    "body": {
                        "type": "CartMandate",
                        "id": "cm_4754ee30-086",
                        "intentMandateId": "im_96637896-d80",
                        "principal": "did:foyu:shopper:demo",
                        "agent": "did:foyu:agent:demo",
                        "merchant": "demo-shoes",
                        "proposalId": "prop_0feda211-537",
                        "total": {
                            "amountMinor": 2000,
                            "currency": "SGD",
                        },
                        "cartHash": "815d02847629a6b503c7d40be0747346583cb633bf3baa8be6f26a8ef6b98cc7",
                        "nonce": "cf6851c3-ff53-46e7-a14d-094c3de7bbd4",
                        "approvedAt": "2026-12-20T06:18:30.442Z",
                        "approvalMethod": "passkey_tap",
                        "expiresAt": "2026-12-20T06:33:30.442Z",
                    },
                    "verificationMethod": "did:foyu:shopper:demo#passkey-1",
                    "signature": "CheRidlrXWLF1L993XfNPfZn59nAaS6DmWWV8Hq/NEYalw1UpOTysF/X1w9/+pzARtJjLA0R2rEo7AwaedBPBQ==",
                },
            },
            "idempotencyKey": "replacement-1",
        },
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `201`

```json
{
  "return": {
    "key": "rt_6482efae83541ab7191f",
    "kind": "exchange",
    "reason": "wrong_size",
    "lines": [
      {
        "lineId": "socks",
        "quantity": 1
      }
    ],
    "valueMinor": 2000,
    "restockingFeeBps": 0,
    "restockingFeeMinor": 0,
    "refundMinor": 2000,
    "at": "2026-12-20T06:18:30.462Z",
    "replacementChargeId": "pi_b16e2f223fa31db810d6"
  },
  "charge": {
    "id": "pi_576a9125e2dea789b3d0",
    "status": "partially_refunded",
    "chargeId": "pi_sim_e5f7d2aff1cd4ef19d60",
    "partner": "stripe-connect",
    "mandateId": "im_96637896-d80",
    "proposalId": "prop_af55f120-7ca",
    "orderId": "ord_0cdd9fe5-dde",
    "merchant": "demo-shoes",
    "total": {
      "currency": "SGD",
      "amountMinor": 15900
    },
    "refundedMinor": 2000,
    "feeQuote": {
      "lines": [
        {
          "kind": "partner_processing",
          "label": "Card processing (merchant's own partner contract)",
          "payer": "merchant",
          "amountMinor": 559
        }
      ],
      "currency": "SGD",
      "quotedAt": "2026-12-20T06:18:30.409Z",
      "collection": "application_fee",
      "shopperTotalMinor": 15900
    },
    "receiptId": "rcpt_576a9125e2dea789b3d0",
    "hold": {
      "expiresAt": "2026-12-27T06:18:30.415Z",
      "releaseOn": "shipment"
    },
    "updatedAt": "2026-12-20T06:18:30.462Z",
    "livemode": false
  },
  "replacement": {
    "instruction": {
      "id": "pi_b16e2f223fa31db810d6",
      "policyDecisionId": "pd_4ecae3b7ad7c3fa19219",
      "status": "sent_to_partner",
      "partnerMode": "test",
      "created": true,
      "feeQuote": {
        "currency": "SGD",
        "lines": [
          {
            "kind": "partner_processing",
            "label": "Card processing (merchant's own partner contract)",
            "amountMinor": 114,
            "payer": "merchant"
          }
        ],
        "collection": "application_fee",
        "shopperTotalMinor": 2000,
        "quotedAt": "2026-12-20T06:18:30.457Z"
      }
    },
    "charge": {
      "id": "pi_b16e2f223fa31db810d6",
      "status": "authorised",
      "chargeId": "pi_sim_6c1528179ae04669a4d8",
      "partner": "stripe-connect",
      "mandateId": "im_96637896-d80",
      "proposalId": "prop_0feda211-537",
      "orderId": "ord_4f42b21c-057",
      "merchant": "demo-shoes",
      "total": {
        "currency": "SGD",
        "amountMinor": 2000
      },
      "refundedMinor": 0,
      "feeQuote": {
        "lines": [
          {
            "kind": "partner_processing",
            "label": "Card processing (merchant's own partner contract)",
            "payer": "merchant",
            "amountMinor": 114
          }
        ],
        "currency": "SGD",
        "quotedAt": "2026-12-20T06:18:30.457Z",
        "collection": "application_fee",
        "shopperTotalMinor": 2000
      },
      "receiptId": "rcpt_b16e2f223fa31db810d6",
      "hold": {
        "expiresAt": "2026-12-27T06:18:30.458Z",
        "releaseOn": "shipment"
      },
      "updatedAt": "2026-12-20T06:18:30.458Z",
      "livemode": false
    }
  }
}
```

## See what happened to a charge

GET `/pay/v1/charges/{id}/returns` · [reference](https://foyu.ai/docs/pay/reference/rest/#listreturns)

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/charges/pi_2514a50931b506ea0c5f/returns" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/charges/pi_2514a50931b506ea0c5f/returns`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/charges/pi_2514a50931b506ea0c5f/returns",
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
  "orderLines": [
    {
      "sku": "RUN-43",
      "lineId": "shoe",
      "quantity": 1,
      "unitMinor": 11900
    },
    {
      "lineId": "socks",
      "quantity": 2,
      "unitMinor": 2000
    }
  ],
  "data": [
    {
      "at": "2026-12-20T06:18:27.236Z",
      "key": "rt_888a49ae9c0844217f12",
      "kind": "return",
      "lines": [
        {
          "lineId": "socks",
          "quantity": 1
        }
      ],
      "reason": "changed_mind",
      "valueMinor": 2000,
      "refundMinor": 1800,
      "restockingFeeBps": 1000,
      "restockingFeeMinor": 200
    }
  ]
}
```

Every refund, return and exchange also arrives as a `charge.refunded` event on your webhook, and appears in the
order's [signed receipt](https://foyu.ai/docs/pay/guides/verify-a-receipt/).

---
Source: https://foyu.ai/docs/pay/guides/refunds-and-returns/
