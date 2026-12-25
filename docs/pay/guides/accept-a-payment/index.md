# Accept a payment

An agent's order becomes a payment in four steps: preview the fees, send the charge instruction with its signed
evidence, finish 3-D Secure if the partner asks for it, and capture when the goods ship. The money moves only at the
licensed partner, from the shopper to the merchant's own account. FOYU Pay sends instructions and keeps the ledger.

Every request below runs against your sandbox, with a key that has the scopes each step names ([Keys](#keys)). Every answer shown is the one the API gave in its test suite. Its signed evidence belongs
to that run and a decision expires after 60 seconds, so a printed request cannot be sent again: get new evidence for
your own order, as the script below does.

## Run the whole guide

One script does every step, with new orders and new signed evidence on every run. Start Pay, then run it:

```bash
pnpm build && node scripts/sandbox.mjs       # http://localhost:8080, kept in memory, no Docker
node examples/guides/accept-a-payment.mjs   # in a second terminal
```

**The whole script: examples/guides/accept-a-payment.mjs**

```js
// Accept a payment: fees, charge, capture on shipment, and a cancelled order.
//   node examples/guides/accept-a-payment.mjs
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

// Step 1. Preview the fees.
const total = { amountMinor: 15_900, currency: "SGD" };
const quote = await pay("POST", "/pay/v1/fee-quotes", { body: { merchant: "demo-shoes", total } });
console.log(`fee lines: ${quote.feeQuote.lines.map((l) => l.kind).join(", ")}`);

// Step 2. Get new signed evidence for this order, and send the charge with it at once.
const order = await newOrder(total.amountMinor);
const { instruction, charge } = await pay("POST", "/pay/v1/charges", { body: order.charge });
console.log(`charge ${instruction.id}: ${charge.status}`);

// Step 4. The charge has an order id, so it is held until the goods move: the merchant cannot capture it.
await pay("POST", `/pay/v1/charges/${instruction.id}/capture`, { as: "merchant", expect: 409 });
console.log("the merchant's own capture: 409, held until the goods ship");
const { orderId, cartHash } = order;
const proof = await evidence("/sim/v1/proofs", { orderId, cartHash, outcome: "shipped" });
const done = await pay("POST", "/pay/v1/proofs", { body: proof });
console.log(`signed delivery proof: ${done.action}`);
if (done.action !== "captured") throw new Error("the proof did not capture the charge");

// Cancel before capture: a second order, released without a charge.
const second = await newOrder(4_500);
const { instruction: held } = await pay("POST", "/pay/v1/charges", { body: second.charge });
const voided = await pay("POST", `/pay/v1/charges/${held.id}/void`, { as: "merchant" });
console.log(`charge ${held.id}: ${voided.status}`);
```

Is a port already in use? `SANDBOX_PORT=8180 SANDBOX_EVIDENCE_PORT=8190 node scripts/sandbox.mjs` moves the API and the
evidence stand-in. Then set `FOYU_PAY_URL` and `FOYU_PAY_EVIDENCE_URL` to the new addresses for the scripts.

## Keys

The sandbox and `docker compose up` come with these keys. They open nothing else:

| Key | Who it stands for | Use it to |
|---|---|---|
| `local_demo_shopper_key` | The shopping app | Send charges and proofs, refund its own charges, read receipts, set up webhooks |
| `local_demo_merchant_key` | The store `demo-shoes` | Capture, void and refund its charges, answer disputes, read receipts, set up webhooks |

Set these once, and every request on these pages runs in the same terminal:

```bash
export FOYU_PAY_URL=http://localhost:8080
export FOYU_PAY_KEY=local_demo_shopper_key
```

## Before you start

A charge is refused unless it carries three signed things, all made before Pay is called:

| Evidence | Signed by | What it proves |
|---|---|---|
| Intent mandate | The shopper's passkey, in FOYU ID | The agent may buy for this shopper, at these merchants, within these limits |
| Cart mandate | The shopper's passkey (or the intent mandate's auto-approve limit) | This exact basket, at this total, from this merchant |
| Decision token | FOYU Magister's policy engine | Magister allowed this order. The token is 60 seconds old at most and bound to the mandate, merchant, amount and cart hash |

In FOYU's own flows, FOYU Magister collects all three and calls Pay for you. Call Pay yourself only when you run
your own orchestrator against a sandbox. On your machine a stand-in at `http://localhost:8090` signs all three:

```bash
curl -s -X POST http://localhost:8090/sim/v1/orders -H "Content-Type: application/json" \
  -d '{"merchant":"demo-shoes","amountMinor":15900,"currency":"SGD","approval":"passkey_tap"}'
```

The answer's `charge` is the whole body for step 2. `POST /sim/v1/proofs` with the same answer's `orderId` and `cartHash`
and `"outcome":"shipped"` gives the signed delivery proof for step 4.

## 1. Preview the fees

Ask for a fee quote before anything is authorised. The same quote is attached to the instruction and to the receipt,
so the shopper is never charged a fee they were not shown. Add `shopperCurrency` to see the conversion the partner
will apply.

POST `/pay/v1/fee-quotes` · [reference](https://foyu.ai/docs/pay/reference/rest/#createfeequote)

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/fee-quotes" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"merchant":"demo-shoes","total":{"amountMinor":15900,"currency":"SGD"},"shopperCurrency":"USD"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/fee-quotes`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "merchant": "demo-shoes",
    "total": {
      "amountMinor": 15900,
      "currency": "SGD"
    },
    "shopperCurrency": "USD"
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/fee-quotes",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "merchant": "demo-shoes",
        "total": {
            "amountMinor": 15900,
            "currency": "SGD",
        },
        "shopperCurrency": "USD",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "feeQuote": {
    "currency": "SGD",
    "lines": [
      {
        "kind": "partner_processing",
        "label": "Card processing (merchant's own partner contract)",
        "amountMinor": 559,
        "payer": "merchant"
      },
      {
        "kind": "fx_spread",
        "label": "Currency conversion by the licensed partner: SGD to USD at mid 0.74000000 plus 0.80% (you pay 11861 USD minor units)",
        "amountMinor": 128,
        "payer": "shopper"
      }
    ],
    "collection": "application_fee",
    "shopperTotalMinor": 16028,
    "quotedAt": "2026-12-20T06:18:22.250Z"
  },
  "fx": {
    "from": "SGD",
    "to": "USD",
    "merchantMinor": 15900,
    "shopperMinor": 11861,
    "midRate": "0.74000000",
    "spreadBps": 80,
    "appliedRate": "0.74592000",
    "spreadMinor": 128,
    "rateSource": "SAMPLE (not market data)",
    "rateAsOf": "2026-12-20T06:18:22.250Z",
    "expiresAt": "2026-12-20T06:19:22.250Z",
    "collectedBy": "licensed_partner"
  },
  "livemode": false
}
```

## 2. Send the charge instruction

Send the order with its evidence. Pay checks every signature against FOYU ID's published keys and the decision token
against Magister's, then tells the partner to authorise the charge on the merchant's own account. Scope:
`charges:write`.

POST `/pay/v1/charges` · [reference](https://foyu.ai/docs/pay/reference/rest/#createcharge)

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/charges" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"mandateId":"im_9efb16c7-bce","policyDecisionId":"pd_dc63cb43a3a55463e278","proposalId":"prop_ebe7976b-410","merchant":"demo-shoes","total":{"amountMinor":15900,"currency":"SGD"},"orderId":"ord_6ba6f875-874","cartHash":"e2a6bdebf0893562fda4f73ce878599e458c33962ed06fb17de36d18780fef37","shopperApprovedAt":"2026-12-20T06:17:45.212Z","evidence":{"decisionToken":{"body":{"decisionId":"pd_dc63cb43a3a55463e278","proposalId":"prop_ebe7976b-410","mandateId":"im_9efb16c7-bce","merchant":"demo-shoes","amount":{"amountMinor":15900,"currency":"SGD"},"cartHash":"e2a6bdebf0893562fda4f73ce878599e458c33962ed06fb17de36d18780fef37","outcome":"ask","reasonsHash":"64fc02a57267d5c9ea30aad791987fae49743f9f5d5ef063e156b61ed6671cde","issuedAt":"2026-12-20T06:17:45.212Z","expiresAt":"2026-12-20T06:18:45.212Z"},"verificationMethod":"did:foyu:policy#k1","signature":"Gy7R6K62gDh2/k4GL2nxkWbSqjmOWkWZuzzxJJ/kD6hJGE5QEmLgqb/fA8n8ipUDbz6OsVju6eJhf4VE4QPmCw=="},"cart":{"orderId":"ord_6ba6f875-874","merchant":"demo-shoes","lines":[{"sku":"DEMO-1","qty":1,"totalMinor":15900}],"currency":"SGD"},"intentMandate":{"body":{"id":"im_9efb16c7-bce","principal":"did:foyu:shopper:demo","agent":"did:foyu:agent:demo","scope":{"merchants":["demo-shoes","demo-grocer","demo-books"]},"limits":[{"kind":"per_order","max":{"amountMinor":5000000,"currency":"SGD"}},{"kind":"auto_approve_below","max":{"amountMinor":20000,"currency":"SGD"}}],"validFrom":"2026-12-19T06:17:45.212Z","validTo":"2027-12-20T06:17:45.212Z"},"verificationMethod":"did:foyu:shopper:demo#passkey-1","signature":"uLfvMsZjjX/Nt+J8uuOuALMhu/r9TSGHuI9nua2hJ9qEERKfxx+qq2Df/Sa0/hvGfbA2RyhyFECy3NQgxrp0Cw=="},"cartMandate":{"body":{"type":"CartMandate","id":"cm_5686180e-f0e","intentMandateId":"im_9efb16c7-bce","principal":"did:foyu:shopper:demo","agent":"did:foyu:agent:demo","merchant":"demo-shoes","proposalId":"prop_ebe7976b-410","total":{"amountMinor":15900,"currency":"SGD"},"cartHash":"e2a6bdebf0893562fda4f73ce878599e458c33962ed06fb17de36d18780fef37","nonce":"f1fe3c00-0963-472c-bdb0-8a163d3d6c2b","approvedAt":"2026-12-20T06:17:45.212Z","approvalMethod":"passkey_tap","expiresAt":"2026-12-20T06:32:45.212Z"},"verificationMethod":"did:foyu:shopper:demo#passkey-1","signature":"GB4Mhuxpuaha3TuCpdT7M5U+JBJ1vsoNSg6WtqgR3MlLmXoJsd2E+tFK5b95HeATc+WvM0jQtbIZwNe0F7HMBw=="}}}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/charges`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "mandateId": "im_9efb16c7-bce",
    "policyDecisionId": "pd_dc63cb43a3a55463e278",
    "proposalId": "prop_ebe7976b-410",
    "merchant": "demo-shoes",
    "total": {
      "amountMinor": 15900,
      "currency": "SGD"
    },
    "orderId": "ord_6ba6f875-874",
    "cartHash": "e2a6bdebf0893562fda4f73ce878599e458c33962ed06fb17de36d18780fef37",
    "shopperApprovedAt": "2026-12-20T06:17:45.212Z",
    "evidence": {
      "decisionToken": {
        "body": {
          "decisionId": "pd_dc63cb43a3a55463e278",
          "proposalId": "prop_ebe7976b-410",
          "mandateId": "im_9efb16c7-bce",
          "merchant": "demo-shoes",
          "amount": {
            "amountMinor": 15900,
            "currency": "SGD"
          },
          "cartHash": "e2a6bdebf0893562fda4f73ce878599e458c33962ed06fb17de36d18780fef37",
          "outcome": "ask",
          "reasonsHash": "64fc02a57267d5c9ea30aad791987fae49743f9f5d5ef063e156b61ed6671cde",
          "issuedAt": "2026-12-20T06:17:45.212Z",
          "expiresAt": "2026-12-20T06:18:45.212Z"
        },
        "verificationMethod": "did:foyu:policy#k1",
        "signature": "Gy7R6K62gDh2/k4GL2nxkWbSqjmOWkWZuzzxJJ/kD6hJGE5QEmLgqb/fA8n8ipUDbz6OsVju6eJhf4VE4QPmCw=="
      },
      "cart": {
        "orderId": "ord_6ba6f875-874",
        "merchant": "demo-shoes",
        "lines": [
          {
            "sku": "DEMO-1",
            "qty": 1,
            "totalMinor": 15900
          }
        ],
        "currency": "SGD"
      },
      "intentMandate": {
        "body": {
          "id": "im_9efb16c7-bce",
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
          "validFrom": "2026-12-19T06:17:45.212Z",
          "validTo": "2027-12-20T06:17:45.212Z"
        },
        "verificationMethod": "did:foyu:shopper:demo#passkey-1",
        "signature": "uLfvMsZjjX/Nt+J8uuOuALMhu/r9TSGHuI9nua2hJ9qEERKfxx+qq2Df/Sa0/hvGfbA2RyhyFECy3NQgxrp0Cw=="
      },
      "cartMandate": {
        "body": {
          "type": "CartMandate",
          "id": "cm_5686180e-f0e",
          "intentMandateId": "im_9efb16c7-bce",
          "principal": "did:foyu:shopper:demo",
          "agent": "did:foyu:agent:demo",
          "merchant": "demo-shoes",
          "proposalId": "prop_ebe7976b-410",
          "total": {
            "amountMinor": 15900,
            "currency": "SGD"
          },
          "cartHash": "e2a6bdebf0893562fda4f73ce878599e458c33962ed06fb17de36d18780fef37",
          "nonce": "f1fe3c00-0963-472c-bdb0-8a163d3d6c2b",
          "approvedAt": "2026-12-20T06:17:45.212Z",
          "approvalMethod": "passkey_tap",
          "expiresAt": "2026-12-20T06:32:45.212Z"
        },
        "verificationMethod": "did:foyu:shopper:demo#passkey-1",
        "signature": "GB4Mhuxpuaha3TuCpdT7M5U+JBJ1vsoNSg6WtqgR3MlLmXoJsd2E+tFK5b95HeATc+WvM0jQtbIZwNe0F7HMBw=="
      }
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/charges",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "mandateId": "im_9efb16c7-bce",
        "policyDecisionId": "pd_dc63cb43a3a55463e278",
        "proposalId": "prop_ebe7976b-410",
        "merchant": "demo-shoes",
        "total": {
            "amountMinor": 15900,
            "currency": "SGD",
        },
        "orderId": "ord_6ba6f875-874",
        "cartHash": "e2a6bdebf0893562fda4f73ce878599e458c33962ed06fb17de36d18780fef37",
        "shopperApprovedAt": "2026-12-20T06:17:45.212Z",
        "evidence": {
            "decisionToken": {
                "body": {
                    "decisionId": "pd_dc63cb43a3a55463e278",
                    "proposalId": "prop_ebe7976b-410",
                    "mandateId": "im_9efb16c7-bce",
                    "merchant": "demo-shoes",
                    "amount": {
                        "amountMinor": 15900,
                        "currency": "SGD",
                    },
                    "cartHash": "e2a6bdebf0893562fda4f73ce878599e458c33962ed06fb17de36d18780fef37",
                    "outcome": "ask",
                    "reasonsHash": "64fc02a57267d5c9ea30aad791987fae49743f9f5d5ef063e156b61ed6671cde",
                    "issuedAt": "2026-12-20T06:17:45.212Z",
                    "expiresAt": "2026-12-20T06:18:45.212Z",
                },
                "verificationMethod": "did:foyu:policy#k1",
                "signature": "Gy7R6K62gDh2/k4GL2nxkWbSqjmOWkWZuzzxJJ/kD6hJGE5QEmLgqb/fA8n8ipUDbz6OsVju6eJhf4VE4QPmCw==",
            },
            "cart": {
                "orderId": "ord_6ba6f875-874",
                "merchant": "demo-shoes",
                "lines": [
                    {
                        "sku": "DEMO-1",
                        "qty": 1,
                        "totalMinor": 15900,
                    },
                ],
                "currency": "SGD",
            },
            "intentMandate": {
                "body": {
                    "id": "im_9efb16c7-bce",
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
                    "validFrom": "2026-12-19T06:17:45.212Z",
                    "validTo": "2027-12-20T06:17:45.212Z",
                },
                "verificationMethod": "did:foyu:shopper:demo#passkey-1",
                "signature": "uLfvMsZjjX/Nt+J8uuOuALMhu/r9TSGHuI9nua2hJ9qEERKfxx+qq2Df/Sa0/hvGfbA2RyhyFECy3NQgxrp0Cw==",
            },
            "cartMandate": {
                "body": {
                    "type": "CartMandate",
                    "id": "cm_5686180e-f0e",
                    "intentMandateId": "im_9efb16c7-bce",
                    "principal": "did:foyu:shopper:demo",
                    "agent": "did:foyu:agent:demo",
                    "merchant": "demo-shoes",
                    "proposalId": "prop_ebe7976b-410",
                    "total": {
                        "amountMinor": 15900,
                        "currency": "SGD",
                    },
                    "cartHash": "e2a6bdebf0893562fda4f73ce878599e458c33962ed06fb17de36d18780fef37",
                    "nonce": "f1fe3c00-0963-472c-bdb0-8a163d3d6c2b",
                    "approvedAt": "2026-12-20T06:17:45.212Z",
                    "approvalMethod": "passkey_tap",
                    "expiresAt": "2026-12-20T06:32:45.212Z",
                },
                "verificationMethod": "did:foyu:shopper:demo#passkey-1",
                "signature": "GB4Mhuxpuaha3TuCpdT7M5U+JBJ1vsoNSg6WtqgR3MlLmXoJsd2E+tFK5b95HeATc+WvM0jQtbIZwNe0F7HMBw==",
            },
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
  "instruction": {
    "id": "pi_0642532c9f0ba4829533",
    "policyDecisionId": "pd_dc63cb43a3a55463e278",
    "status": "sent_to_partner",
    "partnerMode": "test",
    "created": true,
    "feeQuote": {
      "currency": "SGD",
      "lines": [
        {
          "kind": "partner_processing",
          "label": "Card processing (merchant's own partner contract)",
          "amountMinor": 559,
          "payer": "merchant"
        }
      ],
      "collection": "application_fee",
      "shopperTotalMinor": 15900,
      "quotedAt": "2026-12-20T06:17:45.233Z"
    }
  },
  "charge": {
    "id": "pi_0642532c9f0ba4829533",
    "status": "authorised",
    "chargeId": "pi_sim_fbdee061d20b415e9351",
    "partner": "stripe-connect",
    "mandateId": "im_9efb16c7-bce",
    "proposalId": "prop_ebe7976b-410",
    "orderId": "ord_6ba6f875-874",
    "merchant": "demo-shoes",
    "total": {
      "currency": "SGD",
      "amountMinor": 15900
    },
    "refundedMinor": 0,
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
      "quotedAt": "2026-12-20T06:17:45.233Z",
      "collection": "application_fee",
      "shopperTotalMinor": 15900
    },
    "receiptId": "rcpt_0642532c9f0ba4829533",
    "hold": {
      "expiresAt": "2026-12-27T06:17:45.241Z",
      "releaseOn": "shipment"
    },
    "updatedAt": "2026-12-20T06:17:45.241Z",
    "livemode": false
  }
}
```

The answer has two parts: `instruction`, what Pay sent to the partner, and `charge`, where the payment stands.
`charge.status` tells you what to do next:

| Status | Meaning | What to do |
|---|---|---|
| `authorised` | The partner holds the money on the shopper's card | Capture on shipment (step 4) |
| `needs_shopper` | The partner wants 3-D Secure, or a bank rail needs the shopper (a PayNow QR) | Send the shopper to `nextAction.url`, then step 3 |
| `pending` | A bank debit (ACH, SEPA) is settling | Wait for `charge.captured` or `charge.voided` on your [webhook](https://foyu.ai/docs/pay/guides/webhooks/) |
| `rejected` | The partner declined | Nothing was charged; the shopper can pay another way |

A charge without valid evidence is refused with `422 instruction-refused`, and nothing reaches the partner.

## 3. After 3-D Secure, confirm

When the shopper comes back from the partner's 3-D Secure page, ask Pay to check with the partner.

POST `/pay/v1/charges/{id}/confirm` · [reference](https://foyu.ai/docs/pay/reference/rest/#confirmcharge)

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/charges/pi_d090f0d6d99494832a53/confirm" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/charges/pi_d090f0d6d99494832a53/confirm`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/charges/pi_d090f0d6d99494832a53/confirm",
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
  "id": "pi_d090f0d6d99494832a53",
  "status": "authorised",
  "chargeId": "pi_sim_9e0ece8de0cf4e8496c4",
  "partner": "stripe-connect",
  "mandateId": "im_be080eb0-0ec",
  "proposalId": "prop_45bdb823-56c",
  "orderId": "ord_b8d34fe9-7e0",
  "merchant": "demo-shoes",
  "total": {
    "currency": "SGD",
    "amountMinor": 15900
  },
  "refundedMinor": 0,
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
    "quotedAt": "2026-12-20T06:17:47.270Z",
    "collection": "application_fee",
    "shopperTotalMinor": 15900
  },
  "receiptId": "rcpt_d090f0d6d99494832a53",
  "hold": {
    "expiresAt": "2026-12-27T06:17:47.273Z",
    "releaseOn": "shipment"
  },
  "updatedAt": "2026-12-20T06:17:47.273Z",
  "livemode": false
}
```

## 4. Capture when the goods ship

A charge with an `orderId` and a `cartHash` is held until delivery: the shopper pays when the goods move, not on the
merchant's word. Send the signed delivery proof from FOYU Promise or Magister. Scope: `proofs:write`.

POST `/pay/v1/proofs` · [reference](https://foyu.ai/docs/pay/reference/rest/#submitproof)

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/proofs" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"body":{"id":"dp_087b3c93-496","orderId":"ord_6ba6f875-874","cartHash":"e2a6bdebf0893562fda4f73ce878599e458c33962ed06fb17de36d18780fef37","outcome":"shipped","issuer":"foyu-promise","source":"carrier","evidence":{"carrier":"DEMO-POST","trackingRef":"TRKA2D422A7","reference":"TRKA2D422A7","observedAt":"2026-12-20T06:17:45.263Z"},"issuedAt":"2026-12-20T06:17:45.263Z"},"verificationMethod":"did:foyu:promise#k1","signature":"74JMr3RVzdSHADN2Mn4T6A7qvAmcY2ylUyjerPYlbQRWW7eZEbaGSLtbQ/+LHfluXNpPeWP7U4/qAP42DDbaAQ=="}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/proofs`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "body": {
      "id": "dp_087b3c93-496",
      "orderId": "ord_6ba6f875-874",
      "cartHash": "e2a6bdebf0893562fda4f73ce878599e458c33962ed06fb17de36d18780fef37",
      "outcome": "shipped",
      "issuer": "foyu-promise",
      "source": "carrier",
      "evidence": {
        "carrier": "DEMO-POST",
        "trackingRef": "TRKA2D422A7",
        "reference": "TRKA2D422A7",
        "observedAt": "2026-12-20T06:17:45.263Z"
      },
      "issuedAt": "2026-12-20T06:17:45.263Z"
    },
    "verificationMethod": "did:foyu:promise#k1",
    "signature": "74JMr3RVzdSHADN2Mn4T6A7qvAmcY2ylUyjerPYlbQRWW7eZEbaGSLtbQ/+LHfluXNpPeWP7U4/qAP42DDbaAQ=="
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/proofs",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "body": {
            "id": "dp_087b3c93-496",
            "orderId": "ord_6ba6f875-874",
            "cartHash": "e2a6bdebf0893562fda4f73ce878599e458c33962ed06fb17de36d18780fef37",
            "outcome": "shipped",
            "issuer": "foyu-promise",
            "source": "carrier",
            "evidence": {
                "carrier": "DEMO-POST",
                "trackingRef": "TRKA2D422A7",
                "reference": "TRKA2D422A7",
                "observedAt": "2026-12-20T06:17:45.263Z",
            },
            "issuedAt": "2026-12-20T06:17:45.263Z",
        },
        "verificationMethod": "did:foyu:promise#k1",
        "signature": "74JMr3RVzdSHADN2Mn4T6A7qvAmcY2ylUyjerPYlbQRWW7eZEbaGSLtbQ/+LHfluXNpPeWP7U4/qAP42DDbaAQ==",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "proofId": "dp_087b3c93-496",
  "instructionId": "pi_0642532c9f0ba4829533",
  "outcome": "shipped",
  "action": "captured",
  "charge": {
    "id": "pi_0642532c9f0ba4829533",
    "status": "captured",
    "chargeId": "pi_sim_fbdee061d20b415e9351",
    "partner": "stripe-connect",
    "mandateId": "im_9efb16c7-bce",
    "proposalId": "prop_ebe7976b-410",
    "orderId": "ord_6ba6f875-874",
    "merchant": "demo-shoes",
    "total": {
      "currency": "SGD",
      "amountMinor": 15900
    },
    "refundedMinor": 0,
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
      "quotedAt": "2026-12-20T06:17:45.233Z",
      "collection": "application_fee",
      "shopperTotalMinor": 15900
    },
    "receiptId": "rcpt_0642532c9f0ba4829533",
    "hold": {
      "expiresAt": "2026-12-27T06:17:45.241Z",
      "releaseOn": "shipment"
    },
    "updatedAt": "2026-12-20T06:17:45.281Z",
    "livemode": false
  }
}
```

The answer's `action` is `captured`, `refunded`, `partially_refunded`, `recorded` or `already_done`. A merchant's own
`POST /charges/{id}/capture` answers `409` for a held charge.

A charge that is not held (no order id) is captured by the merchant directly:

POST `/pay/v1/charges/{id}/capture` · [reference](https://foyu.ai/docs/pay/reference/rest/#capturecharge)

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/charges/pi_abb6694a6c26cba37a71/capture" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/charges/pi_abb6694a6c26cba37a71/capture`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/charges/pi_abb6694a6c26cba37a71/capture",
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
  "id": "pi_abb6694a6c26cba37a71",
  "status": "captured",
  "chargeId": "pi_sim_3192fe54eb9c46959bf1",
  "partner": "stripe-connect",
  "mandateId": "im_93e57d42-4b8",
  "proposalId": "prop_d4a84375-341",
  "merchant": "demo-shoes",
  "total": {
    "currency": "SGD",
    "amountMinor": 4500
  },
  "refundedMinor": 0,
  "feeQuote": {
    "lines": [
      {
        "kind": "partner_processing",
        "label": "Card processing (merchant's own partner contract)",
        "payer": "merchant",
        "amountMinor": 194
      }
    ],
    "currency": "SGD",
    "quotedAt": "2026-12-20T06:17:45.571Z",
    "collection": "application_fee",
    "shopperTotalMinor": 4500
  },
  "receiptId": "rcpt_abb6694a6c26cba37a71",
  "updatedAt": "2026-12-20T06:17:45.583Z",
  "livemode": false
}
```

## Cancel before capture

Void an authorisation to release the shopper's money without a charge.

POST `/pay/v1/charges/{id}/void` · [reference](https://foyu.ai/docs/pay/reference/rest/#voidcharge)

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/charges/pi_916db4e4a19a72952a90/void" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/charges/pi_916db4e4a19a72952a90/void`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/charges/pi_916db4e4a19a72952a90/void",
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
  "id": "pi_916db4e4a19a72952a90",
  "status": "voided",
  "chargeId": "pi_sim_1469caf0f6854aa0a6d2",
  "partner": "stripe-connect",
  "mandateId": "im_579832e1-b4c",
  "proposalId": "prop_f058f533-9e2",
  "orderId": "ord_f53e7541-f02",
  "merchant": "demo-shoes",
  "total": {
    "currency": "SGD",
    "amountMinor": 15900
  },
  "refundedMinor": 0,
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
    "quotedAt": "2026-12-20T06:17:45.547Z",
    "collection": "application_fee",
    "shopperTotalMinor": 15900
  },
  "receiptId": "rcpt_916db4e4a19a72952a90",
  "hold": {
    "expiresAt": "2026-12-27T06:17:45.553Z",
    "releaseOn": "shipment"
  },
  "updatedAt": "2026-12-20T06:17:45.599Z",
  "livemode": false
}
```

## Next

- [Refunds, returns and exchanges](https://foyu.ai/docs/pay/guides/refunds-and-returns/)
- [Listen for events with webhooks](https://foyu.ai/docs/pay/guides/webhooks/)
- [Verify a receipt](https://foyu.ai/docs/pay/guides/verify-a-receipt/)

---
Source: https://foyu.ai/docs/pay/guides/accept-a-payment/
