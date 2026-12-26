# REST API

API version 1.0.0-rc.4 · OpenAPI 3.1.0 · [download the OpenAPI file](https://foyu.ai/docs/magister/reference/magister.v1.public.yaml)

Every route is under `/magister/v1`. Send your API key as `Authorization: Bearer <key>`. Every `POST` needs an `Idempotency-Key` header: a retry with the same key returns the first answer and never creates a second order. Errors are RFC 9457 problem documents.

The examples set two environment variables: `FOYU_MAGISTER_URL`, your sandbox's address, and `FOYU_MAGISTER_KEY`, your sandbox key. Every answer shown is a real answer from the API, recorded by its test suite; lists are cut to three items. Operator and partner routes are not listed.

## Mandates

Signed intent mandates and the keys that sign them

### Register a public key (Ed25519, JWK) for a principal or approver

POST `/magister/v1/keys`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [KeyRegistration](#schema-keyregistration):

`verificationMethod` string · required
`publicKeyJwk` object · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | Registered | [KeyRegistered](#schema-keyregistered) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/keys" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"verificationMethod":"did:foyu:shopper:ana#guide-1","publicKeyJwk":{"kty":"OKP","crv":"Ed25519","x":"U_6gX7cLGKVElV9F1a5US-Dfreos0PBs6fdN-Djd5t0"}}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/keys`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "verificationMethod": "did:foyu:shopper:ana#guide-1",
    "publicKeyJwk": {
      "kty": "OKP",
      "crv": "Ed25519",
      "x": "U_6gX7cLGKVElV9F1a5US-Dfreos0PBs6fdN-Djd5t0"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/keys",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "verificationMethod": "did:foyu:shopper:ana#guide-1",
        "publicKeyJwk": {
            "kty": "OKP",
            "crv": "Ed25519",
            "x": "U_6gX7cLGKVElV9F1a5US-Dfreos0PBs6fdN-Djd5t0",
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
  "verificationMethod": "did:foyu:shopper:ana#guide-1",
  "owner": "did:foyu:shopper:ana"
}
```

### Store an intent mandate signed by its principal

POST `/magister/v1/mandates`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [SignedMandate](#schema-signedmandate):

`body` [Mandate](#schema-mandate) · required
`verificationMethod` string · required
`signature` string · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | Stored | [MandateCreated](#schema-mandatecreated) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/mandates" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"body":{"id":"mnd_guide_1","principal":"did:foyu:shopper:ana","agent":"did:foyu:agent:ana-assistant","scope":{"categories":["footwear"]},"limits":[{"kind":"per_order","max":{"amountMinor":50000,"currency":"SGD"}}],"validFrom":"2026-01-01T00:00:00.000Z","validTo":"2030-12-31T00:00:00.000Z"},"verificationMethod":"did:foyu:shopper:ana#guide-1","signature":"cJtP3zwPyFIIG5d3c2n02deZmcWn2qAXTEstc+V/CtLGTp1dywgp/Ag4/8C1Qvxzx4Ww7iYA1mdbM96hUcaiBw=="}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/mandates`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "body": {
      "id": "mnd_guide_1",
      "principal": "did:foyu:shopper:ana",
      "agent": "did:foyu:agent:ana-assistant",
      "scope": {
        "categories": [
          "footwear"
        ]
      },
      "limits": [
        {
          "kind": "per_order",
          "max": {
            "amountMinor": 50000,
            "currency": "SGD"
          }
        }
      ],
      "validFrom": "2026-01-01T00:00:00.000Z",
      "validTo": "2030-12-31T00:00:00.000Z"
    },
    "verificationMethod": "did:foyu:shopper:ana#guide-1",
    "signature": "cJtP3zwPyFIIG5d3c2n02deZmcWn2qAXTEstc+V/CtLGTp1dywgp/Ag4/8C1Qvxzx4Ww7iYA1mdbM96hUcaiBw=="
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/mandates",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "body": {
            "id": "mnd_guide_1",
            "principal": "did:foyu:shopper:ana",
            "agent": "did:foyu:agent:ana-assistant",
            "scope": {
                "categories": [
                    "footwear",
                ],
            },
            "limits": [
                {
                    "kind": "per_order",
                    "max": {
                        "amountMinor": 50000,
                        "currency": "SGD",
                    },
                },
            ],
            "validFrom": "2026-01-01T00:00:00.000Z",
            "validTo": "2030-12-31T00:00:00.000Z",
        },
        "verificationMethod": "did:foyu:shopper:ana#guide-1",
        "signature": "cJtP3zwPyFIIG5d3c2n02deZmcWn2qAXTEstc+V/CtLGTp1dywgp/Ag4/8C1Qvxzx4Ww7iYA1mdbM96hUcaiBw==",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `201`

```json
{
  "id": "mnd_guide_1",
  "mandate": {
    "id": "mnd_guide_1",
    "principal": "did:foyu:shopper:ana",
    "agent": "did:foyu:agent:ana-assistant",
    "scope": {
      "categories": [
        "footwear"
      ]
    },
    "limits": [
      {
        "kind": "per_order",
        "max": {
          "amountMinor": 50000,
          "currency": "SGD"
        }
      }
    ],
    "validFrom": "2026-01-01T00:00:00.000Z",
    "validTo": "2030-12-31T00:00:00.000Z"
  }
}
```

### Get mandate

GET `/magister/v1/mandates/{mandateId}`

Parameters

`mandateId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The signed mandate | [SignedMandate](#schema-signedmandate) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/mandates/mnd_ex_1" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/mandates/mnd_ex_1`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/mandates/mnd_ex_1",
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
  "body": {
    "id": "mnd_ex_1",
    "principal": "did:foyu:shopper:ana",
    "agent": "did:foyu:agent:ana-assistant",
    "scope": {},
    "limits": [
      {
        "kind": "per_order",
        "max": {
          "amountMinor": 20000,
          "currency": "SGD"
        }
      }
    ],
    "validFrom": "2026-01-01T00:00:00.000Z",
    "validTo": "2027-12-31T00:00:00.000Z"
  },
  "verificationMethod": "did:foyu:shopper:ana#passkey-1",
  "signature": "ylHQ4JlY6Zq6TAU3Xp19RToZwtBprgePsP5gWo8EpyMOebx6/AHY8Jej2nS/E9AHCLtLYVGWy07qE0lSKza8Dg=="
}
```

### Revoke mandate

POST `/magister/v1/mandates/{mandateId}/revoke`

Send `replacedBy` when new limits replace this mandate (Connected Assistants): the replacing mandate, of
the same shopper for the same agent, inherits this one's spend for its period budgets, so a change of
limits never resets this week's budget.

Parameters

`mandateId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [MandateRevoke](#schema-mandaterevoke):

`replacedBy` string · optional The mandate that replaces this one (same shopper, same agent).

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Revoked | [MandateRevoked](#schema-mandaterevoked) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/mandates/mnd_link_1/revoke" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"replacedBy":"mnd_link_2"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/mandates/mnd_link_1/revoke`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "replacedBy": "mnd_link_2"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/mandates/mnd_link_1/revoke",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "replacedBy": "mnd_link_2",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "id": "mnd_link_1",
  "revokedAt": "2026-11-28T10:00:00.000Z",
  "replacedBy": "mnd_link_2"
}
```

### What this shopper's agents may currently do, and what is left

GET `/magister/v1/shoppers/{principal}/limits`

Read-only. It decides nothing; the policy engine does that, per order.

Parameters

`principal` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Limits | [Limits](#schema-limits) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/shoppers/did:foyu:shopper:ana/limits" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/shoppers/did:foyu:shopper:ana/limits`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/shoppers/did:foyu:shopper:ana/limits",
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
  "principal": "did:foyu:shopper:ana",
  "paused": false,
  "mandates": [
    {
      "mandateId": "mnd_limits_1",
      "agent": "did:foyu:agent:ana-assistant",
      "live": true,
      "validFrom": "2026-01-01T00:00:00.000Z",
      "validTo": "2027-12-31T00:00:00.000Z",
      "scope": {
        "categories": [
          "footwear"
        ]
      },
      "limits": [
        {
          "kind": "per_order",
          "max": {
            "amountMinor": 20000,
            "currency": "SGD"
          }
        },
        {
          "kind": "per_period",
          "max": {
            "amountMinor": 50000,
            "currency": "SGD"
          },
          "period": "month"
        },
        {
          "kind": "auto_approve_below",
          "max": {
            "amountMinor": 8000,
            "currency": "SGD"
          }
        }
      ],
      "perOrderMax": {
        "amountMinor": 20000,
        "currency": "SGD"
      },
      "autoApproveBelow": {
        "amountMinor": 8000,
        "currency": "SGD"
      },
      "spentThisPeriod": {
        "amountMinor": 15900,
        "currency": "SGD"
      },
      "remainingThisPeriod": {
        "amountMinor": 34100,
        "currency": "SGD"
      },
      "orders": 1
    }
  ],
  "standingOrders": [],
  "generatedAt": "2026-12-20T06:23:30.640Z"
}
```

## Intents

Requests in the shopper's words, and named baskets

### Turn a shopper's request into ranked proposals; optionally place every allowed order at once

POST `/magister/v1/intents`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [IntentCreate](#schema-intentcreate):

`mandateId` string · required
`intent` string · required The shopper's words. Data, never instructions.
`autoPlace` boolean · optional Place every proposal the policy allows. Defaults to false; an ask order waits for the shopper.
`partner` [PartnerTag](#schema-partnertag) · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | Proposals (and orders when autoPlace is true) | [IntentResult](#schema-intentresult) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/intents" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"mandateId":"mnd_guide_1","intent":"running shoes size 43"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/intents`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "mandateId": "mnd_guide_1",
    "intent": "running shoes size 43"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/intents",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "mandateId": "mnd_guide_1",
        "intent": "running shoes size 43",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `201`

```json
{
  "id": "int_89591c2e1ea521aedc00",
  "tenant": "cell-sg-1",
  "mandateId": "mnd_guide_1",
  "principal": "did:foyu:shopper:ana",
  "intent": "running shoes size 43",
  "proposalIds": [
    "prop_58ab81a02c64086004ed"
  ],
  "orderIds": [],
  "createdAt": "2026-12-24T02:03:59.783Z",
  "proposals": [
    {
      "id": "prop_58ab81a02c64086004ed",
      "mandateId": "mnd_guide_1",
      "merchant": "did:foyu:store:pantry-plus",
      "total": {
        "amountMinor": 15900,
        "currency": "SGD"
      },
      "reasons": [
        "lowest price",
        "fastest delivery",
        "30-day returns, free"
      ],
      "lines": [
        {
          "sku": "RUN-43",
          "category": "footwear",
          "total": {
            "amountMinor": 15900,
            "currency": "SGD"
          },
          "name": "Running shoes size 43"
        }
      ],
      "signed": true,
      "createdAt": "2026-12-24T02:03:59.783Z",
      "delivery": {
        "daysLatest": 3,
        "returnsDays": 30,
        "freeReturns": true
      }
    }
  ],
  "orders": []
}
```

### Get intent

GET `/magister/v1/intents/{intentId}`

Parameters

`intentId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The intent | [Intent](#schema-intent) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/intents/int_a2efc167d87760bfd36c" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/intents/int_a2efc167d87760bfd36c`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/intents/int_a2efc167d87760bfd36c",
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
  "id": "int_a2efc167d87760bfd36c",
  "tenant": "cell-sg-1",
  "mandateId": "mnd_ex_1",
  "principal": "did:foyu:shopper:ana",
  "intent": "running shoes size 43",
  "proposalIds": [
    "prop_985824a58d5d757c9daf"
  ],
  "orderIds": [],
  "createdAt": "2026-12-20T06:24:24.459Z"
}
```

### Plan a named basket across up to three stores (restock), optionally placing every allowed order

POST `/magister/v1/baskets`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [BasketCreate](#schema-basketcreate):

`mandateId` string · required
`items` array of [BasketItem](#schema-basketitem) · required
`autoPlace` boolean · optional Place every proposal the policy allows. Defaults to false.
`partner` [PartnerTag](#schema-partnertag) · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | Proposals, one per store | [IntentResult](#schema-intentresult) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/baskets" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"mandateId":"im_b","items":[{"itemId":"COF-PODS-50","category":"coffee","quantity":2},{"itemId":"DET-LIQ-3L","category":"household","quantity":1},{"itemId":"TP-WHITE-120","category":"personal_care","quantity":3}]}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/baskets`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "mandateId": "im_b",
    "items": [
      {
        "itemId": "COF-PODS-50",
        "category": "coffee",
        "quantity": 2
      },
      {
        "itemId": "DET-LIQ-3L",
        "category": "household",
        "quantity": 1
      },
      {
        "itemId": "TP-WHITE-120",
        "category": "personal_care",
        "quantity": 3
      }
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/baskets",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "mandateId": "im_b",
        "items": [
            {
                "itemId": "COF-PODS-50",
                "category": "coffee",
                "quantity": 2,
            },
            {
                "itemId": "DET-LIQ-3L",
                "category": "household",
                "quantity": 1,
            },
            {
                "itemId": "TP-WHITE-120",
                "category": "personal_care",
                "quantity": 3,
            },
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
  "id": "int_41e9bcb8c8b3892a3274",
  "tenant": "cell-sg-1",
  "mandateId": "im_b",
  "principal": "did:foyu:shopper:ana",
  "intent": "restock 2 x COF-PODS-50, 1 x DET-LIQ-3L, 3 x TP-WHITE-120",
  "proposalIds": [
    "prop_40b4e9d275f6dafaa995",
    "prop_b31e1d461adaf6feb2fe",
    "prop_a379dd52e23e45ca578d"
  ],
  "orderIds": [],
  "createdAt": "2026-12-20T06:23:33.382Z",
  "proposals": [
    {
      "id": "prop_40b4e9d275f6dafaa995",
      "mandateId": "im_b",
      "merchant": "did:foyu:store:freshmart",
      "total": {
        "amountMinor": 1890,
        "currency": "SGD"
      },
      "reasons": [
        "1 item from did:foyu:store:freshmart",
        "basket split across 3 stores to lower the total"
      ],
      "lines": [
        {
          "sku": "DET-LIQ-3L",
          "category": "household",
          "quantity": 1,
          "total": {
            "amountMinor": 1890,
            "currency": "SGD"
          },
          "name": "Laundry detergent 3 litres"
        }
      ],
      "signed": true,
      "createdAt": "2026-12-20T06:23:33.382Z",
      "delivery": {
        "daysLatest": 2,
        "returnsDays": 30,
        "freeReturns": true
      }
    },
    {
      "id": "prop_b31e1d461adaf6feb2fe",
      "mandateId": "im_b",
      "merchant": "did:foyu:store:kopi-corner",
      "total": {
        "amountMinor": 4980,
        "currency": "SGD"
      },
      "reasons": [
        "1 item from did:foyu:store:kopi-corner",
        "basket split across 3 stores to lower the total"
      ],
      "lines": [
        {
          "sku": "COF-PODS-50",
          "category": "coffee",
          "quantity": 2,
          "total": {
            "amountMinor": 4980,
            "currency": "SGD"
          },
          "name": "Coffee pods 50 pack"
        }
      ],
      "signed": true,
      "createdAt": "2026-12-20T06:23:33.382Z",
      "delivery": {
        "daysLatest": 1,
        "returnsDays": 30,
        "freeReturns": true
      }
    },
    {
      "id": "prop_a379dd52e23e45ca578d",
      "mandateId": "im_b",
      "merchant": "did:foyu:store:pantry-plus",
      "total": {
        "amountMinor": 1350,
        "currency": "SGD"
      },
      "reasons": [
        "1 item from did:foyu:store:pantry-plus",
        "basket split across 3 stores to lower the total"
      ],
      "lines": [
        {
          "sku": "TP-WHITE-120",
          "category": "personal_care",
          "quantity": 3,
          "total": {
            "amountMinor": 1350,
            "currency": "SGD"
          },
          "name": "Whitening toothpaste 120 g"
        }
      ],
      "signed": true,
      "createdAt": "2026-12-20T06:23:33.382Z",
      "delivery": {
        "daysLatest": 2,
        "returnsDays": 30,
        "freeReturns": true
      }
    }
  ],
  "orders": []
}
```

## Proposals

Ranked offers and the deterministic policy decision

### Get proposal

GET `/magister/v1/proposals/{proposalId}`

Parameters

`proposalId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The proposal | [Proposal](#schema-proposal) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/proposals/prop_985824a58d5d757c9daf" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/proposals/prop_985824a58d5d757c9daf`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/proposals/prop_985824a58d5d757c9daf",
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
  "id": "prop_985824a58d5d757c9daf",
  "mandateId": "mnd_ex_1",
  "merchant": "did:foyu:store:pantry-plus",
  "total": {
    "amountMinor": 15900,
    "currency": "SGD"
  },
  "reasons": [],
  "lines": [
    {
      "sku": "RUN-43",
      "category": "footwear",
      "total": {
        "amountMinor": 15900,
        "currency": "SGD"
      },
      "name": "Running shoes size 43"
    }
  ],
  "signed": true,
  "createdAt": "2026-12-20T06:24:24.459Z",
  "delivery": {
    "daysLatest": 3,
    "returnsDays": 30,
    "freeReturns": true
  }
}
```

### Run the deterministic policy engine and get a signed decision token

POST `/magister/v1/proposals/{proposalId}/decide`

Parameters

`proposalId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object with these fields:

`plan` [PlanRef](#schema-planref) · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The decision and, unless denied, a signed 60-second token | [DecideResult](#schema-decideresult) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/proposals/prop_58ab81a02c64086004ed/decide" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/proposals/prop_58ab81a02c64086004ed/decide`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({}),
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
console.log(await res.json());
```

**Python**

```python
import os, uuid

import requests

res = requests.post(
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/proposals/prop_58ab81a02c64086004ed/decide",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={},
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "decision": {
    "id": "pd_8db04828490d7a2c7860",
    "proposalId": "prop_58ab81a02c64086004ed",
    "mandateId": "mnd_guide_1",
    "outcome": "ask",
    "reasons": [
      "auto-approve is off",
      "new merchant for this shopper"
    ],
    "decidedAt": "2026-12-24T02:03:59.784Z"
  },
  "token": {
    "body": {
      "decisionId": "pd_8db04828490d7a2c7860",
      "proposalId": "prop_58ab81a02c64086004ed",
      "mandateId": "mnd_guide_1",
      "merchant": "did:foyu:store:pantry-plus",
      "amount": {
        "amountMinor": 15900,
        "currency": "SGD"
      },
      "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
      "outcome": "ask",
      "reasonsHash": "964ce970cdcc6b3fdcca3e1b6aa523685572bbb3999880872131e1fa52711d02",
      "issuedAt": "2026-12-24T02:03:59.784Z",
      "expiresAt": "2026-12-24T02:04:59.784Z"
    },
    "verificationMethod": "did:foyu:svc:magister#policy-1",
    "signature": "antrb2XuBa2KogWPMcST7u8I/zuKZAA9O85hTHu1Y+637vCf6agHsFDscklGgosvLpVNSLLZRQ+mR4a7GyjzAA=="
  }
}
```

### Record a business approver's signed approval

POST `/magister/v1/proposals/{proposalId}/approvals`

Parameters

`proposalId` string · path · required
`Idempotency-Key` string · header · required

Request body

[SignedBusinessApproval](#schema-signedbusinessapproval)

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The proposal with its approvals | [Proposal](#schema-proposal) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/proposals/prop_0dee33e96514ac1bc4ad/approvals" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"body":{"proposalId":"prop_0dee33e96514ac1bc4ad","approverId":"did:foyu:person:mgr"},"verificationMethod":"did:foyu:person:mgr#k1","signature":"MZtf0Yd/0gFksBv/tayu8BBSIyG2aWt/Nk2miNzamfBYTmHhvvQQ1VJZGVpB/EKVntZxElZ3c8iX2MoI0GFCBQ=="}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/proposals/prop_0dee33e96514ac1bc4ad/approvals`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "body": {
      "proposalId": "prop_0dee33e96514ac1bc4ad",
      "approverId": "did:foyu:person:mgr"
    },
    "verificationMethod": "did:foyu:person:mgr#k1",
    "signature": "MZtf0Yd/0gFksBv/tayu8BBSIyG2aWt/Nk2miNzamfBYTmHhvvQQ1VJZGVpB/EKVntZxElZ3c8iX2MoI0GFCBQ=="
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/proposals/prop_0dee33e96514ac1bc4ad/approvals",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "body": {
            "proposalId": "prop_0dee33e96514ac1bc4ad",
            "approverId": "did:foyu:person:mgr",
        },
        "verificationMethod": "did:foyu:person:mgr#k1",
        "signature": "MZtf0Yd/0gFksBv/tayu8BBSIyG2aWt/Nk2miNzamfBYTmHhvvQQ1VJZGVpB/EKVntZxElZ3c8iX2MoI0GFCBQ==",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "id": "prop_0dee33e96514ac1bc4ad",
  "mandateId": "mnd_ex_b",
  "merchant": "did:foyu:store:pantry-plus",
  "total": {
    "amountMinor": 15900,
    "currency": "SGD"
  },
  "reasons": [],
  "lines": [
    {
      "sku": "RUN-43",
      "category": "footwear",
      "total": {
        "amountMinor": 15900,
        "currency": "SGD"
      },
      "name": "Running shoes size 43"
    }
  ],
  "signed": true,
  "createdAt": "2026-12-20T06:24:25.510Z",
  "delivery": {
    "daysLatest": 3,
    "returnsDays": 30,
    "freeReturns": true
  },
  "approvers": [
    "did:foyu:person:mgr"
  ],
  "approvalsSigned": [
    "did:foyu:person:mgr"
  ]
}
```

## Orders

The order saga - approve, authorise, place, fulfil, settle, cancel, refund, evidence

### List orders

GET `/magister/v1/orders`

Parameters

`state` [OrderState](#schema-orderstate) · query · optional
`principal` string · query · optional
`merchant` string · query · optional
`mandateId` string · query · optional Required for an agent: a mandate that names it
`proposalId` string · query · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Orders visible to the caller, newest first | object |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/orders" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders",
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
      "id": "ord_b1e3b65fc01d5759570a",
      "tenant": "cell-sg-1",
      "proposalId": "prop_59475725bfc87e561506",
      "mandateId": "im_ok3",
      "principal": "did:foyu:shopper:ana",
      "merchant": "did:foyu:store:kopi-corner",
      "total": {
        "amountMinor": 4600,
        "currency": "SGD"
      },
      "lines": [
        {
          "sku": "COF-PODS-50",
          "category": "coffee",
          "quantity": 2,
          "total": {
            "amountMinor": 4600,
            "currency": "SGD"
          }
        }
      ],
      "state": "accepted_by_store",
      "awaitingApproval": false,
      "decision": {
        "id": "pd_33e56e9607f69c52f0d6",
        "proposalId": "prop_59475725bfc87e561506",
        "mandateId": "im_ok3",
        "outcome": "allow",
        "reasons": [],
        "decidedAt": "2026-12-20T06:23:35.983Z"
      },
      "decisionToken": {
        "body": {
          "decisionId": "pd_33e56e9607f69c52f0d6",
          "proposalId": "prop_59475725bfc87e561506",
          "mandateId": "im_ok3",
          "merchant": "did:foyu:store:kopi-corner",
          "amount": {
            "amountMinor": 4600,
            "currency": "SGD"
          },
          "cartHash": "1c83a9df8b16a26ea760683c0fdb8fb1d78e5114779deb2695759af3aec81cf2",
          "outcome": "allow",
          "reasonsHash": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945",
          "issuedAt": "2026-12-20T06:23:35.983Z",
          "expiresAt": "2026-12-20T06:24:35.983Z"
        },
        "verificationMethod": "did:foyu:svc:magister#policy-1",
        "signature": "9Rd4bX9UhcgjQZwF5b8GEf5Xb+EAmX8y0cgwdW7vEgjKKCUR8vdHvOFwmg5uzp492Ic70CZQ/LVayuGd7PNwBQ=="
      },
      "history": [
        {
          "from": null,
          "to": "proposed",
          "at": "2026-12-20T06:23:35.984Z",
          "by": "admin:ops",
          "reason": "policy allow"
        },
        {
          "from": "proposed",
          "to": "approved",
          "at": "2026-12-20T06:23:35.984Z",
          "by": "system",
          "reason": "policy allow under the signed mandate"
        },
        {
          "from": "approved",
          "to": "authorised",
          "at": "2026-12-20T06:23:35.985Z",
          "by": "system"
        }
      ],
      "idempotencyKey": "pool:pool_3bd3c78416a7bd8e6494:im_ok3",
      "createdAt": "2026-12-20T06:23:35.984Z",
      "updatedAt": "2026-12-20T06:23:35.986Z",
      "payment": {
        "authorisationId": "auth_01bd5bd2cfab676105e9"
      }
    },
    {
      "id": "ord_592997e6934520854a99",
      "tenant": "cell-sg-1",
      "proposalId": "prop_ed32f44937c9378fbf5d",
      "mandateId": "im_ok2",
      "principal": "did:foyu:shopper:ana",
      "merchant": "did:foyu:store:kopi-corner",
      "total": {
        "amountMinor": 4600,
        "currency": "SGD"
      },
      "lines": [
        {
          "sku": "COF-PODS-50",
          "category": "coffee",
          "quantity": 2,
          "total": {
            "amountMinor": 4600,
            "currency": "SGD"
          }
        }
      ],
      "state": "accepted_by_store",
      "awaitingApproval": false,
      "decision": {
        "id": "pd_fe7ce5880c48a4dbef19",
        "proposalId": "prop_ed32f44937c9378fbf5d",
        "mandateId": "im_ok2",
        "outcome": "allow",
        "reasons": [],
        "decidedAt": "2026-12-20T06:23:35.981Z"
      },
      "decisionToken": {
        "body": {
          "decisionId": "pd_fe7ce5880c48a4dbef19",
          "proposalId": "prop_ed32f44937c9378fbf5d",
          "mandateId": "im_ok2",
          "merchant": "did:foyu:store:kopi-corner",
          "amount": {
            "amountMinor": 4600,
            "currency": "SGD"
          },
          "cartHash": "1c83a9df8b16a26ea760683c0fdb8fb1d78e5114779deb2695759af3aec81cf2",
          "outcome": "allow",
          "reasonsHash": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945",
          "issuedAt": "2026-12-20T06:23:35.981Z",
          "expiresAt": "2026-12-20T06:24:35.981Z"
        },
        "verificationMethod": "did:foyu:svc:magister#policy-1",
        "signature": "ZuR8uQwUwnmXT7w3SrY9l1XgKH8+fdCO0okQX19no+SDrBKFos8+wl9HEyYvS3aGSFHDeyqTChtJDfn28fq2Ag=="
      },
      "history": [
        {
          "from": null,
          "to": "proposed",
          "at": "2026-12-20T06:23:35.981Z",
          "by": "admin:ops",
          "reason": "policy allow"
        },
        {
          "from": "proposed",
          "to": "approved",
          "at": "2026-12-20T06:23:35.982Z",
          "by": "system",
          "reason": "policy allow under the signed mandate"
        },
        {
          "from": "approved",
          "to": "authorised",
          "at": "2026-12-20T06:23:35.983Z",
          "by": "system"
        }
      ],
      "idempotencyKey": "pool:pool_3bd3c78416a7bd8e6494:im_ok2",
      "createdAt": "2026-12-20T06:23:35.981Z",
      "updatedAt": "2026-12-20T06:23:35.986Z",
      "payment": {
        "authorisationId": "auth_6280816c51ec8e6f990f"
      }
    }
  ]
}
```

### Decide and place an order for a proposal; "ask" waits for the shopper's approval

POST `/magister/v1/orders`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [OrderCreate](#schema-ordercreate):

`proposalId` string · required
`partner` [PartnerTag](#schema-partnertag) · optional
`payEvidence` [PayEvidence](#schema-payevidence) · optional
`plan` [PlanRef](#schema-planref) · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | The order | [Order](#schema-order) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/orders" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"proposalId":"prop_58ab81a02c64086004ed"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "proposalId": "prop_58ab81a02c64086004ed"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "proposalId": "prop_58ab81a02c64086004ed",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `201`

```json
{
  "id": "ord_59cec1b32fa9bbfa4771",
  "tenant": "cell-sg-1",
  "proposalId": "prop_58ab81a02c64086004ed",
  "mandateId": "mnd_guide_1",
  "principal": "did:foyu:shopper:ana",
  "merchant": "did:foyu:store:pantry-plus",
  "total": {
    "amountMinor": 15900,
    "currency": "SGD"
  },
  "lines": [
    {
      "sku": "RUN-43",
      "category": "footwear",
      "total": {
        "amountMinor": 15900,
        "currency": "SGD"
      }
    }
  ],
  "state": "proposed",
  "awaitingApproval": true,
  "decision": {
    "id": "pd_8db04828490d7a2c7860",
    "proposalId": "prop_58ab81a02c64086004ed",
    "mandateId": "mnd_guide_1",
    "outcome": "ask",
    "reasons": [
      "auto-approve is off",
      "new merchant for this shopper"
    ],
    "decidedAt": "2026-12-24T02:03:59.784Z"
  },
  "decisionToken": {
    "body": {
      "decisionId": "pd_8db04828490d7a2c7860",
      "proposalId": "prop_58ab81a02c64086004ed",
      "mandateId": "mnd_guide_1",
      "merchant": "did:foyu:store:pantry-plus",
      "amount": {
        "amountMinor": 15900,
        "currency": "SGD"
      },
      "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
      "outcome": "ask",
      "reasonsHash": "964ce970cdcc6b3fdcca3e1b6aa523685572bbb3999880872131e1fa52711d02",
      "issuedAt": "2026-12-24T02:03:59.784Z",
      "expiresAt": "2026-12-24T02:04:59.784Z"
    },
    "verificationMethod": "did:foyu:svc:magister#policy-1",
    "signature": "antrb2XuBa2KogWPMcST7u8I/zuKZAA9O85hTHu1Y+637vCf6agHsFDscklGgosvLpVNSLLZRQ+mR4a7GyjzAA=="
  },
  "history": [
    {
      "from": null,
      "to": "proposed",
      "at": "2026-12-24T02:03:59.785Z",
      "by": "did:foyu:shopper:ana",
      "reason": "policy ask"
    }
  ],
  "idempotencyKey": "285217a7-2391-4d10-a5f1-84d2b7a2a6b8",
  "createdAt": "2026-12-24T02:03:59.785Z",
  "updatedAt": "2026-12-24T02:03:59.785Z"
}
```

### Get order

GET `/magister/v1/orders/{orderId}`

Parameters

`orderId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The order | [Order](#schema-order) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/orders/ord_34926a99716abcbd6ed8" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders/ord_34926a99716abcbd6ed8`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders/ord_34926a99716abcbd6ed8",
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
  "id": "ord_34926a99716abcbd6ed8",
  "tenant": "cell-sg-1",
  "proposalId": "prop_19fb354a64d47bf7af33",
  "mandateId": "mnd_standing_2",
  "principal": "did:foyu:shopper:ana",
  "merchant": "did:foyu:store:pantry-plus",
  "total": {
    "amountMinor": 15900,
    "currency": "SGD"
  },
  "lines": [
    {
      "sku": "RUN-43",
      "category": "footwear",
      "quantity": 1,
      "total": {
        "amountMinor": 15900,
        "currency": "SGD"
      }
    }
  ],
  "state": "proposed",
  "awaitingApproval": true,
  "decision": {
    "id": "pd_0e9976a47b2807ba819b",
    "proposalId": "prop_19fb354a64d47bf7af33",
    "mandateId": "mnd_standing_2",
    "outcome": "ask",
    "reasons": [
      "at or above the auto-approve limit of SGD 50.00",
      "new merchant for this shopper"
    ],
    "decidedAt": "2026-12-20T06:23:29.637Z"
  },
  "decisionToken": {
    "body": {
      "decisionId": "pd_0e9976a47b2807ba819b",
      "proposalId": "prop_19fb354a64d47bf7af33",
      "mandateId": "mnd_standing_2",
      "merchant": "did:foyu:store:pantry-plus",
      "amount": {
        "amountMinor": 15900,
        "currency": "SGD"
      },
      "cartHash": "aa7ae9f94e5d7d43e68667f606297bb524a42f46e434c9c9e846bf67e0ca5e2d",
      "outcome": "ask",
      "reasonsHash": "d7c3571d894f4854f1466b0062f449da5011ae410e8cdc13239bf5d403c39459",
      "issuedAt": "2026-12-20T06:23:29.637Z",
      "expiresAt": "2026-12-20T06:24:29.637Z"
    },
    "verificationMethod": "did:foyu:svc:magister#policy-1",
    "signature": "tur8xYiq8+lSQVmSQEiMC8q9BICZKNlwlMgUarhrv/Eph7APaS21gfuNmToHZsJB/rA/WHM3sspzO0p4xlamAA=="
  },
  "history": [
    {
      "from": null,
      "to": "proposed",
      "at": "2026-12-20T06:23:29.637Z",
      "by": "did:foyu:shopper:ana",
      "reason": "policy ask"
    }
  ],
  "idempotencyKey": "standing:std_e7413c9de77b210faa67:fbd30378-1d5b-48cc-ae09-9038b9dda222:prop_19fb354a64d47bf7af33",
  "createdAt": "2026-12-20T06:23:29.637Z",
  "updatedAt": "2026-12-20T06:23:29.637Z"
}
```

### The shopper approves an "ask" order with a passkey (or a registered signing key)

POST `/magister/v1/orders/{orderId}/approve`

Parameters

`orderId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [OrderApproval](#schema-orderapproval):

`passkey` object · optional
`signed` [Signed](#schema-signed) · optional
`payEvidence` [PayEvidence](#schema-payevidence) · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The order after approval | [Order](#schema-order) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/orders/ord_59cec1b32fa9bbfa4771/approve" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"signed":{"body":{"orderId":"ord_59cec1b32fa9bbfa4771","cartHash":"71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589","approvedAt":"2026-12-24T02:03:59.785Z"},"verificationMethod":"did:foyu:shopper:ana#guide-1","signature":"4R+dXmIrgAtiaDFyf1Y3HdtMb3dgHG214TIrSIgcQ3jlB2rZKaPjiKnbRC67TAcn+oNAU4DXJ0p3uBqkQl4gAA=="}}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders/ord_59cec1b32fa9bbfa4771/approve`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "signed": {
      "body": {
        "orderId": "ord_59cec1b32fa9bbfa4771",
        "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
        "approvedAt": "2026-12-24T02:03:59.785Z"
      },
      "verificationMethod": "did:foyu:shopper:ana#guide-1",
      "signature": "4R+dXmIrgAtiaDFyf1Y3HdtMb3dgHG214TIrSIgcQ3jlB2rZKaPjiKnbRC67TAcn+oNAU4DXJ0p3uBqkQl4gAA=="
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders/ord_59cec1b32fa9bbfa4771/approve",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "signed": {
            "body": {
                "orderId": "ord_59cec1b32fa9bbfa4771",
                "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
                "approvedAt": "2026-12-24T02:03:59.785Z",
            },
            "verificationMethod": "did:foyu:shopper:ana#guide-1",
            "signature": "4R+dXmIrgAtiaDFyf1Y3HdtMb3dgHG214TIrSIgcQ3jlB2rZKaPjiKnbRC67TAcn+oNAU4DXJ0p3uBqkQl4gAA==",
        },
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "id": "ord_59cec1b32fa9bbfa4771",
  "tenant": "cell-sg-1",
  "proposalId": "prop_58ab81a02c64086004ed",
  "mandateId": "mnd_guide_1",
  "principal": "did:foyu:shopper:ana",
  "merchant": "did:foyu:store:pantry-plus",
  "total": {
    "amountMinor": 15900,
    "currency": "SGD"
  },
  "lines": [
    {
      "sku": "RUN-43",
      "category": "footwear",
      "total": {
        "amountMinor": 15900,
        "currency": "SGD"
      }
    }
  ],
  "state": "accepted_by_store",
  "awaitingApproval": false,
  "decision": {
    "id": "pd_40715dc676c25afdae36",
    "proposalId": "prop_58ab81a02c64086004ed",
    "mandateId": "mnd_guide_1",
    "outcome": "ask",
    "reasons": [
      "auto-approve is off",
      "new merchant for this shopper"
    ],
    "decidedAt": "2026-12-24T02:03:59.788Z"
  },
  "decisionToken": {
    "body": {
      "decisionId": "pd_40715dc676c25afdae36",
      "proposalId": "prop_58ab81a02c64086004ed",
      "mandateId": "mnd_guide_1",
      "merchant": "did:foyu:store:pantry-plus",
      "amount": {
        "amountMinor": 15900,
        "currency": "SGD"
      },
      "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
      "outcome": "ask",
      "reasonsHash": "964ce970cdcc6b3fdcca3e1b6aa523685572bbb3999880872131e1fa52711d02",
      "issuedAt": "2026-12-24T02:03:59.788Z",
      "expiresAt": "2026-12-24T02:04:59.788Z"
    },
    "verificationMethod": "did:foyu:svc:magister#policy-1",
    "signature": "5nv42dbA0MZ+PXnqeagzyAObjLQ5b3FfUjNt5UpI+ywxMKTB3VZDoATMcD/WeDtjW6fsmLssNmUID36WqeS7Bw=="
  },
  "history": [
    {
      "from": null,
      "to": "proposed",
      "at": "2026-12-24T02:03:59.785Z",
      "by": "did:foyu:shopper:ana",
      "reason": "policy ask"
    },
    {
      "from": "proposed",
      "to": "approved",
      "at": "2026-12-24T02:03:59.788Z",
      "by": "did:foyu:shopper:ana",
      "reason": "approved by signed_key"
    },
    {
      "from": "approved",
      "to": "authorised",
      "at": "2026-12-24T02:03:59.789Z",
      "by": "system"
    }
  ],
  "idempotencyKey": "285217a7-2391-4d10-a5f1-84d2b7a2a6b8",
  "createdAt": "2026-12-24T02:03:59.785Z",
  "updatedAt": "2026-12-24T02:03:59.789Z",
  "approval": {
    "at": "2026-12-24T02:03:59.788Z",
    "method": "signed_key",
    "credentialId": "did:foyu:shopper:ana#guide-1"
  },
  "payment": {
    "authorisationId": "auth_5afe2046dac3fa8eea41"
  }
}
```

### Move an order to disputed or closed (fulfilled comes only from a delivery event)

POST `/magister/v1/orders/{orderId}/advance`

disputed - the shopper, an admin, or the agent the order's mandate names. closed - the store or an admin.

Parameters

`orderId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [OrderAdvance](#schema-orderadvance):

`to` `disputed` · `closed` · required
`reason` string · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The order | [Order](#schema-order) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/orders/ord_18eb6c5b5164d884e2e0/advance" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"to":"disputed","reason":"item not as described"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders/ord_18eb6c5b5164d884e2e0/advance`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "to": "disputed",
    "reason": "item not as described"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders/ord_18eb6c5b5164d884e2e0/advance",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "to": "disputed",
        "reason": "item not as described",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "id": "ord_18eb6c5b5164d884e2e0",
  "tenant": "cell-sg-1",
  "proposalId": "prop_584a1951a63a232a9784",
  "mandateId": "pc_rd",
  "principal": "did:foyu:shopper:ana",
  "merchant": "did:foyu:store:pantry-plus",
  "total": {
    "amountMinor": 15900,
    "currency": "SGD"
  },
  "lines": [
    {
      "sku": "RUN-43",
      "category": "footwear",
      "total": {
        "amountMinor": 15900,
        "currency": "SGD"
      }
    }
  ],
  "state": "disputed",
  "awaitingApproval": false,
  "decision": {
    "id": "pd_667f97c928c5dcc2aebf",
    "proposalId": "prop_584a1951a63a232a9784",
    "mandateId": "pc_rd",
    "outcome": "allow",
    "reasons": [],
    "decidedAt": "2026-12-20T06:23:54.087Z"
  },
  "decisionToken": {
    "body": {
      "decisionId": "pd_667f97c928c5dcc2aebf",
      "proposalId": "prop_584a1951a63a232a9784",
      "mandateId": "pc_rd",
      "merchant": "did:foyu:store:pantry-plus",
      "amount": {
        "amountMinor": 15900,
        "currency": "SGD"
      },
      "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
      "outcome": "allow",
      "reasonsHash": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945",
      "issuedAt": "2026-12-20T06:23:54.087Z",
      "expiresAt": "2026-12-20T06:24:54.087Z"
    },
    "verificationMethod": "did:foyu:svc:magister#policy-1",
    "signature": "vWiKEsJ13V9rdtayykcnz6K38wzleaCJMx+yTHefH1Q5IblNXWlx2RNOcZcxNt7RjPnK+5FjA9bNmqOUNdBBCQ=="
  },
  "history": [
    {
      "from": null,
      "to": "proposed",
      "at": "2026-12-20T06:23:54.088Z",
      "by": "did:foyu:shopper:ana",
      "reason": "policy allow"
    },
    {
      "from": "proposed",
      "to": "approved",
      "at": "2026-12-20T06:23:54.088Z",
      "by": "system",
      "reason": "policy allow under the signed mandate"
    },
    {
      "from": "approved",
      "to": "authorised",
      "at": "2026-12-20T06:23:54.088Z",
      "by": "system"
    }
  ],
  "idempotencyKey": "2023b917-1f89-423d-8537-c0a17d943121",
  "createdAt": "2026-12-20T06:23:54.088Z",
  "updatedAt": "2026-12-20T06:23:54.095Z",
  "payment": {
    "authorisationId": "auth_21fff79e5bd0de3c5ef0",
    "captureId": "cap_dc9ea7a7dd01cbeb2b06",
    "refundId": "ref_1dc4987a3a2ea801eca6",
    "refundDecisionId": "pdec_refund_025e53ce95f589445c7a",
    "disputeId": "dis_b7b9955f4f343fbcb8cf"
  },
  "deliveryProofId": "dp_be8308ff43c8057bf0cd",
  "deliveryProofs": [
    {
      "body": {
        "id": "dp_be8308ff43c8057bf0cd",
        "orderId": "ord_18eb6c5b5164d884e2e0",
        "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
        "outcome": "shipped",
        "issuer": "foyu-magister",
        "source": "carrier",
        "evidence": {
          "carrier": "NinjaVan",
          "trackingRef": "NV4",
          "reference": "NV4",
          "observedAt": "2026-01-02T00:00:00.000Z"
        },
        "issuedAt": "2026-12-20T06:23:54.089Z"
      },
      "verificationMethod": "did:foyu:magister#proof-1",
      "signature": "J6/EeQutpDN2lEtoRK4Y/ry5e6xGJcWWPAuu8wEzkk3Za2P8jIn4OgV/UvFbf0wL4JqVOvDF+lZR5YU12tSuBw=="
    }
  ]
}
```

### Report a carrier, courier or pickup event; the saga signs a DeliveryProof and FOYU Pay acts on it

POST `/magister/v1/orders/{orderId}/delivery-events`

The order's merchant or an admin reports a typed delivery event. Magister signs a DeliveryProof (Ed25519, did:foyu:magister) bound to the order id and the cart hash the policy decided on. shipped, delivered and partially_delivered capture through FOYU Pay's Pay-on-Proof; not_delivered voids the authorisation or refunds the capture. The same event twice gives the same proof and moves no money twice.

Parameters

`orderId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [DeliveryEvent](#schema-deliveryevent):

`outcome` `shipped` · `delivered` · `partially_delivered` · `not_delivered` · required
`source` `carrier` · `courier` · `pickup` · required
`carrier` string · optional
`reference` string · required Tracking or pickup reference. Never a name, address or phone number.
`observedAt` string (date-time) · required
`deliveredMinor` integer · optional For partially_delivered: the amount that arrived, in minor units

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The order, with the signed proof in deliveryProofs | [Order](#schema-order) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/orders/ord_c4026c69ccdfb4bfd360/delivery-events" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"outcome":"shipped","source":"carrier","carrier":"NinjaVan","reference":"NV-806aaa3a-ab2b-4d42-a19b-bb4290f088fb","observedAt":"2026-12-20T06:23:42.704Z"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders/ord_c4026c69ccdfb4bfd360/delivery-events`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "outcome": "shipped",
    "source": "carrier",
    "carrier": "NinjaVan",
    "reference": "NV-806aaa3a-ab2b-4d42-a19b-bb4290f088fb",
    "observedAt": "2026-12-20T06:23:42.704Z"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders/ord_c4026c69ccdfb4bfd360/delivery-events",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "outcome": "shipped",
        "source": "carrier",
        "carrier": "NinjaVan",
        "reference": "NV-806aaa3a-ab2b-4d42-a19b-bb4290f088fb",
        "observedAt": "2026-12-20T06:23:42.704Z",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "id": "ord_c4026c69ccdfb4bfd360",
  "tenant": "cell-sg-1",
  "proposalId": "prop_9ff220684a24ac699f28",
  "mandateId": "mnd_tok",
  "principal": "did:foyu:shopper:ana",
  "merchant": "did:foyu:store:pantry-plus",
  "total": {
    "amountMinor": 15900,
    "currency": "SGD"
  },
  "lines": [
    {
      "sku": "RUN-43",
      "category": "footwear",
      "total": {
        "amountMinor": 15900,
        "currency": "SGD"
      }
    }
  ],
  "state": "settled",
  "awaitingApproval": false,
  "decision": {
    "id": "pd_c44ad7a4f35984c98176",
    "proposalId": "prop_9ff220684a24ac699f28",
    "mandateId": "mnd_tok",
    "outcome": "allow",
    "reasons": [],
    "decidedAt": "2026-12-20T06:23:43.701Z"
  },
  "decisionToken": {
    "body": {
      "decisionId": "pd_c44ad7a4f35984c98176",
      "proposalId": "prop_9ff220684a24ac699f28",
      "mandateId": "mnd_tok",
      "merchant": "did:foyu:store:pantry-plus",
      "amount": {
        "amountMinor": 15900,
        "currency": "SGD"
      },
      "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
      "outcome": "allow",
      "reasonsHash": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945",
      "issuedAt": "2026-12-20T06:23:43.701Z",
      "expiresAt": "2026-12-20T06:24:43.701Z"
    },
    "verificationMethod": "did:foyu:svc:magister#policy-1",
    "signature": "Zx+shUGUW5wKT/zbjNVB5Gnzmw24gGwPaVl9+wAxmhbDPKmJUgF8Vp2qKOhhwI7CXRS/XBK8CdAu+Atst2ZCAg=="
  },
  "history": [
    {
      "from": null,
      "to": "proposed",
      "at": "2026-12-20T06:23:43.702Z",
      "by": "did:foyu:shopper:ana",
      "reason": "policy allow"
    },
    {
      "from": "proposed",
      "to": "approved",
      "at": "2026-12-20T06:23:43.702Z",
      "by": "system",
      "reason": "policy allow under the signed mandate"
    },
    {
      "from": "approved",
      "to": "authorised",
      "at": "2026-12-20T06:23:43.703Z",
      "by": "system"
    }
  ],
  "idempotencyKey": "7d1ef74c-5b1c-443b-80f0-8c8235eb720b",
  "createdAt": "2026-12-20T06:23:43.702Z",
  "updatedAt": "2026-12-20T06:23:43.707Z",
  "payment": {
    "authorisationId": "auth_685ae8ce821a75d62fbb",
    "captureId": "cap_4ae8059397c4f15923a5"
  },
  "deliveryProofId": "dp_e152adc714a687b5921e",
  "deliveryProofs": [
    {
      "body": {
        "id": "dp_e152adc714a687b5921e",
        "orderId": "ord_c4026c69ccdfb4bfd360",
        "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
        "outcome": "shipped",
        "issuer": "foyu-magister",
        "source": "carrier",
        "evidence": {
          "carrier": "NinjaVan",
          "trackingRef": "NV-806aaa3a-ab2b-4d42-a19b-bb4290f088fb",
          "reference": "NV-806aaa3a-ab2b-4d42-a19b-bb4290f088fb",
          "observedAt": "2026-12-20T06:23:42.704Z"
        },
        "issuedAt": "2026-12-20T06:23:43.705Z"
      },
      "verificationMethod": "did:foyu:magister#proof-1",
      "signature": "F+sJ7fizgc86Mh5wO24VmK1W7iyd6qdAjjrtwGM6uFwLBMywxQtWcX9FhMApmsgZmPG+zHNWGdkqos6li6ZjDw=="
    }
  ]
}
```

### Cancel order

POST `/magister/v1/orders/{orderId}/cancel`

Parameters

`orderId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object with these fields:

`reason` string · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The cancelled order | [Order](#schema-order) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/orders/ord_6a442369162525c850bb/cancel" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"reason":"found it cheaper in a shop"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders/ord_6a442369162525c850bb/cancel`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "reason": "found it cheaper in a shop"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders/ord_6a442369162525c850bb/cancel",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "reason": "found it cheaper in a shop",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "id": "ord_6a442369162525c850bb",
  "tenant": "cell-sg-1",
  "proposalId": "prop_149848e3aa9c15986659",
  "mandateId": "mnd_ex_c",
  "principal": "did:foyu:shopper:ana",
  "merchant": "did:foyu:store:pantry-plus",
  "total": {
    "amountMinor": 15900,
    "currency": "SGD"
  },
  "lines": [
    {
      "sku": "RUN-43",
      "category": "footwear",
      "total": {
        "amountMinor": 15900,
        "currency": "SGD"
      }
    }
  ],
  "state": "declined_or_expired",
  "awaitingApproval": true,
  "decision": {
    "id": "pd_bd66b16282e1d9173547",
    "proposalId": "prop_149848e3aa9c15986659",
    "mandateId": "mnd_ex_c",
    "outcome": "ask",
    "reasons": [
      "auto-approve is off",
      "new merchant for this shopper"
    ],
    "decidedAt": "2026-12-20T06:24:24.780Z"
  },
  "decisionToken": {
    "body": {
      "decisionId": "pd_bd66b16282e1d9173547",
      "proposalId": "prop_149848e3aa9c15986659",
      "mandateId": "mnd_ex_c",
      "merchant": "did:foyu:store:pantry-plus",
      "amount": {
        "amountMinor": 15900,
        "currency": "SGD"
      },
      "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
      "outcome": "ask",
      "reasonsHash": "964ce970cdcc6b3fdcca3e1b6aa523685572bbb3999880872131e1fa52711d02",
      "issuedAt": "2026-12-20T06:24:24.780Z",
      "expiresAt": "2026-12-20T06:25:24.780Z"
    },
    "verificationMethod": "did:foyu:svc:magister#policy-1",
    "signature": "b9JDgDV32SuE5WkEX+rrAthUnZTVyS6qJMvS7L7DmCSVMd4+nonhO4CYeA346hGcSWQjjAXpaRVET6jx9cl+AQ=="
  },
  "history": [
    {
      "from": null,
      "to": "proposed",
      "at": "2026-12-20T06:24:24.781Z",
      "by": "did:foyu:shopper:ana",
      "reason": "policy ask"
    },
    {
      "from": "proposed",
      "to": "declined_or_expired",
      "at": "2026-12-20T06:24:24.784Z",
      "by": "did:foyu:shopper:ana",
      "reason": "found it cheaper in a shop"
    }
  ],
  "idempotencyKey": "0c0a9f60-91a4-4d25-94f9-a145386c1605",
  "createdAt": "2026-12-20T06:24:24.781Z",
  "updatedAt": "2026-12-20T06:24:24.784Z"
}
```

### Refund order

POST `/magister/v1/orders/{orderId}/refund`

The order's store or an admin. Magister first records a `refund` policy decision (captured, the store or an admin, a positive amount in the order's currency within what is still refundable, no open dispute) and sends its id to FOYU Pay as Foyu-Policy-Decision-Id; the order then carries it as payment.refundDecisionId and the order_refunded event as policyDecisionId. Without an amount the rest still refundable is refunded. Refusals are 409 problems: refund-above-remaining (with remainingMinor) and order-disputed.

Parameters

`orderId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object with these fields:

`amount` [Money](#schema-money) · optional
`refundRequestId` string · optional The client's id for this refund request (a UUID made once per press). The refund is keyed on it: the same id again is the same refund, a new id is a new refund, even for the same amount. Without it, the key is the order and the amount, as before: the same amount on the same order is one refund however often it is sent, so send an id to refund the same amount twice.
`requestId` string · optional The same as refundRequestId (the shorter name); refundRequestId wins when both are sent.

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The order with its refund id and refund decision id | [Order](#schema-order) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/orders/ord_1095c82a9bfd96c21692/refund" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"amount":{"amountMinor":1000,"currency":"SGD"}}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders/ord_1095c82a9bfd96c21692/refund`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "amount": {
      "amountMinor": 1000,
      "currency": "SGD"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders/ord_1095c82a9bfd96c21692/refund",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "amount": {
            "amountMinor": 1000,
            "currency": "SGD",
        },
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "id": "ord_1095c82a9bfd96c21692",
  "tenant": "cell-sg-1",
  "proposalId": "prop_290fdf00c641cf381862",
  "mandateId": "mnd_http",
  "principal": "did:foyu:shopper:ana",
  "merchant": "did:foyu:store:pantry-plus",
  "total": {
    "amountMinor": 15900,
    "currency": "SGD"
  },
  "lines": [
    {
      "sku": "RUN-43",
      "category": "footwear",
      "total": {
        "amountMinor": 15900,
        "currency": "SGD"
      }
    }
  ],
  "state": "settled",
  "awaitingApproval": false,
  "decision": {
    "id": "pd_78a0121e5da34a556466",
    "proposalId": "prop_290fdf00c641cf381862",
    "mandateId": "mnd_http",
    "outcome": "allow",
    "reasons": [],
    "decidedAt": "2026-12-20T06:24:04.735Z"
  },
  "decisionToken": {
    "body": {
      "decisionId": "pd_78a0121e5da34a556466",
      "proposalId": "prop_290fdf00c641cf381862",
      "mandateId": "mnd_http",
      "merchant": "did:foyu:store:pantry-plus",
      "amount": {
        "amountMinor": 15900,
        "currency": "SGD"
      },
      "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
      "outcome": "allow",
      "reasonsHash": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945",
      "issuedAt": "2026-12-20T06:24:04.735Z",
      "expiresAt": "2026-12-20T06:25:04.735Z"
    },
    "verificationMethod": "did:foyu:svc:magister#policy-1",
    "signature": "F7INBoTRfiUj2CTPoDV/7+QKpr63NTV/8QEzEsY68i+c8yZcKT0qBhHKlop4WpXeKyCoYlDBt2xFgnF1cMSdAw=="
  },
  "history": [
    {
      "from": null,
      "to": "proposed",
      "at": "2026-12-20T06:24:04.736Z",
      "by": "did:foyu:shopper:ana",
      "reason": "policy allow"
    },
    {
      "from": "proposed",
      "to": "approved",
      "at": "2026-12-20T06:24:04.736Z",
      "by": "system",
      "reason": "policy allow under the signed mandate"
    },
    {
      "from": "approved",
      "to": "authorised",
      "at": "2026-12-20T06:24:04.740Z",
      "by": "system"
    }
  ],
  "idempotencyKey": "53440c2a-0a80-40c3-a378-37239d06b956",
  "createdAt": "2026-12-20T06:24:04.736Z",
  "updatedAt": "2026-12-20T06:24:04.754Z",
  "payment": {
    "authorisationId": "auth_501d7368d6251ceea3c5",
    "captureId": "auth_501d7368d6251ceea3c5",
    "refundId": "ref_03a77fcb7d01ee242717",
    "refundDecisionId": "pdec_refund_1c30ca52b8936b96cd56"
  },
  "deliveryProofId": "dp_bf9662ff6974254b33d7",
  "deliveryProofs": [
    {
      "body": {
        "id": "dp_bf9662ff6974254b33d7",
        "orderId": "ord_1095c82a9bfd96c21692",
        "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
        "outcome": "shipped",
        "issuer": "foyu-magister",
        "source": "carrier",
        "evidence": {
          "carrier": "NinjaVan",
          "trackingRef": "NV-HTTP-R",
          "reference": "NV-HTTP-R",
          "observedAt": "2026-12-20T06:24:03.740Z"
        },
        "issuedAt": "2026-12-20T06:24:04.741Z"
      },
      "verificationMethod": "did:foyu:magister#proof-1",
      "signature": "0zrfymYcwFNxI9M8VfQHOf2qruP9nfljvgX2FEnFNxcVIC5UY0yIYpJzNikX4xfruFAfCOsrVGBzYdAhi2mBBw=="
    }
  ]
}
```

### Return lines of a captured order; FOYU Pay refunds their value less any restocking fee

POST `/magister/v1/orders/{orderId}/returns`

The order's store or an admin. Magister records a `return` policy decision (captured, no open dispute, the lines are on the order, quantities within what was bought and not yet returned), then FOYU Pay returns the lines (POST /pay/v1/charges/{id}/returns, with Foyu-Policy-Decision-Id). A line is the order line's SKU. The same Idempotency-Key is the same return. Refusals are 409 problems: return-refused and order-disputed.

Parameters

`orderId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [OrderReturnCreate](#schema-orderreturncreate):

`lines` array of object · required
`reason` `changed_mind` · `wrong_size` · `no_longer_needed` · `defective` · `not_as_described` · `wrong_item` · `damaged_in_transit` · required FOYU Pay's ReturnReason; defective, not_as_described, wrong_item and damaged_in_transit waive the restocking fee

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | The order and the return FOYU Pay made | [OrderReturnResult](#schema-orderreturnresult) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/orders/ord_fc98b76bbf2345dd2826/returns" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"lines":[{"lineId":"RUN-43","quantity":1}],"reason":"defective"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders/ord_fc98b76bbf2345dd2826/returns`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "lines": [
      {
        "lineId": "RUN-43",
        "quantity": 1
      }
    ],
    "reason": "defective"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders/ord_fc98b76bbf2345dd2826/returns",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "lines": [
            {
                "lineId": "RUN-43",
                "quantity": 1,
            },
        ],
        "reason": "defective",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `201`

```json
{
  "order": {
    "id": "ord_fc98b76bbf2345dd2826",
    "tenant": "cell-sg-1",
    "proposalId": "prop_4e3071c228f279abbe3b",
    "mandateId": "rt_ok",
    "principal": "did:foyu:shopper:ana",
    "merchant": "did:foyu:store:pantry-plus",
    "total": {
      "amountMinor": 15900,
      "currency": "SGD"
    },
    "lines": [
      {
        "sku": "RUN-43",
        "category": "footwear",
        "total": {
          "amountMinor": 15900,
          "currency": "SGD"
        }
      }
    ],
    "state": "settled",
    "awaitingApproval": false,
    "decision": {
      "id": "pd_f27f647cd49ed26f1017",
      "proposalId": "prop_4e3071c228f279abbe3b",
      "mandateId": "rt_ok",
      "outcome": "allow",
      "reasons": [],
      "decidedAt": "2026-12-20T06:24:13.301Z"
    },
    "decisionToken": {
      "body": {
        "decisionId": "pd_f27f647cd49ed26f1017",
        "proposalId": "prop_4e3071c228f279abbe3b",
        "mandateId": "rt_ok",
        "merchant": "did:foyu:store:pantry-plus",
        "amount": {
          "amountMinor": 15900,
          "currency": "SGD"
        },
        "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
        "outcome": "allow",
        "reasonsHash": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945",
        "issuedAt": "2026-12-20T06:24:13.301Z",
        "expiresAt": "2026-12-20T06:25:13.301Z"
      },
      "verificationMethod": "did:foyu:svc:magister#policy-1",
      "signature": "BsCGYvRiVwDqNz02/n6OX7/iFzISkwvuYdjs2U+ETq4V2k6LfYG0nrUxx1nabjVvZlQDeJunTgxudVjr1cVHDA=="
    },
    "history": [
      {
        "from": null,
        "to": "proposed",
        "at": "2026-12-20T06:24:13.302Z",
        "by": "did:foyu:shopper:ana",
        "reason": "policy allow"
      },
      {
        "from": "proposed",
        "to": "approved",
        "at": "2026-12-20T06:24:13.303Z",
        "by": "system",
        "reason": "policy allow under the signed mandate"
      },
      {
        "from": "approved",
        "to": "authorised",
        "at": "2026-12-20T06:24:13.304Z",
        "by": "system"
      }
    ],
    "idempotencyKey": "6c066838-5794-4a8c-a3c8-3f84a0ff6deb",
    "createdAt": "2026-12-20T06:24:13.302Z",
    "updatedAt": "2026-12-20T06:24:13.312Z",
    "payment": {
      "authorisationId": "auth_4de26f8f7a9efa986395",
      "captureId": "cap_16de3876119d9833ae64"
    },
    "deliveryProofId": "dp_ec9fa120fc91fdff84d6",
    "deliveryProofs": [
      {
        "body": {
          "id": "dp_ec9fa120fc91fdff84d6",
          "orderId": "ord_fc98b76bbf2345dd2826",
          "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
          "outcome": "shipped",
          "issuer": "foyu-magister",
          "source": "carrier",
          "evidence": {
            "carrier": "NinjaVan",
            "trackingRef": "NV-RT1",
            "reference": "NV-RT1",
            "observedAt": "2026-01-02T00:00:00.000Z"
          },
          "issuedAt": "2026-12-20T06:24:13.311Z"
        },
        "verificationMethod": "did:foyu:magister#proof-1",
        "signature": "W6a5yV2Qu/KWgIWT7dwu8Z4ZPxJJmVCsN13iKVCg598xZrRcGO1AOioWZWSTp9kvCIIBo6HF/rzItNG2h9zUCg=="
      }
    ]
  },
  "return": {
    "key": "rt_cbfb45999afa14274a29",
    "refundMinor": 15900,
    "restockingFeeMinor": 0,
    "policyDecisionId": "pdec_return_43027a43009e19d782b3"
  }
}
```

### FOYU Pay's live view of the order's money (status, refunds, dispute); a dispute moves the order to disputed

GET `/magister/v1/orders/{orderId}/payment`

Parameters

`orderId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The order's state and FOYU Pay's view of its charge (null when nothing was authorised) | [OrderPayment](#schema-orderpayment) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/orders/ord_1095c82a9bfd96c21692/payment" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders/ord_1095c82a9bfd96c21692/payment`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders/ord_1095c82a9bfd96c21692/payment",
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
  "orderId": "ord_1095c82a9bfd96c21692",
  "state": "closed",
  "payment": {
    "id": "auth_501d7368d6251ceea3c5",
    "status": "partially_refunded",
    "refundedMinor": 1000,
    "total": {
      "amountMinor": 0,
      "currency": "SGD"
    },
    "livemode": false,
    "dispute": {
      "id": "dp_test_1",
      "state": "won",
      "reason": "fraudulent",
      "amountMinor": 15900,
      "evidenceDueBy": "2026-12-09T00:00:00.000Z",
      "packHash": "ab12"
    }
  }
}
```

### The order's receipt as FOYU Pay signs it, with the public keys that verify it (null while the order is not complete)

GET `/magister/v1/orders/{orderId}/receipt`

Visible to the same parties as the order (shopper, store, the mandate's agent, partner, admin). `receipt` is
FOYU Pay's foyu-pay-receipt/1, signed with Ed25519 over the canonical JSON of `body` (keys sorted at every
level), base64url signature; verify it with the key in `keys` whose kid is `signature.kid`. Pay signs only a
complete order (captured, partially refunded, refunded, returned or voided); until then `receipt` is null and
`pending` says why. Test mode only.

Parameters

`orderId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The signed receipt or the reason there is none yet, and FOYU Pay's public keys | [OrderReceipt](#schema-orderreceipt) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/orders/ord_21514c1be8d17b86c81c/receipt" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders/ord_21514c1be8d17b86c81c/receipt`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders/ord_21514c1be8d17b86c81c/receipt",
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
  "orderId": "ord_21514c1be8d17b86c81c",
  "state": "settled",
  "mode": "test",
  "receipt": {
    "body": {
      "format": "foyu-pay-receipt/1",
      "id": "srcpt_6f814706d511d6071e54",
      "instructionId": "auth_e01192155b9c13a14dd5",
      "issuer": "foyu-pay",
      "mode": "test",
      "issuedAt": "2026-12-20T06:24:12.381Z",
      "asOf": "2026-12-20T06:24:12.379Z",
      "asked": {
        "mandateId": "im_rc",
        "proposalId": "prop_a8566fafb4b9a3b21df6",
        "orderId": "ord_21514c1be8d17b86c81c",
        "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589"
      },
      "decided": {
        "policyDecisionId": "pd_d44ba9ff4ae2e0f26ebb",
        "merchant": "did:foyu:store:pantry-plus",
        "total": {
          "amountMinor": 15900,
          "currency": "SGD"
        },
        "lines": [],
        "reasons": []
      },
      "charged": {
        "status": "captured",
        "capturedMinor": 15900,
        "currency": "SGD"
      },
      "refunded": {
        "refundedMinor": 0,
        "refunds": [],
        "returns": []
      },
      "ledger": {
        "entries": []
      }
    },
    "signature": {
      "alg": "EdDSA",
      "kid": "testpay-da3e6b43",
      "sig": "H1KzZlIIpZ7GizYbApoBm2XzunFbrS0leKXboXRPPEp53kEq2AWTEp9YSA6kUNX-X9OhXd1ObLyJv1m88e5OCg"
    }
  },
  "keys": [
    {
      "kid": "testpay-da3e6b43",
      "algorithm": "Ed25519",
      "publicKeyPem": "-----BEGIN PUBLIC KEY-----\nMCowBQYDK2VwAyEApyiIk63317xlTlidBrUbeo4BrCnkXdYjUuYqjmniL7E=\n-----END PUBLIC KEY-----\n",
      "status": "active",
      "notBefore": "2026-12-20T06:24:11.657Z"
    }
  ]
}
```

### The order's file, in which every party signed its own part, sealed by Magister, with the public keys that check it

GET `/magister/v1/orders/{orderId}/file`

One file per order (foyu-order-file/1). The assistant, the shopper, the store, the partner, FOYU Magister and FOYU
Pay each sign only what they said themselves. Every part names the same order and the same cart hash. Magister
chains the parts and signs the head of the list. `check` is the result of the same check anyone can run with
`keys`. Visible to the same parties as the order. Test mode only.

A cart an outside assistant brought through FOYU Bridge has a file too, once FOYU Pay accepted it: use the
policy decision's id as `orderId`. Its `state` is `paid`.

Parameters

`orderId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The sealed file, what it proves and the public keys | [OrderFileView](#schema-orderfileview) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/orders/ord_59cec1b32fa9bbfa4771/file" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders/ord_59cec1b32fa9bbfa4771/file`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders/ord_59cec1b32fa9bbfa4771/file",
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
  "orderId": "ord_59cec1b32fa9bbfa4771",
  "state": "accepted_by_store",
  "mode": "test",
  "file": {
    "format": "foyu-order-file/1",
    "orderId": "ord_59cec1b32fa9bbfa4771",
    "cart": {
      "merchant": "did:foyu:store:pantry-plus",
      "lines": [
        {
          "sku": "RUN-43",
          "total": {
            "amountMinor": 15900,
            "currency": "SGD"
          }
        }
      ],
      "total": {
        "amountMinor": 15900,
        "currency": "SGD"
      }
    },
    "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
    "entries": [
      {
        "seq": 1,
        "part": {
          "body": {
            "format": "foyu-order-part/1",
            "orderId": "ord_59cec1b32fa9bbfa4771",
            "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
            "party": "magister",
            "at": "2026-12-24T02:03:59.788Z",
            "ref": "pd_40715dc676c25afdae36",
            "outcome": "ask",
            "says": "decided",
            "by": "did:foyu:svc:magister"
          },
          "verificationMethod": "did:foyu:svc:magister#policy-1",
          "signature": "wmNRDL3uq0fHpLr2y6rtHrTfePIbIyt8t0NQY5OP1QtNhIa40VXp/9W1wNxGxeS9lOOctMG3C4tf5gPQWY1fCg=="
        },
        "prev": "0000000000000000000000000000000000000000000000000000000000000000",
        "hash": "82440da77a6a4f310949be672dc4e9b51771f9171f01d1290f54bbf2caebc04d"
      },
      {
        "seq": 2,
        "part": {
          "body": {
            "format": "foyu-order-part/1",
            "orderId": "ord_59cec1b32fa9bbfa4771",
            "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
            "party": "shopper",
            "by": "did:foyu:shopper:ana",
            "says": "approved",
            "at": "2026-12-24T02:03:59.793Z"
          },
          "verificationMethod": "did:foyu:shopper:ana#guide-1",
          "signature": "c4pJm38Zms2uANjVmT2a6NYDuhupGYL+UBL1d/2UT2Inbm9S8Q0xR3aeVFNVv0Al9wfLjzch910943bijkZfDA=="
        },
        "prev": "82440da77a6a4f310949be672dc4e9b51771f9171f01d1290f54bbf2caebc04d",
        "hash": "7ed4aaf25d6153db68c2915a060ecfffa94d29737ae60d663ba7490bedeabb5d"
      }
    ],
    "seal": {
      "body": {
        "format": "foyu-order-file/1",
        "orderId": "ord_59cec1b32fa9bbfa4771",
        "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
        "count": 2,
        "head": "7ed4aaf25d6153db68c2915a060ecfffa94d29737ae60d663ba7490bedeabb5d",
        "at": "2026-12-24T02:03:59.799Z"
      },
      "verificationMethod": "did:foyu:svc:magister#policy-1",
      "signature": "WIYXbeWf2tGHGuEOAEuBIhm4Xfr4tcp+bzhIY87Fu7TmoCeGzvBUy15J6jgfA35u4CiCNxdXq8FLAnCc/EH4BA=="
    }
  },
  "pending": "FOYU Pay signs the receipt once the order is captured, refunded or voided; this order is not complete yet",
  "check": {
    "ok": true,
    "problems": [],
    "parties": {
      "shopper": "approved",
      "assistant": null,
      "store": null,
      "partner": null,
      "decision": "pd_40715dc676c25afdae36",
      "paidMinor": null,
      "refundedMinor": null
    }
  },
  "keys": {
    "did:foyu:svc:magister#policy-1": "-----BEGIN PUBLIC KEY-----\nMCowBQYDK2VwAyEABnEHW4bmsn7ZYLyEENns35ljApsh1339DHdL0HQcc80=\n-----END PUBLIC KEY-----\n",
    "did:foyu:shopper:ana#guide-1": "-----BEGIN PUBLIC KEY-----\nMCowBQYDK2VwAyEAU/6gX7cLGKVElV9F1a5US+Dfreos0PBs6fdN+Djd5t0=\n-----END PUBLIC KEY-----\n"
  }
}
```

### Add one party's own signed part to the order's file

POST `/magister/v1/orders/{orderId}/parts`

Send a foyu-order-part/1 body signed with Ed25519 over its canonical JSON. The signer must be that party of this
order; the part must name this order and its exact cart. The same statement twice changes nothing. Magister and
Pay write their own parts, so a part for either is refused. One exception: for a cart decided for an outside
assistant, the agent the mandate names brings the part FOYU Pay signed, because it holds the charge.

Parameters

`orderId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [SignedOrderPart](#schema-signedorderpart):

`body` [OrderPartBody](#schema-orderpartbody) · required
`verificationMethod` string · required
`signature` string · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The file with the new part | [OrderFileView](#schema-orderfileview) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/orders/ord_59cec1b32fa9bbfa4771/parts" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"body":{"format":"foyu-order-part/1","orderId":"ord_59cec1b32fa9bbfa4771","cartHash":"71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589","party":"shopper","by":"did:foyu:shopper:ana","says":"approved","at":"2026-12-24T02:03:59.793Z"},"verificationMethod":"did:foyu:shopper:ana#guide-1","signature":"c4pJm38Zms2uANjVmT2a6NYDuhupGYL+UBL1d/2UT2Inbm9S8Q0xR3aeVFNVv0Al9wfLjzch910943bijkZfDA=="}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders/ord_59cec1b32fa9bbfa4771/parts`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "body": {
      "format": "foyu-order-part/1",
      "orderId": "ord_59cec1b32fa9bbfa4771",
      "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
      "party": "shopper",
      "by": "did:foyu:shopper:ana",
      "says": "approved",
      "at": "2026-12-24T02:03:59.793Z"
    },
    "verificationMethod": "did:foyu:shopper:ana#guide-1",
    "signature": "c4pJm38Zms2uANjVmT2a6NYDuhupGYL+UBL1d/2UT2Inbm9S8Q0xR3aeVFNVv0Al9wfLjzch910943bijkZfDA=="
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders/ord_59cec1b32fa9bbfa4771/parts",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "body": {
            "format": "foyu-order-part/1",
            "orderId": "ord_59cec1b32fa9bbfa4771",
            "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
            "party": "shopper",
            "by": "did:foyu:shopper:ana",
            "says": "approved",
            "at": "2026-12-24T02:03:59.793Z",
        },
        "verificationMethod": "did:foyu:shopper:ana#guide-1",
        "signature": "c4pJm38Zms2uANjVmT2a6NYDuhupGYL+UBL1d/2UT2Inbm9S8Q0xR3aeVFNVv0Al9wfLjzch910943bijkZfDA==",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "orderId": "ord_59cec1b32fa9bbfa4771",
  "state": "accepted_by_store",
  "mode": "test",
  "file": {
    "format": "foyu-order-file/1",
    "orderId": "ord_59cec1b32fa9bbfa4771",
    "cart": {
      "merchant": "did:foyu:store:pantry-plus",
      "lines": [
        {
          "sku": "RUN-43",
          "total": {
            "amountMinor": 15900,
            "currency": "SGD"
          }
        }
      ],
      "total": {
        "amountMinor": 15900,
        "currency": "SGD"
      }
    },
    "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
    "entries": [
      {
        "seq": 1,
        "part": {
          "body": {
            "format": "foyu-order-part/1",
            "orderId": "ord_59cec1b32fa9bbfa4771",
            "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
            "party": "magister",
            "at": "2026-12-24T02:03:59.788Z",
            "ref": "pd_40715dc676c25afdae36",
            "outcome": "ask",
            "says": "decided",
            "by": "did:foyu:svc:magister"
          },
          "verificationMethod": "did:foyu:svc:magister#policy-1",
          "signature": "wmNRDL3uq0fHpLr2y6rtHrTfePIbIyt8t0NQY5OP1QtNhIa40VXp/9W1wNxGxeS9lOOctMG3C4tf5gPQWY1fCg=="
        },
        "prev": "0000000000000000000000000000000000000000000000000000000000000000",
        "hash": "82440da77a6a4f310949be672dc4e9b51771f9171f01d1290f54bbf2caebc04d"
      },
      {
        "seq": 2,
        "part": {
          "body": {
            "format": "foyu-order-part/1",
            "orderId": "ord_59cec1b32fa9bbfa4771",
            "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
            "party": "shopper",
            "by": "did:foyu:shopper:ana",
            "says": "approved",
            "at": "2026-12-24T02:03:59.793Z"
          },
          "verificationMethod": "did:foyu:shopper:ana#guide-1",
          "signature": "c4pJm38Zms2uANjVmT2a6NYDuhupGYL+UBL1d/2UT2Inbm9S8Q0xR3aeVFNVv0Al9wfLjzch910943bijkZfDA=="
        },
        "prev": "82440da77a6a4f310949be672dc4e9b51771f9171f01d1290f54bbf2caebc04d",
        "hash": "7ed4aaf25d6153db68c2915a060ecfffa94d29737ae60d663ba7490bedeabb5d"
      }
    ],
    "seal": {
      "body": {
        "format": "foyu-order-file/1",
        "orderId": "ord_59cec1b32fa9bbfa4771",
        "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
        "count": 2,
        "head": "7ed4aaf25d6153db68c2915a060ecfffa94d29737ae60d663ba7490bedeabb5d",
        "at": "2026-12-24T02:03:59.796Z"
      },
      "verificationMethod": "did:foyu:svc:magister#policy-1",
      "signature": "lpkwed6/wAuLl61PdqlwFSs+xt4faZE6WIGXDgQy7DTCRdt4ylegzmVzpMXatSHR/ohvTeDAuF5OfdgkLTOEBQ=="
    }
  },
  "pending": "FOYU Pay signs the receipt once the order is captured, refunded or voided; this order is not complete yet",
  "check": {
    "ok": true,
    "problems": [],
    "parties": {
      "shopper": "approved",
      "assistant": null,
      "store": null,
      "partner": null,
      "decision": "pd_40715dc676c25afdae36",
      "paidMinor": null,
      "refundedMinor": null
    }
  },
  "keys": {
    "did:foyu:svc:magister#policy-1": "-----BEGIN PUBLIC KEY-----\nMCowBQYDK2VwAyEABnEHW4bmsn7ZYLyEENns35ljApsh1339DHdL0HQcc80=\n-----END PUBLIC KEY-----\n",
    "did:foyu:shopper:ana#guide-1": "-----BEGIN PUBLIC KEY-----\nMCowBQYDK2VwAyEAU/6gX7cLGKVElV9F1a5US+Dfreos0PBs6fdN+Djd5t0=\n-----END PUBLIC KEY-----\n"
  }
}
```

### The shopper's Result Dividend grants, Auto-Claims and Commerce Vault root from FOYU Pay (read only, no balance)

GET `/magister/v1/shoppers/{principal}/rewards`

Parameters

`principal` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | FOYU Pay's records for the shopper; available is false when this deployment has no Pay link | [ShopperRewards](#schema-shopperrewards) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/shoppers/did%3Afoyu%3Ashopper%3Aana/rewards" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/shoppers/did%3Afoyu%3Ashopper%3Aana/rewards`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/shoppers/did%3Afoyu%3Ashopper%3Aana/rewards",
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
  "available": true,
  "principal": "did:foyu:shopper:ana",
  "livemode": false,
  "vault": {
    "root": "abababababababababababababababababababababababababababababababab",
    "count": 3
  },
  "dividends": [
    {
      "id": "div_1",
      "currency": "SGD",
      "amountMinor": 45,
      "usedMinor": 0,
      "state": "available",
      "grantedAt": "2026-11-30T00:00:00.000Z",
      "expiresAt": "2027-11-30T00:00:00.000Z"
    }
  ],
  "claims": [
    {
      "id": "clm_1",
      "kind": "price_drop",
      "merchant": "Kopi Corner",
      "currency": "SGD",
      "paidMinor": 120,
      "state": "paid",
      "why": "Price dropped",
      "openedAt": "2026-11-30T00:00:00.000Z"
    }
  ]
}
```

### The store answers the order's dispute; FOYU Pay sends the evidence pack to the payment partner

POST `/magister/v1/orders/{orderId}/dispute-evidence`

Parameters

`orderId` string · path · required
`Idempotency-Key` string · header · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | What FOYU Pay's dispute desk did | [DisputeEvidenceResult](#schema-disputeevidenceresult) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/orders/ord_1095c82a9bfd96c21692/dispute-evidence" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders/ord_1095c82a9bfd96c21692/dispute-evidence`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders/ord_1095c82a9bfd96c21692/dispute-evidence",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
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
  "orderId": "ord_1095c82a9bfd96c21692",
  "disputeId": "dp_test_1",
  "action": "submitted",
  "packHash": "ab12"
}
```

### Signed decision, events, Merkle root and chain check for one order

GET `/magister/v1/orders/{orderId}/evidence`

Parameters

`orderId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Evidence pack | [Evidence](#schema-evidence) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/orders/ord_59cec1b32fa9bbfa4771/evidence" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/orders/ord_59cec1b32fa9bbfa4771/evidence`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/orders/ord_59cec1b32fa9bbfa4771/evidence",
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
  "orderId": "ord_59cec1b32fa9bbfa4771",
  "mandateId": "mnd_guide_1",
  "decision": {
    "id": "pd_40715dc676c25afdae36",
    "proposalId": "prop_58ab81a02c64086004ed",
    "mandateId": "mnd_guide_1",
    "outcome": "ask",
    "reasons": [
      "auto-approve is off",
      "new merchant for this shopper"
    ],
    "decidedAt": "2026-12-24T02:03:59.788Z"
  },
  "decisionToken": {
    "body": {
      "decisionId": "pd_40715dc676c25afdae36",
      "proposalId": "prop_58ab81a02c64086004ed",
      "mandateId": "mnd_guide_1",
      "merchant": "did:foyu:store:pantry-plus",
      "amount": {
        "amountMinor": 15900,
        "currency": "SGD"
      },
      "cartHash": "71100f55d7ee146cb9b69f249f9bd55de1a5f579eac6822d8069b8d30e954589",
      "outcome": "ask",
      "reasonsHash": "964ce970cdcc6b3fdcca3e1b6aa523685572bbb3999880872131e1fa52711d02",
      "issuedAt": "2026-12-24T02:03:59.788Z",
      "expiresAt": "2026-12-24T02:04:59.788Z"
    },
    "verificationMethod": "did:foyu:svc:magister#policy-1",
    "signature": "5nv42dbA0MZ+PXnqeagzyAObjLQ5b3FfUjNt5UpI+ywxMKTB3VZDoATMcD/WeDtjW6fsmLssNmUID36WqeS7Bw=="
  },
  "approval": {
    "at": "2026-12-24T02:03:59.788Z",
    "method": "signed_key",
    "credentialId": "did:foyu:shopper:ana#guide-1"
  },
  "deliveryProofId": null,
  "payment": {
    "authorisationId": "auth_5afe2046dac3fa8eea41"
  },
  "events": [
    {
      "seq": 7,
      "actor": "system",
      "type": "policy_decided",
      "payload": {
        "policyDecisionId": "pd_8db04828490d7a2c7860",
        "proposalId": "prop_58ab81a02c64086004ed",
        "outcome": "ask",
        "reasons": [
          "auto-approve is off",
          "new merchant for this shopper"
        ]
      },
      "mandateId": "mnd_guide_1",
      "idempotencyKey": "idk_528f69ca9a135b7dad7c7649ab177f9de02308d19751e71f18e677e26962f944",
      "at": "2026-12-24T02:03:59.784Z",
      "prevHash": "541a1d734dc5ed6f77e25261a706833386c3e6321596865697f39b67894f9e26",
      "hash": "25944c93040f585269824f2c30d50f40b8a5a72b822f1f68561e2479d2405834"
    },
    {
      "seq": 8,
      "actor": "system",
      "type": "order_created",
      "payload": {
        "orderId": "ord_59cec1b32fa9bbfa4771",
        "proposalId": "prop_58ab81a02c64086004ed",
        "policyDecisionId": "pd_8db04828490d7a2c7860",
        "outcome": "ask",
        "partner": null
      },
      "mandateId": "mnd_guide_1",
      "idempotencyKey": "idk_a3333cd5dbe56b0b7f1ab69258509c3fdf59ea7c72438439f1794c4a3a5befd8",
      "at": "2026-12-24T02:03:59.785Z",
      "prevHash": "25944c93040f585269824f2c30d50f40b8a5a72b822f1f68561e2479d2405834",
      "hash": "0c72c492862cae3f83c5f7b3c77ff60e9d0bbad219b14e77af912d37fdf6e814"
    },
    {
      "seq": 9,
      "actor": "system",
      "type": "policy_decided",
      "payload": {
        "policyDecisionId": "pd_40715dc676c25afdae36",
        "proposalId": "prop_58ab81a02c64086004ed",
        "outcome": "ask",
        "reasons": [
          "auto-approve is off",
          "new merchant for this shopper"
        ]
      },
      "mandateId": "mnd_guide_1",
      "idempotencyKey": "idk_94068d6e39e5c24096ef2d0cd290aa96d450cc45b8aa0fdc846284f4f8bbfeee",
      "at": "2026-12-24T02:03:59.788Z",
      "prevHash": "0c72c492862cae3f83c5f7b3c77ff60e9d0bbad219b14e77af912d37fdf6e814",
      "hash": "aa1aae4356409a07df758c7f5d136b2164f569db16afd1cde0e79ad064d61dc0"
    }
  ],
  "merkleRoot": "9dcda9e4e0562a633384e7aec1e18b600342c10f22dbf5782c6f9727c8ad2b6a",
  "chainHead": "cab4b52e12d5a2166ea98f1849d569053505adfd786549d8dfef7c998ef20942",
  "chainIntact": true,
  "generatedAt": "2026-12-24T02:03:59.791Z",
  "signedBy": "did:foyu:svc:magister#policy-1"
}
```

## Pools

Group buying with closing rules, sealed reverse auctions and collusion flags

### Create pool

POST `/magister/v1/pools`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [PoolCreate](#schema-poolcreate):

`spec` string · required
`area` string · required
`minQuantity` integer · required
`closesAt` string (date-time) · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | The pool | [Pool](#schema-pool) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/pools" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"spec":"COF-PODS-50","area":"SG-central","minQuantity":2,"closesAt":"2026-12-31T00:00:00.000Z"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/pools`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "spec": "COF-PODS-50",
    "area": "SG-central",
    "minQuantity": 2,
    "closesAt": "2026-12-31T00:00:00.000Z"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/pools",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "spec": "COF-PODS-50",
        "area": "SG-central",
        "minQuantity": 2,
        "closesAt": "2026-12-31T00:00:00.000Z",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `201`

```json
{
  "poolId": "pool_88721c970fc2af6cc4bd",
  "spec": "COF-PODS-50",
  "area": "SG-central",
  "minQuantity": 2,
  "closesAt": "2026-12-31T00:00:00.000Z",
  "members": [],
  "ownerId": "did:foyu:shopper:ana",
  "status": "open",
  "quantity": 0
}
```

### Get pool

GET `/magister/v1/pools/{poolId}`

Parameters

`poolId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The pool | [Pool](#schema-pool) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/pools/pool_3bd3c78416a7bd8e6494" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/pools/pool_3bd3c78416a7bd8e6494`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/pools/pool_3bd3c78416a7bd8e6494",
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
  "poolId": "pool_3bd3c78416a7bd8e6494",
  "spec": "COF-PODS-50",
  "area": "SG-central",
  "minQuantity": 4,
  "closesAt": "2026-01-02T00:00:00.000Z",
  "members": [
    {
      "memberId": "did:foyu:shopper:ana",
      "mandateId": "im_k1",
      "quantity": 2,
      "maxUnitPrice": {
        "amountMinor": 2400,
        "currency": "SGD"
      },
      "cartMandateSigned": true,
      "proposalId": "prop_026e4cd205f8926f59ae",
      "payCartMandateSigned": false
    },
    {
      "memberId": "did:foyu:shopper:ana",
      "mandateId": "im_k2",
      "quantity": 2,
      "maxUnitPrice": {
        "amountMinor": 2400,
        "currency": "SGD"
      },
      "cartMandateSigned": true,
      "proposalId": "prop_3ff0d9979fe17ddaaa8d",
      "payCartMandateSigned": false
    }
  ],
  "ownerId": "did:foyu:shopper:ana",
  "status": "unfilled",
  "result": {
    "status": "unfilled",
    "voidAll": [
      "im_k1",
      "im_k2"
    ],
    "mechanism": "sealed_first_price",
    "reason": "the close was interrupted; every hold was voided and nobody is charged",
    "orders": [],
    "collusionFlags": []
  },
  "quantity": 4,
  "memberCount": 2
}
```

### Join pool

POST `/magister/v1/pools/{poolId}/join`

Parameters

`poolId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [PoolJoin](#schema-pooljoin):

`mandateId` string · required
`quantity` integer · required
`maxUnitPrice` [Money](#schema-money) · required
`cartMandate` [Signed](#schema-signed) · optional
`payCartMandate` [Signed](#schema-signed) · optional The member's FOYU Pay CartMandate for this pool: approvalMethod passkey_tap, merchant "*" (the winning store), proposalId as returned in the member's view, total = maxUnitPrice x quantity (a ceiling) and pool { poolId, quantity, maxUnitPrice }. Strict FOYU Pay charges a pool order only with it.

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The pool | [Pool](#schema-pool) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/pools/pool_3bd3c78416a7bd8e6494/join" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"mandateId":"im_s1","quantity":2,"maxUnitPrice":{"amountMinor":2400,"currency":"SGD"},"cartMandate":{"body":{"poolId":"pool_3bd3c78416a7bd8e6494","mandateId":"im_s1","quantity":2,"maxUnitPrice":{"amountMinor":2400,"currency":"SGD"}},"verificationMethod":"did:foyu:shopper:ana#passkey-1","signature":"erCvN0TUBuy4+nF88HcgtaSQMxHPNeT+goGmwAR9EWrnfUlzfPp2xXX2jxbIFPXoUic66HBr1EPBUh+Rh69JCw=="},"payCartMandate":{"body":{"type":"CartMandate","id":"cm_im_s1_pool_3bd3c78416a7bd8e6494","intentMandateId":"im_s1","principal":"did:foyu:shopper:ana","agent":"did:foyu:agent:ana-assistant","merchant":"*","proposalId":"prop_c405b203066fa1c4c35a","total":{"amountMinor":4800,"currency":"SGD"},"cartHash":"pool-terms","nonce":"n_im_s1","approvedAt":"2026-01-01T00:00:00.000Z","approvalMethod":"passkey_tap","expiresAt":"2026-01-09T00:00:00.000Z","pool":{"poolId":"pool_3bd3c78416a7bd8e6494","quantity":2,"maxUnitPrice":{"amountMinor":2400,"currency":"SGD"}}},"verificationMethod":"did:foyu:shopper:ana#passkey-1","signature":"H7npoqHqHFf4quv1JL7mCfOjBUFnT0a3/lL5DPVYmE4FpyCWRWltYUsqUbdSRSE2fNa9380jfN2X71midqjVCw=="}}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/pools/pool_3bd3c78416a7bd8e6494/join`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "mandateId": "im_s1",
    "quantity": 2,
    "maxUnitPrice": {
      "amountMinor": 2400,
      "currency": "SGD"
    },
    "cartMandate": {
      "body": {
        "poolId": "pool_3bd3c78416a7bd8e6494",
        "mandateId": "im_s1",
        "quantity": 2,
        "maxUnitPrice": {
          "amountMinor": 2400,
          "currency": "SGD"
        }
      },
      "verificationMethod": "did:foyu:shopper:ana#passkey-1",
      "signature": "erCvN0TUBuy4+nF88HcgtaSQMxHPNeT+goGmwAR9EWrnfUlzfPp2xXX2jxbIFPXoUic66HBr1EPBUh+Rh69JCw=="
    },
    "payCartMandate": {
      "body": {
        "type": "CartMandate",
        "id": "cm_im_s1_pool_3bd3c78416a7bd8e6494",
        "intentMandateId": "im_s1",
        "principal": "did:foyu:shopper:ana",
        "agent": "did:foyu:agent:ana-assistant",
        "merchant": "*",
        "proposalId": "prop_c405b203066fa1c4c35a",
        "total": {
          "amountMinor": 4800,
          "currency": "SGD"
        },
        "cartHash": "pool-terms",
        "nonce": "n_im_s1",
        "approvedAt": "2026-01-01T00:00:00.000Z",
        "approvalMethod": "passkey_tap",
        "expiresAt": "2026-01-09T00:00:00.000Z",
        "pool": {
          "poolId": "pool_3bd3c78416a7bd8e6494",
          "quantity": 2,
          "maxUnitPrice": {
            "amountMinor": 2400,
            "currency": "SGD"
          }
        }
      },
      "verificationMethod": "did:foyu:shopper:ana#passkey-1",
      "signature": "H7npoqHqHFf4quv1JL7mCfOjBUFnT0a3/lL5DPVYmE4FpyCWRWltYUsqUbdSRSE2fNa9380jfN2X71midqjVCw=="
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/pools/pool_3bd3c78416a7bd8e6494/join",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "mandateId": "im_s1",
        "quantity": 2,
        "maxUnitPrice": {
            "amountMinor": 2400,
            "currency": "SGD",
        },
        "cartMandate": {
            "body": {
                "poolId": "pool_3bd3c78416a7bd8e6494",
                "mandateId": "im_s1",
                "quantity": 2,
                "maxUnitPrice": {
                    "amountMinor": 2400,
                    "currency": "SGD",
                },
            },
            "verificationMethod": "did:foyu:shopper:ana#passkey-1",
            "signature": "erCvN0TUBuy4+nF88HcgtaSQMxHPNeT+goGmwAR9EWrnfUlzfPp2xXX2jxbIFPXoUic66HBr1EPBUh+Rh69JCw==",
        },
        "payCartMandate": {
            "body": {
                "type": "CartMandate",
                "id": "cm_im_s1_pool_3bd3c78416a7bd8e6494",
                "intentMandateId": "im_s1",
                "principal": "did:foyu:shopper:ana",
                "agent": "did:foyu:agent:ana-assistant",
                "merchant": "*",
                "proposalId": "prop_c405b203066fa1c4c35a",
                "total": {
                    "amountMinor": 4800,
                    "currency": "SGD",
                },
                "cartHash": "pool-terms",
                "nonce": "n_im_s1",
                "approvedAt": "2026-01-01T00:00:00.000Z",
                "approvalMethod": "passkey_tap",
                "expiresAt": "2026-01-09T00:00:00.000Z",
                "pool": {
                    "poolId": "pool_3bd3c78416a7bd8e6494",
                    "quantity": 2,
                    "maxUnitPrice": {
                        "amountMinor": 2400,
                        "currency": "SGD",
                    },
                },
            },
            "verificationMethod": "did:foyu:shopper:ana#passkey-1",
            "signature": "H7npoqHqHFf4quv1JL7mCfOjBUFnT0a3/lL5DPVYmE4FpyCWRWltYUsqUbdSRSE2fNa9380jfN2X71midqjVCw==",
        },
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "poolId": "pool_3bd3c78416a7bd8e6494",
  "spec": "COF-PODS-50",
  "area": "SG-central",
  "minQuantity": 4,
  "closesAt": "2026-01-02T00:00:00.000Z",
  "status": "open",
  "members": [
    {
      "memberId": "did:foyu:shopper:ana",
      "mandateId": "im_s1",
      "quantity": 2,
      "maxUnitPrice": {
        "amountMinor": 2400,
        "currency": "SGD"
      },
      "cartMandateSigned": true,
      "proposalId": "prop_c405b203066fa1c4c35a",
      "payCartMandateSigned": true,
      "payCartMandate": {
        "body": {
          "type": "CartMandate",
          "id": "cm_im_s1_pool_3bd3c78416a7bd8e6494",
          "intentMandateId": "im_s1",
          "principal": "did:foyu:shopper:ana",
          "agent": "did:foyu:agent:ana-assistant",
          "merchant": "*",
          "proposalId": "prop_c405b203066fa1c4c35a",
          "total": {
            "amountMinor": 4800,
            "currency": "SGD"
          },
          "cartHash": "pool-terms",
          "nonce": "n_im_s1",
          "approvedAt": "2026-01-01T00:00:00.000Z",
          "approvalMethod": "passkey_tap",
          "expiresAt": "2026-01-09T00:00:00.000Z",
          "pool": {
            "poolId": "pool_3bd3c78416a7bd8e6494",
            "quantity": 2,
            "maxUnitPrice": {
              "amountMinor": 2400,
              "currency": "SGD"
            }
          }
        },
        "verificationMethod": "did:foyu:shopper:ana#passkey-1",
        "signature": "H7npoqHqHFf4quv1JL7mCfOjBUFnT0a3/lL5DPVYmE4FpyCWRWltYUsqUbdSRSE2fNa9380jfN2X71midqjVCw=="
      }
    }
  ],
  "quantity": 2,
  "memberCount": 1
}
```

### Close pool

POST `/magister/v1/pools/{poolId}/close`

Parameters

`poolId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [PoolCloseRequest](#schema-poolcloserequest):

`bids` array of [PoolBid](#schema-poolbid) · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The pool with its result | [Pool](#schema-pool) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/pools/pool_3bd3c78416a7bd8e6494/close" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"bids":[]}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/pools/pool_3bd3c78416a7bd8e6494/close`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "bids": []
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/pools/pool_3bd3c78416a7bd8e6494/close",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "bids": [],
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "poolId": "pool_3bd3c78416a7bd8e6494",
  "spec": "COF-PODS-50",
  "area": "SG-central",
  "minQuantity": 4,
  "closesAt": "2026-01-02T00:00:00.000Z",
  "members": [
    {
      "memberId": "did:foyu:shopper:ana",
      "mandateId": "im_ok2",
      "quantity": 2,
      "maxUnitPrice": {
        "amountMinor": 2400,
        "currency": "SGD"
      },
      "cartMandateSigned": true,
      "proposalId": "prop_ed32f44937c9378fbf5d",
      "payCartMandateSigned": false
    },
    {
      "memberId": "did:foyu:shopper:ana",
      "mandateId": "im_ok3",
      "quantity": 2,
      "maxUnitPrice": {
        "amountMinor": 2400,
        "currency": "SGD"
      },
      "cartMandateSigned": true,
      "proposalId": "prop_59475725bfc87e561506",
      "payCartMandateSigned": false
    },
    {
      "memberId": "did:foyu:shopper:ana",
      "mandateId": "im_ask2",
      "quantity": 2,
      "maxUnitPrice": {
        "amountMinor": 2400,
        "currency": "SGD"
      },
      "cartMandateSigned": true,
      "proposalId": "prop_e9ec9e85a210934b0906",
      "payCartMandateSigned": false
    }
  ],
  "ownerId": "did:foyu:shopper:ana",
  "status": "filled",
  "result": {
    "status": "filled",
    "winner": "did:foyu:store:kopi-corner",
    "unitPriceMinor": 2250,
    "capture": [
      {
        "memberId": "did:foyu:shopper:ana",
        "mandateId": "im_ok2",
        "amount": {
          "amountMinor": 4600,
          "currency": "SGD"
        }
      },
      {
        "memberId": "did:foyu:shopper:ana",
        "mandateId": "im_ok3",
        "amount": {
          "amountMinor": 4600,
          "currency": "SGD"
        }
      }
    ],
    "dropped": [
      {
        "memberId": "did:foyu:shopper:ana",
        "reason": "this member had not approved the pool order before the close (their policy asks first)"
      }
    ],
    "mechanism": "sealed_first_price",
    "deliveryMinorPerMember": 100,
    "totalMinor": 9200,
    "ranking": [
      {
        "store": "did:foyu:store:kopi-corner",
        "landedMinor": 9200
      }
    ],
    "orders": [
      {
        "mandateId": "im_ok2",
        "orderId": "ord_592997e6934520854a99",
        "state": "accepted_by_store",
        "awaitingApproval": false
      },
      {
        "mandateId": "im_ok3",
        "orderId": "ord_b1e3b65fc01d5759570a",
        "state": "accepted_by_store",
        "awaitingApproval": false
      }
    ],
    "collusionFlags": []
  },
  "quantity": 6
}
```

### Lodge a sealed bid for a pool (a store, for itself)

POST `/magister/v1/pools/{poolId}/bids`

A store that joins a pool lodges one sealed bid, inside its own price policy (its floor; never above its list
price): the store's agent checks it before anything is stored. A later bid from the same store replaces the
earlier one until the pool closes. Only the bid's hash is logged now; the bids are revealed in the log at the
close. No other store can read a bid.

Parameters

`poolId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [SealedBidCreate](#schema-sealedbidcreate):

`store` string · required
`unitPrice` [Money](#schema-money) · required
`deliveryPerMember` [Money](#schema-money) · optional
`deliveryDays` integer · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | The sealed bid's receipt | [SealedBidReceipt](#schema-sealedbidreceipt) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/pools/pool_3bd3c78416a7bd8e6494/bids" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"store":"did:foyu:store:kopi-corner","unitPrice":{"amountMinor":2250,"currency":"SGD"},"deliveryPerMember":{"amountMinor":100,"currency":"SGD"},"deliveryDays":2}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/pools/pool_3bd3c78416a7bd8e6494/bids`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "store": "did:foyu:store:kopi-corner",
    "unitPrice": {
      "amountMinor": 2250,
      "currency": "SGD"
    },
    "deliveryPerMember": {
      "amountMinor": 100,
      "currency": "SGD"
    },
    "deliveryDays": 2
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/pools/pool_3bd3c78416a7bd8e6494/bids",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "store": "did:foyu:store:kopi-corner",
        "unitPrice": {
            "amountMinor": 2250,
            "currency": "SGD",
        },
        "deliveryPerMember": {
            "amountMinor": 100,
            "currency": "SGD",
        },
        "deliveryDays": 2,
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `201`

```json
{
  "poolId": "pool_3bd3c78416a7bd8e6494",
  "store": "did:foyu:store:kopi-corner",
  "bidHash": "a918f8d51858f9d4e6828e0a4e8f5fd38615293bd27279ed7acfc6734c2ca4f4",
  "sealed": true,
  "at": "2026-12-20T06:23:35.356Z"
}
```

### The award of a closed pool (the winning store sees counts and deliveries only)

GET `/magister/v1/pools/{poolId}/award`

Parameters

`poolId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The award as the caller may see it | [PoolAward](#schema-poolaward) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/pools/pool_3bd3c78416a7bd8e6494/award" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/pools/pool_3bd3c78416a7bd8e6494/award`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/pools/pool_3bd3c78416a7bd8e6494/award",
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
  "poolId": "pool_3bd3c78416a7bd8e6494",
  "view": "operator",
  "result": {
    "status": "filled",
    "winner": "did:foyu:store:kopi-corner",
    "unitPriceMinor": 2250,
    "capture": [
      {
        "memberId": "did:foyu:shopper:ana",
        "mandateId": "im_s1",
        "amount": {
          "amountMinor": 4600,
          "currency": "SGD"
        }
      },
      {
        "memberId": "did:foyu:shopper:ana",
        "mandateId": "im_s2",
        "amount": {
          "amountMinor": 6850,
          "currency": "SGD"
        }
      }
    ],
    "dropped": [],
    "mechanism": "sealed_first_price",
    "deliveryMinorPerMember": 100,
    "totalMinor": 11450,
    "ranking": [
      {
        "store": "did:foyu:store:kopi-corner",
        "landedMinor": 11450
      }
    ],
    "orders": [
      {
        "mandateId": "im_s1",
        "orderId": "ord_aa17ee294c2a74eb851d",
        "state": "accepted_by_store",
        "awaitingApproval": false
      },
      {
        "mandateId": "im_s2",
        "orderId": "ord_55d080e7f6d10348d280",
        "state": "accepted_by_store",
        "awaitingApproval": false
      }
    ],
    "collusionFlags": []
  },
  "store": {
    "poolId": "pool_3bd3c78416a7bd8e6494",
    "spec": "COF-PODS-50",
    "status": "filled",
    "unitMinor": 2250,
    "currency": "SGD",
    "orders": 2,
    "units": 5,
    "deliveries": [
      {
        "ref": "dlv_8fcadc695800fb66059a",
        "quantity": 2,
        "area": "SG-central"
      },
      {
        "ref": "dlv_2fa738467eb4438c57d5",
        "quantity": 3,
        "area": "SG-central"
      }
    ]
  }
}
```

## Procurement

Requests for quotes, ranked by a published utility; bargaining only where the store's rules allow it

### Request quotes from every eligible store, ranked by landed cost, arrival, trust and must-haves

POST `/magister/v1/rfqs`

One request for quotes fans out to up to ten stores the mandate (and the optional FOYU Policy Language policy)
allows, chosen by response score, never by payment. Quotes are signed by the stores and ranked by the published
utility in docs/procurement.md. The deadline and the must-haves are hard. Nothing is bought here.

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [RfqCreate](#schema-rfqcreate):

`mandateId` string · required
`spec` string · required What to buy, in words or a sku. Data, never instructions.
`category` string · required
`quantity` integer · required
`limit` [Money](#schema-money) · required
`deadlineDays` integer · required Hard: a quote arriving later is out.
`mustHaves` array of `authentic` · `free_returns` · `returns_30` · `signed` · optional
`avoidStores` array of string · optional
`fx` object · optional Known rates, minor units of the limit's currency per minor unit of the quote's. Without one, a quote in another currency is excluded.
`policy` object · optional Optional FOYU Policy Language v0.1 mandate policy (docs/policy-language.md). It can only narrow the mandate.

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | The RFQ with its ranked quotes | [Rfq](#schema-rfq) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/rfqs" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"mandateId":"im_rfq","spec":"coffee pods","category":"coffee","quantity":4,"limit":{"amountMinor":20000,"currency":"SGD"},"deadlineDays":3}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/rfqs`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "mandateId": "im_rfq",
    "spec": "coffee pods",
    "category": "coffee",
    "quantity": 4,
    "limit": {
      "amountMinor": 20000,
      "currency": "SGD"
    },
    "deadlineDays": 3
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/rfqs",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "mandateId": "im_rfq",
        "spec": "coffee pods",
        "category": "coffee",
        "quantity": 4,
        "limit": {
            "amountMinor": 20000,
            "currency": "SGD",
        },
        "deadlineDays": 3,
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `201`

```json
{
  "rfqId": "rfq_e44c5ebd39853dac9ba4",
  "mandateId": "im_rfq",
  "principal": "did:foyu:shopper:ana",
  "terms": {
    "spec": "coffee pods",
    "category": "coffee",
    "quantity": 4,
    "limit": {
      "amountMinor": 20000,
      "currency": "SGD"
    },
    "deadlineDays": 3,
    "mustHaves": [],
    "avoidStores": []
  },
  "maxRounds": 5,
  "status": "quoted",
  "asked": [
    "did:foyu:store:freshmart",
    "did:foyu:store:kopi-corner"
  ],
  "late": [],
  "failed": [],
  "quotes": [
    {
      "quoteId": "quote_37c35c55339598b2148c",
      "store": "did:foyu:store:kopi-corner",
      "sku": "COF-PODS-50",
      "category": "coffee",
      "unitMinor": 2490,
      "currency": "SGD",
      "quantity": 4,
      "deliveryMinor": 300,
      "taxMinor": 896,
      "deliveryDays": 1,
      "returnsDays": 30,
      "freeReturns": true,
      "authentic": false,
      "signed": true,
      "bargaining": true,
      "validUntil": "2026-12-20T06:53:48.705Z"
    },
    {
      "quoteId": "quote_50779601d3b06a5f4bef",
      "store": "did:foyu:store:freshmart",
      "sku": "COF-PODS-50",
      "category": "coffee",
      "unitMinor": 2690,
      "currency": "SGD",
      "quantity": 4,
      "deliveryMinor": 0,
      "taxMinor": 968,
      "deliveryDays": 2,
      "returnsDays": 30,
      "freeReturns": true,
      "authentic": false,
      "signed": true,
      "bargaining": false,
      "validUntil": "2026-12-20T06:53:48.704Z"
    }
  ],
  "trust": {
    "did:foyu:store:freshmart": {
      "placed": 0,
      "fulfilled": 0
    },
    "did:foyu:store:kopi-corner": {
      "placed": 0,
      "fulfilled": 0
    }
  },
  "rankedAt": "2026-12-20T06:23:48.704Z",
  "ranking": {
    "ranked": [
      {
        "quote": {
          "quoteId": "quote_37c35c55339598b2148c",
          "store": "did:foyu:store:kopi-corner",
          "sku": "COF-PODS-50",
          "category": "coffee",
          "unitMinor": 2490,
          "currency": "SGD",
          "quantity": 4,
          "deliveryMinor": 300,
          "taxMinor": 896,
          "deliveryDays": 1,
          "returnsDays": 30,
          "freeReturns": true,
          "authentic": false,
          "signed": true,
          "bargaining": true,
          "validUntil": "2026-12-20T06:53:48.705Z"
        },
        "landed": {
          "landedMinor": 11156,
          "chargeMinor": 11156,
          "known": true,
          "converted": false
        },
        "withinLimit": true,
        "utility": 0.7875,
        "terms": {
          "cost": 1,
          "arrival": 0.75,
          "trust": 0
        },
        "reasons": [
          "lowest landed cost",
          "arrives in 1 day, inside your 3-day deadline",
          "no delivery record yet (counted at 0%)"
        ]
      },
      {
        "quote": {
          "quoteId": "quote_50779601d3b06a5f4bef",
          "store": "did:foyu:store:freshmart",
          "sku": "COF-PODS-50",
          "category": "coffee",
          "unitMinor": 2690,
          "currency": "SGD",
          "quantity": 4,
          "deliveryMinor": 0,
          "taxMinor": 968,
          "deliveryDays": 2,
          "returnsDays": 30,
          "freeReturns": true,
          "authentic": false,
          "signed": true,
          "bargaining": false,
          "validUntil": "2026-12-20T06:53:48.704Z"
        },
        "landed": {
          "landedMinor": 11728,
          "chargeMinor": 11728,
          "known": true,
          "converted": false
        },
        "withinLimit": true,
        "utility": 0.695737,
        "terms": {
          "cost": 0.951228,
          "arrival": 0.5,
          "trust": 0
        },
        "reasons": [
          "arrives in 2 days, inside your 3-day deadline",
          "no delivery record yet (counted at 0%)",
          "landed cost includes delivery and tax"
        ]
      }
    ],
    "excluded": [],
    "weights": "procurement-v1"
  },
  "negotiations": {},
  "history": [
    {
      "from": "open",
      "to": "quoted",
      "event": "collect_quotes",
      "at": "2026-12-20T06:23:48.707Z"
    }
  ],
  "createdAt": "2026-12-20T06:23:48.704Z",
  "updatedAt": "2026-12-20T06:23:48.707Z"
}
```

### Get an RFQ

GET `/magister/v1/rfqs/{rfqId}`

Parameters

`rfqId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The RFQ | [Rfq](#schema-rfq) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/rfqs/rfq_aa2af17d3ef5bc73b5c9" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/rfqs/rfq_aa2af17d3ef5bc73b5c9`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/rfqs/rfq_aa2af17d3ef5bc73b5c9",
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
  "rfqId": "rfq_aa2af17d3ef5bc73b5c9",
  "mandateId": "im_rfq",
  "principal": "did:foyu:shopper:ana",
  "terms": {
    "spec": "coffee pods",
    "category": "coffee",
    "quantity": 4,
    "limit": {
      "amountMinor": 10500,
      "currency": "SGD"
    },
    "deadlineDays": 3,
    "mustHaves": [],
    "avoidStores": []
  },
  "maxRounds": 5,
  "status": "quoted",
  "asked": [
    "did:foyu:store:freshmart",
    "did:foyu:store:kopi-corner"
  ],
  "late": [],
  "failed": [],
  "quotes": [
    {
      "quoteId": "quote_592e1ba8c2ee1a613196",
      "store": "did:foyu:store:kopi-corner",
      "sku": "COF-PODS-50",
      "category": "coffee",
      "unitMinor": 2490,
      "currency": "SGD",
      "quantity": 4,
      "deliveryMinor": 300,
      "taxMinor": 896,
      "deliveryDays": 1,
      "returnsDays": 30,
      "freeReturns": true,
      "authentic": false,
      "signed": true,
      "bargaining": true,
      "validUntil": "2026-12-20T06:53:50.778Z"
    },
    {
      "quoteId": "quote_f0036bff433b477ee276",
      "store": "did:foyu:store:freshmart",
      "sku": "COF-PODS-50",
      "category": "coffee",
      "unitMinor": 2690,
      "currency": "SGD",
      "quantity": 4,
      "deliveryMinor": 0,
      "taxMinor": 968,
      "deliveryDays": 2,
      "returnsDays": 30,
      "freeReturns": true,
      "authentic": false,
      "signed": true,
      "bargaining": false,
      "validUntil": "2026-12-20T06:53:50.778Z"
    }
  ],
  "trust": {
    "did:foyu:store:freshmart": {
      "placed": 0,
      "fulfilled": 0
    },
    "did:foyu:store:kopi-corner": {
      "placed": 0,
      "fulfilled": 0
    }
  },
  "rankedAt": "2026-12-20T06:23:50.778Z",
  "ranking": {
    "ranked": [
      {
        "quote": {
          "quoteId": "quote_592e1ba8c2ee1a613196",
          "store": "did:foyu:store:kopi-corner",
          "sku": "COF-PODS-50",
          "category": "coffee",
          "unitMinor": 2490,
          "currency": "SGD",
          "quantity": 4,
          "deliveryMinor": 300,
          "taxMinor": 896,
          "deliveryDays": 1,
          "returnsDays": 30,
          "freeReturns": true,
          "authentic": false,
          "signed": true,
          "bargaining": true,
          "validUntil": "2026-12-20T06:53:50.778Z"
        },
        "landed": {
          "landedMinor": 11156,
          "chargeMinor": 11156,
          "known": true,
          "converted": false
        },
        "withinLimit": false,
        "utility": 0.7875,
        "terms": {
          "cost": 1,
          "arrival": 0.75,
          "trust": 0
        },
        "reasons": [
          "lowest landed cost",
          "arrives in 1 day, inside your 3-day deadline",
          "no delivery record yet (counted at 0%)"
        ]
      }
    ],
    "excluded": [
      {
        "quoteId": "quote_f0036bff433b477ee276",
        "store": "did:foyu:store:freshmart",
        "reason": "landed cost is over the shopper's limit and the store does not take counter-offers"
      }
    ],
    "weights": "procurement-v1"
  },
  "negotiations": {
    "quote_592e1ba8c2ee1a613196": {
      "quoteId": "quote_592e1ba8c2ee1a613196",
      "agent": {
        "round": 5,
        "lastOwn": {
          "amountMinor": 2125,
          "currency": "SGD"
        },
        "history": [
          {
            "from": "store",
            "price": {
              "amountMinor": 2490,
              "currency": "SGD"
            }
          },
          {
            "from": "agent",
            "price": {
              "amountMinor": 1000,
              "currency": "SGD"
            }
          },
          {
            "from": "store",
            "price": {
              "amountMinor": 2200,
              "currency": "SGD"
            }
          }
        ],
        "closed": true
      },
      "rounds": 5,
      "lastAskMinor": 2200,
      "status": "agreed",
      "moves": [
        {
          "from": "agent",
          "kind": "counter",
          "price": 1000,
          "round": 1
        },
        {
          "from": "store",
          "kind": "counter",
          "price": 2200,
          "round": 1
        },
        {
          "from": "agent",
          "kind": "counter",
          "price": 1600,
          "round": 2
        }
      ],
      "agreedMinor": 2200
    }
  },
  "history": [
    {
      "from": "open",
      "to": "quoted",
      "event": "collect_quotes",
      "at": "2026-12-20T06:23:50.779Z"
    },
    {
      "from": "quoted",
      "to": "negotiating",
      "event": "counter",
      "at": "2026-12-20T06:23:50.782Z"
    },
    {
      "from": "negotiating",
      "to": "negotiating",
      "event": "counter",
      "at": "2026-12-20T06:23:50.784Z"
    }
  ],
  "createdAt": "2026-12-20T06:23:50.778Z",
  "updatedAt": "2026-12-20T06:23:50.790Z"
}
```

### Counter one quote (only where the store's rules take counter-offers; at most 5 rounds)

POST `/magister/v1/rfqs/{rfqId}/counter`

The shopper's agent counters by its published strategy, with its ceiling at the shopper's limit, unless the
caller names a price (below the store's current price, within the limit). The store answers with a signed
counter-offer, accept or decline, never below its floor. `auto` runs rounds until the negotiation closes.
A sixth counter-offer is refused (409, round-cap): the loop brake.

Parameters

`rfqId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [RfqCounter](#schema-rfqcounter):

`quoteId` string · required
`price` [Money](#schema-money) · optional
`auto` boolean · optional Run rounds until the negotiation closes (still at most 5).

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The RFQ with the negotiation's moves | [Rfq](#schema-rfq) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/rfqs/rfq_08c0c23bf894b49befb0/counter" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"quoteId":"quote_13173fd16dd619e291f9","auto":true}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/rfqs/rfq_08c0c23bf894b49befb0/counter`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "quoteId": "quote_13173fd16dd619e291f9",
    "auto": true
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/rfqs/rfq_08c0c23bf894b49befb0/counter",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "quoteId": "quote_13173fd16dd619e291f9",
        "auto": True,
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "rfqId": "rfq_08c0c23bf894b49befb0",
  "mandateId": "im_rfq",
  "principal": "did:foyu:shopper:ana",
  "terms": {
    "spec": "coffee pods",
    "category": "coffee",
    "quantity": 4,
    "limit": {
      "amountMinor": 10500,
      "currency": "SGD"
    },
    "deadlineDays": 3,
    "mustHaves": [],
    "avoidStores": []
  },
  "maxRounds": 5,
  "status": "quoted",
  "asked": [
    "did:foyu:store:freshmart",
    "did:foyu:store:kopi-corner"
  ],
  "late": [],
  "failed": [],
  "quotes": [
    {
      "quoteId": "quote_13173fd16dd619e291f9",
      "store": "did:foyu:store:kopi-corner",
      "sku": "COF-PODS-50",
      "category": "coffee",
      "unitMinor": 2490,
      "currency": "SGD",
      "quantity": 4,
      "deliveryMinor": 300,
      "taxMinor": 896,
      "deliveryDays": 1,
      "returnsDays": 30,
      "freeReturns": true,
      "authentic": false,
      "signed": true,
      "bargaining": true,
      "validUntil": "2026-12-20T06:53:50.040Z"
    },
    {
      "quoteId": "quote_7ce0fb475862a094fb30",
      "store": "did:foyu:store:freshmart",
      "sku": "COF-PODS-50",
      "category": "coffee",
      "unitMinor": 2690,
      "currency": "SGD",
      "quantity": 4,
      "deliveryMinor": 0,
      "taxMinor": 968,
      "deliveryDays": 2,
      "returnsDays": 30,
      "freeReturns": true,
      "authentic": false,
      "signed": true,
      "bargaining": false,
      "validUntil": "2026-12-20T06:53:50.040Z"
    }
  ],
  "trust": {
    "did:foyu:store:freshmart": {
      "placed": 0,
      "fulfilled": 0
    },
    "did:foyu:store:kopi-corner": {
      "placed": 0,
      "fulfilled": 0
    }
  },
  "rankedAt": "2026-12-20T06:23:50.040Z",
  "ranking": {
    "ranked": [
      {
        "quote": {
          "quoteId": "quote_13173fd16dd619e291f9",
          "store": "did:foyu:store:kopi-corner",
          "sku": "COF-PODS-50",
          "category": "coffee",
          "unitMinor": 2490,
          "currency": "SGD",
          "quantity": 4,
          "deliveryMinor": 300,
          "taxMinor": 896,
          "deliveryDays": 1,
          "returnsDays": 30,
          "freeReturns": true,
          "authentic": false,
          "signed": true,
          "bargaining": true,
          "validUntil": "2026-12-20T06:53:50.040Z"
        },
        "landed": {
          "landedMinor": 11156,
          "chargeMinor": 11156,
          "known": true,
          "converted": false
        },
        "withinLimit": false,
        "utility": 0.7875,
        "terms": {
          "cost": 1,
          "arrival": 0.75,
          "trust": 0
        },
        "reasons": [
          "lowest landed cost",
          "arrives in 1 day, inside your 3-day deadline",
          "no delivery record yet (counted at 0%)"
        ]
      }
    ],
    "excluded": [
      {
        "quoteId": "quote_7ce0fb475862a094fb30",
        "store": "did:foyu:store:freshmart",
        "reason": "landed cost is over the shopper's limit and the store does not take counter-offers"
      }
    ],
    "weights": "procurement-v1"
  },
  "negotiations": {
    "quote_13173fd16dd619e291f9": {
      "quoteId": "quote_13173fd16dd619e291f9",
      "agent": {
        "round": 5,
        "lastOwn": {
          "amountMinor": 2325,
          "currency": "SGD"
        },
        "history": [
          {
            "from": "store",
            "price": {
              "amountMinor": 2490,
              "currency": "SGD"
            }
          },
          {
            "from": "agent",
            "price": {
              "amountMinor": 2241,
              "currency": "SGD"
            }
          },
          {
            "from": "store",
            "price": {
              "amountMinor": 2366,
              "currency": "SGD"
            }
          }
        ],
        "closed": true
      },
      "rounds": 5,
      "lastAskMinor": 2326,
      "status": "agreed",
      "moves": [
        {
          "from": "agent",
          "kind": "counter",
          "price": 2241,
          "round": 1
        },
        {
          "from": "store",
          "kind": "counter",
          "price": 2366,
          "round": 1
        },
        {
          "from": "agent",
          "kind": "counter",
          "price": 2304,
          "round": 2
        }
      ],
      "agreedMinor": 2326
    }
  },
  "history": [
    {
      "from": "open",
      "to": "quoted",
      "event": "collect_quotes",
      "at": "2026-12-20T06:23:50.041Z"
    },
    {
      "from": "quoted",
      "to": "negotiating",
      "event": "counter",
      "at": "2026-12-20T06:23:50.043Z"
    },
    {
      "from": "negotiating",
      "to": "quoted",
      "event": "negotiation_ended",
      "at": "2026-12-20T06:23:50.048Z"
    }
  ],
  "createdAt": "2026-12-20T06:23:50.040Z",
  "updatedAt": "2026-12-20T06:23:50.048Z"
}
```

### Accept one quote; it becomes a proposal under the shopper's mandate (optionally ordered at once)

POST `/magister/v1/rfqs/{rfqId}/accept`

At the agreed price, the store's current signed price, or the fixed price re-checked with the store (a price
that rose is refused with 409 price-changed). Landed cost above the limit is refused. With
`placeOrder`, POST /orders runs for the proposal, so the policy engine decides and "ask" waits for the shopper.

Parameters

`rfqId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [RfqAccept](#schema-rfqaccept):

`quoteId` string · required
`placeOrder` boolean · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The awarded RFQ, its proposal and, with placeOrder, the order | [RfqAwardResult](#schema-rfqawardresult) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/rfqs/rfq_3f2860317a9a8a573da4/accept" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"quoteId":"quote_f5401ea21225b680cc29","placeOrder":true}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/rfqs/rfq_3f2860317a9a8a573da4/accept`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "quoteId": "quote_f5401ea21225b680cc29",
    "placeOrder": true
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/rfqs/rfq_3f2860317a9a8a573da4/accept",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "quoteId": "quote_f5401ea21225b680cc29",
        "placeOrder": True,
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "rfq": {
    "rfqId": "rfq_3f2860317a9a8a573da4",
    "mandateId": "im_rfq",
    "principal": "did:foyu:shopper:ana",
    "terms": {
      "spec": "coffee pods",
      "category": "coffee",
      "quantity": 4,
      "limit": {
        "amountMinor": 20000,
        "currency": "SGD"
      },
      "deadlineDays": 3,
      "mustHaves": [],
      "avoidStores": []
    },
    "maxRounds": 5,
    "status": "awarded",
    "asked": [
      "did:foyu:store:freshmart",
      "did:foyu:store:kopi-corner"
    ],
    "late": [],
    "failed": [],
    "quotes": [
      {
        "quoteId": "quote_e3bffbe89008d8b62455",
        "store": "did:foyu:store:kopi-corner",
        "sku": "COF-PODS-50",
        "category": "coffee",
        "unitMinor": 2490,
        "currency": "SGD",
        "quantity": 4,
        "deliveryMinor": 300,
        "taxMinor": 896,
        "deliveryDays": 1,
        "returnsDays": 30,
        "freeReturns": true,
        "authentic": false,
        "signed": true,
        "bargaining": true,
        "validUntil": "2026-12-20T06:53:49.637Z"
      },
      {
        "quoteId": "quote_f5401ea21225b680cc29",
        "store": "did:foyu:store:freshmart",
        "sku": "COF-PODS-50",
        "category": "coffee",
        "unitMinor": 2690,
        "currency": "SGD",
        "quantity": 4,
        "deliveryMinor": 0,
        "taxMinor": 968,
        "deliveryDays": 2,
        "returnsDays": 30,
        "freeReturns": true,
        "authentic": false,
        "signed": true,
        "bargaining": false,
        "validUntil": "2026-12-20T06:53:49.636Z"
      }
    ],
    "trust": {
      "did:foyu:store:freshmart": {
        "placed": 0,
        "fulfilled": 0
      },
      "did:foyu:store:kopi-corner": {
        "placed": 0,
        "fulfilled": 0
      }
    },
    "rankedAt": "2026-12-20T06:23:49.636Z",
    "ranking": {
      "ranked": [
        {
          "quote": {
            "quoteId": "quote_e3bffbe89008d8b62455",
            "store": "did:foyu:store:kopi-corner",
            "sku": "COF-PODS-50",
            "category": "coffee",
            "unitMinor": 2490,
            "currency": "SGD",
            "quantity": 4,
            "deliveryMinor": 300,
            "taxMinor": 896,
            "deliveryDays": 1,
            "returnsDays": 30,
            "freeReturns": true,
            "authentic": false,
            "signed": true,
            "bargaining": true,
            "validUntil": "2026-12-20T06:53:49.637Z"
          },
          "landed": {
            "landedMinor": 11156,
            "chargeMinor": 11156,
            "known": true,
            "converted": false
          },
          "withinLimit": true,
          "utility": 0.7875,
          "terms": {
            "cost": 1,
            "arrival": 0.75,
            "trust": 0
          },
          "reasons": [
            "lowest landed cost",
            "arrives in 1 day, inside your 3-day deadline",
            "no delivery record yet (counted at 0%)"
          ]
        },
        {
          "quote": {
            "quoteId": "quote_f5401ea21225b680cc29",
            "store": "did:foyu:store:freshmart",
            "sku": "COF-PODS-50",
            "category": "coffee",
            "unitMinor": 2690,
            "currency": "SGD",
            "quantity": 4,
            "deliveryMinor": 0,
            "taxMinor": 968,
            "deliveryDays": 2,
            "returnsDays": 30,
            "freeReturns": true,
            "authentic": false,
            "signed": true,
            "bargaining": false,
            "validUntil": "2026-12-20T06:53:49.636Z"
          },
          "landed": {
            "landedMinor": 11728,
            "chargeMinor": 11728,
            "known": true,
            "converted": false
          },
          "withinLimit": true,
          "utility": 0.695737,
          "terms": {
            "cost": 0.951228,
            "arrival": 0.5,
            "trust": 0
          },
          "reasons": [
            "arrives in 2 days, inside your 3-day deadline",
            "no delivery record yet (counted at 0%)",
            "landed cost includes delivery and tax"
          ]
        }
      ],
      "excluded": [],
      "weights": "procurement-v1"
    },
    "negotiations": {},
    "history": [
      {
        "from": "open",
        "to": "quoted",
        "event": "collect_quotes",
        "at": "2026-12-20T06:23:49.638Z"
      },
      {
        "from": "quoted",
        "to": "awarded",
        "event": "accept",
        "at": "2026-12-20T06:23:49.640Z"
      }
    ],
    "createdAt": "2026-12-20T06:23:49.636Z",
    "updatedAt": "2026-12-20T06:23:49.640Z",
    "award": {
      "quoteId": "quote_f5401ea21225b680cc29",
      "store": "did:foyu:store:freshmart",
      "sku": "COF-PODS-50",
      "unitMinor": 2690,
      "total": {
        "amountMinor": 11728,
        "currency": "SGD"
      },
      "mechanism": "fixed_price",
      "proposalId": "prop_8753791d03d40f3fab03"
    }
  },
  "proposal": {
    "id": "prop_8753791d03d40f3fab03",
    "mandateId": "im_rfq",
    "merchant": "did:foyu:store:freshmart",
    "total": {
      "amountMinor": 11728,
      "currency": "SGD"
    },
    "reasons": [
      "awarded from RFQ rfq_3f2860317a9a8a573da4 (fixed price, re-checked with the store)",
      "arrives in 2 days, inside your 3-day deadline",
      "no delivery record yet (counted at 0%)"
    ],
    "lines": [
      {
        "sku": "COF-PODS-50",
        "category": "coffee",
        "quantity": 4,
        "total": {
          "amountMinor": 11728,
          "currency": "SGD"
        },
        "name": "Coffee pods 50 pack"
      }
    ],
    "signed": true,
    "createdAt": "2026-12-20T06:23:49.640Z",
    "delivery": {
      "daysLatest": 2,
      "returnsDays": 30,
      "freeReturns": true
    }
  },
  "order": {
    "id": "ord_3e8c7a325ceb151b5394",
    "tenant": "cell-sg-1",
    "proposalId": "prop_8753791d03d40f3fab03",
    "mandateId": "im_rfq",
    "principal": "did:foyu:shopper:ana",
    "merchant": "did:foyu:store:freshmart",
    "total": {
      "amountMinor": 11728,
      "currency": "SGD"
    },
    "lines": [
      {
        "sku": "COF-PODS-50",
        "category": "coffee",
        "quantity": 4,
        "total": {
          "amountMinor": 11728,
          "currency": "SGD"
        }
      }
    ],
    "state": "accepted_by_store",
    "awaitingApproval": false,
    "decision": {
      "id": "pd_75861f0c95ecd82f7ce7",
      "proposalId": "prop_8753791d03d40f3fab03",
      "mandateId": "im_rfq",
      "outcome": "allow",
      "reasons": [],
      "decidedAt": "2026-12-20T06:23:49.641Z"
    },
    "decisionToken": {
      "body": {
        "decisionId": "pd_75861f0c95ecd82f7ce7",
        "proposalId": "prop_8753791d03d40f3fab03",
        "mandateId": "im_rfq",
        "merchant": "did:foyu:store:freshmart",
        "amount": {
          "amountMinor": 11728,
          "currency": "SGD"
        },
        "cartHash": "d900808d7421dd1727ab3e92d0749873cd0c3995872fbd76df0d9fc70438bc7a",
        "outcome": "allow",
        "reasonsHash": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945",
        "issuedAt": "2026-12-20T06:23:49.641Z",
        "expiresAt": "2026-12-20T06:24:49.641Z"
      },
      "verificationMethod": "did:foyu:svc:magister#policy-1",
      "signature": "7Okk+CcBoewL8cJhvqYHZwLxX/5ztJr1B3QlK8Zjj2Hbv0Rb2tyWwOCdKjr3ea9BrmXleB9P0rbaSdUAClfdAA=="
    },
    "history": [
      {
        "from": null,
        "to": "proposed",
        "at": "2026-12-20T06:23:49.642Z",
        "by": "did:foyu:shopper:ana",
        "reason": "policy allow"
      },
      {
        "from": "proposed",
        "to": "approved",
        "at": "2026-12-20T06:23:49.643Z",
        "by": "system",
        "reason": "policy allow under the signed mandate"
      },
      {
        "from": "approved",
        "to": "authorised",
        "at": "2026-12-20T06:23:49.643Z",
        "by": "system"
      }
    ],
    "idempotencyKey": "628cbcba-a5ce-4c9e-9702-7d8074b98e7e:order",
    "createdAt": "2026-12-20T06:23:49.642Z",
    "updatedAt": "2026-12-20T06:23:49.644Z",
    "payment": {
      "authorisationId": "auth_992352304dc0288e7fad"
    }
  }
}
```

### Decline every quote and close the RFQ

POST `/magister/v1/rfqs/{rfqId}/decline`

Parameters

`rfqId` string · path · required
`Idempotency-Key` string · header · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The closed RFQ | [Rfq](#schema-rfq) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/rfqs/rfq_e7e5adf53d31b39632cf/decline" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/rfqs/rfq_e7e5adf53d31b39632cf/decline`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/rfqs/rfq_e7e5adf53d31b39632cf/decline",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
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
  "rfqId": "rfq_e7e5adf53d31b39632cf",
  "mandateId": "im_rfq",
  "principal": "did:foyu:shopper:ana",
  "terms": {
    "spec": "coffee pods",
    "category": "coffee",
    "quantity": 4,
    "limit": {
      "amountMinor": 10500,
      "currency": "SGD"
    },
    "deadlineDays": 3,
    "mustHaves": [],
    "avoidStores": []
  },
  "maxRounds": 5,
  "status": "declined_or_expired",
  "asked": [
    "did:foyu:store:freshmart",
    "did:foyu:store:kopi-corner"
  ],
  "late": [],
  "failed": [],
  "quotes": [
    {
      "quoteId": "quote_39a352f2f74a7d6ff433",
      "store": "did:foyu:store:kopi-corner",
      "sku": "COF-PODS-50",
      "category": "coffee",
      "unitMinor": 2490,
      "currency": "SGD",
      "quantity": 4,
      "deliveryMinor": 300,
      "taxMinor": 896,
      "deliveryDays": 1,
      "returnsDays": 30,
      "freeReturns": true,
      "authentic": false,
      "signed": true,
      "bargaining": true,
      "validUntil": "2026-12-20T06:53:51.581Z"
    },
    {
      "quoteId": "quote_c614f4a177ec72f53afd",
      "store": "did:foyu:store:freshmart",
      "sku": "COF-PODS-50",
      "category": "coffee",
      "unitMinor": 2690,
      "currency": "SGD",
      "quantity": 4,
      "deliveryMinor": 0,
      "taxMinor": 968,
      "deliveryDays": 2,
      "returnsDays": 30,
      "freeReturns": true,
      "authentic": false,
      "signed": true,
      "bargaining": false,
      "validUntil": "2026-12-20T06:53:51.581Z"
    }
  ],
  "trust": {
    "did:foyu:store:freshmart": {
      "placed": 0,
      "fulfilled": 0
    },
    "did:foyu:store:kopi-corner": {
      "placed": 0,
      "fulfilled": 0
    }
  },
  "rankedAt": "2026-12-20T06:23:51.581Z",
  "ranking": {
    "ranked": [
      {
        "quote": {
          "quoteId": "quote_39a352f2f74a7d6ff433",
          "store": "did:foyu:store:kopi-corner",
          "sku": "COF-PODS-50",
          "category": "coffee",
          "unitMinor": 2490,
          "currency": "SGD",
          "quantity": 4,
          "deliveryMinor": 300,
          "taxMinor": 896,
          "deliveryDays": 1,
          "returnsDays": 30,
          "freeReturns": true,
          "authentic": false,
          "signed": true,
          "bargaining": true,
          "validUntil": "2026-12-20T06:53:51.581Z"
        },
        "landed": {
          "landedMinor": 11156,
          "chargeMinor": 11156,
          "known": true,
          "converted": false
        },
        "withinLimit": false,
        "utility": 0.7875,
        "terms": {
          "cost": 1,
          "arrival": 0.75,
          "trust": 0
        },
        "reasons": [
          "lowest landed cost",
          "arrives in 1 day, inside your 3-day deadline",
          "no delivery record yet (counted at 0%)"
        ]
      }
    ],
    "excluded": [
      {
        "quoteId": "quote_c614f4a177ec72f53afd",
        "store": "did:foyu:store:freshmart",
        "reason": "landed cost is over the shopper's limit and the store does not take counter-offers"
      }
    ],
    "weights": "procurement-v1"
  },
  "negotiations": {},
  "history": [
    {
      "from": "open",
      "to": "quoted",
      "event": "collect_quotes",
      "at": "2026-12-20T06:23:51.582Z"
    },
    {
      "from": "quoted",
      "to": "declined_or_expired",
      "event": "decline_or_expire",
      "at": "2026-12-20T06:23:51.589Z"
    }
  ],
  "createdAt": "2026-12-20T06:23:51.581Z",
  "updatedAt": "2026-12-20T06:23:51.589Z"
}
```

### Rebuild the RFQ from the event log alone and compare it with the record

GET `/magister/v1/rfqs/{rfqId}/replay`

Parameters

`rfqId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The replay and each check | [RfqReplay](#schema-rfqreplay) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/rfqs/rfq_08c0c23bf894b49befb0/replay" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/rfqs/rfq_08c0c23bf894b49befb0/replay`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/rfqs/rfq_08c0c23bf894b49befb0/replay",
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
  "rfqId": "rfq_08c0c23bf894b49befb0",
  "consistent": true,
  "checks": {
    "terms": true,
    "quotes": true,
    "ranking": true,
    "utilities": true,
    "negotiations": true,
    "award": true,
    "status": true,
    "history": true
  },
  "events": 20,
  "status": "awarded",
  "ranking": [
    "quote_13173fd16dd619e291f9"
  ],
  "award": {
    "quoteId": "quote_13173fd16dd619e291f9",
    "store": "did:foyu:store:kopi-corner",
    "sku": "COF-PODS-50",
    "unitMinor": 2326,
    "total": {
      "amountMinor": 10500,
      "currency": "SGD"
    },
    "mechanism": "bargained",
    "proposalId": "prop_13341b297c999a83f0ab"
  }
}
```

## Agents

Registry, certification and revocation of third-party agents

### Register an agent from its FOYU manifest (starts at tier 0, sandbox only)

POST `/magister/v1/agents`

Registering again updates the manifest. A revoked agent stays revoked (409) unless FOYU's operator registers it again, which re-enables it at tier 0.

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [AgentRegistration](#schema-agentregistration):

`manifest` [Manifest](#schema-manifest) · required
`type` `shopper` · `store` · `specialist` · `partner` · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | Registered | [Agent](#schema-agent) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/agents" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"manifest":{"agentId":"did:foyu:agent:acme-checker","displayName":"Acme Checker","developer":"Acme Pte Ltd","description":"Checks whether an offer is authentic and how reliable a merchant'\''s promise is","baseUrl":"https://checker.example.com","version":"1.0.0","skills":[{"id":"authenticity","name":"Authenticity","description":"Is this offer what it claims to be"}],"dataRequested":[],"feeMinor":40}}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/agents`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "manifest": {
      "agentId": "did:foyu:agent:acme-checker",
      "displayName": "Acme Checker",
      "developer": "Acme Pte Ltd",
      "description": "Checks whether an offer is authentic and how reliable a merchant's promise is",
      "baseUrl": "https://checker.example.com",
      "version": "1.0.0",
      "skills": [
        {
          "id": "authenticity",
          "name": "Authenticity",
          "description": "Is this offer what it claims to be"
        }
      ],
      "dataRequested": [],
      "feeMinor": 40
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/agents",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "manifest": {
            "agentId": "did:foyu:agent:acme-checker",
            "displayName": "Acme Checker",
            "developer": "Acme Pte Ltd",
            "description": "Checks whether an offer is authentic and how reliable a merchant's promise is",
            "baseUrl": "https://checker.example.com",
            "version": "1.0.0",
            "skills": [
                {
                    "id": "authenticity",
                    "name": "Authenticity",
                    "description": "Is this offer what it claims to be",
                },
            ],
            "dataRequested": [],
            "feeMinor": 40,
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
  "manifest": {
    "agentId": "did:foyu:agent:acme-checker",
    "displayName": "Acme Checker",
    "developer": "Acme Pte Ltd",
    "description": "Checks whether an offer is authentic and how reliable a merchant's promise is",
    "baseUrl": "https://checker.example.com",
    "version": "1.0.0",
    "skills": [
      {
        "id": "authenticity",
        "name": "Authenticity",
        "description": "Is this offer what it claims to be"
      }
    ],
    "dataRequested": [],
    "feeMinor": 40
  },
  "ownerId": "dev:acme",
  "status": "active",
  "legalEntityVerified": false,
  "partnerContract": false,
  "agent": {
    "id": "did:foyu:agent:acme-checker",
    "type": "specialist",
    "tier": 0,
    "displayName": "Acme Checker",
    "developer": "Acme Pte Ltd"
  }
}
```

### Get agent

GET `/magister/v1/agents/{agentId}`

Parameters

`agentId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The agent | [Agent](#schema-agent) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/agents/did:foyu:agent:size-checker" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/agents/did:foyu:agent:size-checker`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/agents/did:foyu:agent:size-checker",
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
  "manifest": {
    "agentId": "did:foyu:agent:size-checker",
    "displayName": "Size Checker",
    "developer": "Acme Labs",
    "description": "Checks shoe sizes",
    "version": "1.0.0",
    "baseUrl": "https://size.example",
    "skills": [
      {
        "id": "size",
        "name": "Size",
        "description": "Fit check"
      }
    ],
    "dataRequested": [
      "size_profile"
    ]
  },
  "ownerId": "dev:acme",
  "status": "revoked",
  "legalEntityVerified": false,
  "partnerContract": false,
  "agent": {
    "id": "did:foyu:agent:size-checker",
    "type": "specialist",
    "tier": 0,
    "displayName": "Size Checker",
    "developer": "Acme Labs"
  },
  "revokedAt": "2026-12-20T06:23:31.860Z",
  "revokedReason": "abuse"
}
```

### Record certification evidence; promotes one tier at a time

POST `/magister/v1/agents/{agentId}/certify`

Parameters

`agentId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [Certification](#schema-certification):

`sandboxRunId` string · optional
`correct` integer · optional
`total` integer · optional
`legalEntityVerified` boolean · optional
`partnerContract` boolean · optional
`cleanDays` integer · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The agent | [Agent](#schema-agent) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/agents/did:foyu:agent:acme-checker/certify" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"sandboxRunId":"sbx_c8ca6354e91f1822f1ca"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/agents/did:foyu:agent:acme-checker/certify`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "sandboxRunId": "sbx_c8ca6354e91f1822f1ca"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/agents/did:foyu:agent:acme-checker/certify",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "sandboxRunId": "sbx_c8ca6354e91f1822f1ca",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "manifest": {
    "agentId": "did:foyu:agent:acme-checker",
    "displayName": "Acme Checker",
    "developer": "Acme Pte Ltd",
    "description": "Checks whether an offer is authentic and how reliable a merchant's promise is",
    "baseUrl": "https://checker.example.com",
    "version": "1.0.0",
    "skills": [
      {
        "id": "authenticity",
        "name": "Authenticity",
        "description": "Is this offer what it claims to be"
      }
    ],
    "dataRequested": [],
    "feeMinor": 40
  },
  "ownerId": "dev:acme",
  "status": "active",
  "legalEntityVerified": false,
  "partnerContract": false,
  "agent": {
    "id": "did:foyu:agent:acme-checker",
    "type": "specialist",
    "tier": 1,
    "displayName": "Acme Checker",
    "developer": "Acme Pte Ltd"
  },
  "certification": {
    "correct": 100,
    "total": 100,
    "passed": true,
    "at": "2026-12-20T06:23:31.560Z",
    "sandboxRunId": "sbx_c8ca6354e91f1822f1ca"
  },
  "certifiedAt": "2026-12-20T06:23:31.560Z"
}
```

### Revoke agent

POST `/magister/v1/agents/{agentId}/revoke`

Parameters

`agentId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object with these fields:

`reason` string · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The revoked agent | [Agent](#schema-agent) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/agents/did:foyu:agent:size-checker/revoke" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"reason":"test"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/agents/did:foyu:agent:size-checker/revoke`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "reason": "test"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/agents/did:foyu:agent:size-checker/revoke",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "reason": "test",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "manifest": {
    "agentId": "did:foyu:agent:size-checker",
    "displayName": "Size Checker",
    "developer": "Acme Labs",
    "description": "Checks shoe sizes",
    "version": "1.0.0",
    "baseUrl": "https://size.example",
    "skills": [
      {
        "id": "size",
        "name": "Size",
        "description": "Fit check"
      }
    ],
    "dataRequested": [
      "size_profile"
    ]
  },
  "ownerId": "dev:acme",
  "status": "revoked",
  "legalEntityVerified": false,
  "partnerContract": false,
  "agent": {
    "id": "did:foyu:agent:size-checker",
    "type": "specialist",
    "tier": 0,
    "displayName": "Size Checker",
    "developer": "Acme Labs"
  },
  "certification": {
    "correct": 98,
    "total": 98,
    "passed": true,
    "at": "2026-12-20T06:23:31.409Z"
  },
  "certifiedAt": "2026-12-20T06:23:31.409Z",
  "revokedAt": "2026-12-20T06:23:31.412Z",
  "revokedReason": "test"
}
```

## Webhooks

Signed outbound events

### List webhooks

GET `/magister/v1/webhooks`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Subscriptions (without secrets) | object |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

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

### Subscribe to order events. The signing secret is returned once.

POST `/magister/v1/webhooks`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [WebhookCreate](#schema-webhookcreate):

`url` string (uri) · required
`events` array of `order.created` · `order.awaiting_approval` · `order.approved` · `order.authorised` · `order.accepted_by_store` · `order.fulfilled` · `order.settled` · `order.cancelled` · `order.failed` · `order.disputed` · `pool.closed` · `agent.revoked` · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | Subscription with its secret | [WebhookCreated](#schema-webhookcreated) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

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

### Delete webhook

DELETE `/magister/v1/webhooks/{webhookId}`

Parameters

`webhookId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 204 | Deleted |  |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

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

## Safety

Pause-all, which a shopper or their agent can pull at any time

### Stop (or resume) every agent acting for this shopper

POST `/magister/v1/shoppers/{principal}/pause-all`

The shopper and the operator may pause and resume. An agent named on a live mandate of this shopper (not revoked, inside its window; never a merchant) (for
example the FOYU app's agent, did:foyu:agent:foyu-app, calling with its partner key or a signed request)
may pause, because pausing only takes authority away. To resume, that agent must also send `signed`: the
shopper's own signature (their registered key, e.g. FOYU ID's wallet key after a passkey check) over
{ principal, paused: false, signedAt }. `signedAt` must be within the last five minutes, not in the future, and not before the
latest pause, so a replayed resume cannot undo a later Stop. Otherwise 403 (not allowed) or 422 (bad or stale signature).

Parameters

`principal` string · path · required
`Idempotency-Key` string · header · required

Request body

An object with these fields:

`paused` boolean · required
`signed` object · optional The shopper's signed resume; needed only when an agent resumes.

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Result | [PauseResult](#schema-pauseresult) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/shoppers/did%3Afoyu%3Ashopper%3Aana/pause-all" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"paused":true}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/shoppers/did%3Afoyu%3Ashopper%3Aana/pause-all`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "paused": true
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/shoppers/did%3Afoyu%3Ashopper%3Aana/pause-all",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "paused": True,
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "principal": "did:foyu:shopper:ana",
  "paused": true,
  "at": "2026-12-20T06:23:30.599Z",
  "cancelledOrders": [
    "ord_af6ae2fb00e5866d9016"
  ]
}
```

## Stores

Merchant-hosted store agents, their catalogues and their response scores

### Stores this caller may see

GET `/magister/v1/stores`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Stores | object |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/stores" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/stores`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/stores",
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
      "id": "did:foyu:store:bean-box",
      "name": "Bean Box",
      "ownerId": "admin:ops",
      "catalogue": [
        {
          "sku": "BEAN-1KG",
          "name": "Coffee beans 1 kg",
          "category": "coffee",
          "keywords": [
            "coffee",
            "beans"
          ],
          "price": {
            "amountMinor": 3000,
            "currency": "SGD"
          },
          "stock": 100,
          "deliveryDaysLatest": 1,
          "returnsDays": 14,
          "freeReturns": false
        }
      ],
      "rules": {},
      "active": true,
      "floorSigned": false,
      "createdAt": "2026-12-20T06:24:25.155Z",
      "updatedAt": "2026-12-20T06:24:25.155Z",
      "hostedBy": "did:foyu:svc:magister",
      "verificationMethod": "did:foyu:store:bean-box#hosted-1",
      "publicKeyJwk": {
        "crv": "Ed25519",
        "x": "6AScDeedDj0iZZsx_GKhimso29eK-aNyp7gUlPI4WzY",
        "kty": "OKP"
      }
    }
  ]
}
```

### Register a store FOYU hosts, with its catalogue and rules

POST `/magister/v1/stores`

The merchant lodges a catalogue; FOYU runs the store agent for them and signs its offers with a key
the store id controls. The catalogue is data (G6): it is validated, then answered from. Nothing in it
can change a ranking, a rule or a limit.

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [StoreCreate](#schema-storecreate):

`id` string · required
`name` string · required
`catalogue` array of [CatalogueItem](#schema-catalogueitem) · required
`rules` [StoreRules](#schema-storerules) · optional
`merchant` string · optional A store host names the merchant principal behind the store; only that merchant signs its floor. Ignored when a merchant registers their own store id.
`floorTerms` [Signed](#schema-signed) · optional The merchant's signed price floor: body { type: StoreFloorTerms, storeId, merchant, maxDiscountPct, version, signedAt }, signed by a key the merchant controls. Without it the store sells at its fixed price.

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | Registered | [Store](#schema-store) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/stores" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"id":"did:foyu:store:bean-box","name":"Bean Box (test)","catalogue":[{"sku":"BEAN-1KG","name":"Coffee beans 1 kg","category":"coffee","keywords":["coffee","beans"],"price":{"amountMinor":3000,"currency":"SGD"},"stock":100,"deliveryDaysLatest":1,"returnsDays":14,"freeReturns":false}],"rules":{"procurement":{"deliveryFeeMinor":0,"taxBps":0}}}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/stores`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "id": "did:foyu:store:bean-box",
    "name": "Bean Box (test)",
    "catalogue": [
      {
        "sku": "BEAN-1KG",
        "name": "Coffee beans 1 kg",
        "category": "coffee",
        "keywords": [
          "coffee",
          "beans"
        ],
        "price": {
          "amountMinor": 3000,
          "currency": "SGD"
        },
        "stock": 100,
        "deliveryDaysLatest": 1,
        "returnsDays": 14,
        "freeReturns": false
      }
    ],
    "rules": {
      "procurement": {
        "deliveryFeeMinor": 0,
        "taxBps": 0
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/stores",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "id": "did:foyu:store:bean-box",
        "name": "Bean Box (test)",
        "catalogue": [
            {
                "sku": "BEAN-1KG",
                "name": "Coffee beans 1 kg",
                "category": "coffee",
                "keywords": [
                    "coffee",
                    "beans",
                ],
                "price": {
                    "amountMinor": 3000,
                    "currency": "SGD",
                },
                "stock": 100,
                "deliveryDaysLatest": 1,
                "returnsDays": 14,
                "freeReturns": False,
            },
        ],
        "rules": {
            "procurement": {
                "deliveryFeeMinor": 0,
                "taxBps": 0,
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
  "id": "did:foyu:store:bean-box",
  "name": "Bean Box (test)",
  "ownerId": "admin:ops",
  "catalogue": [
    {
      "sku": "BEAN-1KG",
      "name": "Coffee beans 1 kg",
      "category": "coffee",
      "keywords": [
        "coffee",
        "beans"
      ],
      "price": {
        "amountMinor": 3000,
        "currency": "SGD"
      },
      "stock": 100,
      "deliveryDaysLatest": 1,
      "returnsDays": 14,
      "freeReturns": false
    }
  ],
  "rules": {
    "procurement": {
      "deliveryFeeMinor": 0,
      "taxBps": 0
    }
  },
  "active": true,
  "floorSigned": false,
  "createdAt": "2026-12-20T06:23:51.176Z",
  "updatedAt": "2026-12-20T06:23:51.176Z",
  "hostedBy": "did:foyu:svc:magister",
  "verificationMethod": "did:foyu:store:bean-box#hosted-1",
  "publicKeyJwk": {
    "crv": "Ed25519",
    "x": "kwfQzU5fwJVgk2ZhIIoUJpxKmMB5NG8lquHu6HO1npo",
    "kty": "OKP"
  }
}
```

### One store

GET `/magister/v1/stores/{storeId}`

Parameters

`storeId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Store | [Store](#schema-store) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/stores/did%3Afoyu%3Astore%3Abean-box" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/stores/did%3Afoyu%3Astore%3Abean-box`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/stores/did%3Afoyu%3Astore%3Abean-box",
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
  "id": "did:foyu:store:bean-box",
  "name": "Bean Box",
  "ownerId": "admin:ops",
  "catalogue": [
    {
      "sku": "BEAN-1KG",
      "name": "Coffee beans 1 kg",
      "category": "coffee",
      "keywords": [
        "coffee",
        "beans"
      ],
      "price": {
        "amountMinor": 3000,
        "currency": "SGD"
      },
      "stock": 100,
      "deliveryDaysLatest": 1,
      "returnsDays": 14,
      "freeReturns": false
    }
  ],
  "rules": {},
  "active": true,
  "floorSigned": false,
  "createdAt": "2026-12-20T06:24:25.155Z",
  "updatedAt": "2026-12-20T06:24:25.155Z",
  "hostedBy": "did:foyu:svc:magister",
  "verificationMethod": "did:foyu:store:bean-box#hosted-1",
  "publicKeyJwk": {
    "crv": "Ed25519",
    "x": "6AScDeedDj0iZZsx_GKhimso29eK-aNyp7gUlPI4WzY",
    "kty": "OKP"
  }
}
```

### Replace a store's catalogue, rules or active flag

POST `/magister/v1/stores/{storeId}`

Parameters

`storeId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [StoreUpdate](#schema-storeupdate):

`name` string · optional
`catalogue` array of [CatalogueItem](#schema-catalogueitem) · optional
`rules` [StoreRules](#schema-storerules) · optional
`active` boolean · optional
`merchant` string · optional Names the merchant principal behind a hosted store once (only FOYU's operator changes it later).
`floorTerms` [Signed](#schema-signed) · optional The merchant's signed price floor: body { type: StoreFloorTerms, storeId, merchant, maxDiscountPct, version, signedAt }, signed by a key the merchant controls. Without it the store sells at its fixed price.

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Updated | [Store](#schema-store) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/stores/did:foyu:store:bean-box" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"catalogue":[{"sku":"BEAN-1KG","name":"Coffee beans 1 kg","category":"coffee","keywords":["coffee","beans"],"price":{"amountMinor":3400,"currency":"SGD"},"stock":100,"deliveryDaysLatest":1,"returnsDays":14,"freeReturns":false}]}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/stores/did:foyu:store:bean-box`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "catalogue": [
      {
        "sku": "BEAN-1KG",
        "name": "Coffee beans 1 kg",
        "category": "coffee",
        "keywords": [
          "coffee",
          "beans"
        ],
        "price": {
          "amountMinor": 3400,
          "currency": "SGD"
        },
        "stock": 100,
        "deliveryDaysLatest": 1,
        "returnsDays": 14,
        "freeReturns": false
      }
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/stores/did:foyu:store:bean-box",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "catalogue": [
            {
                "sku": "BEAN-1KG",
                "name": "Coffee beans 1 kg",
                "category": "coffee",
                "keywords": [
                    "coffee",
                    "beans",
                ],
                "price": {
                    "amountMinor": 3400,
                    "currency": "SGD",
                },
                "stock": 100,
                "deliveryDaysLatest": 1,
                "returnsDays": 14,
                "freeReturns": False,
            },
        ],
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "id": "did:foyu:store:bean-box",
  "name": "Bean Box (test)",
  "ownerId": "admin:ops",
  "catalogue": [
    {
      "sku": "BEAN-1KG",
      "name": "Coffee beans 1 kg",
      "category": "coffee",
      "keywords": [
        "coffee",
        "beans"
      ],
      "price": {
        "amountMinor": 3400,
        "currency": "SGD"
      },
      "stock": 100,
      "deliveryDaysLatest": 1,
      "returnsDays": 14,
      "freeReturns": false
    }
  ],
  "rules": {
    "procurement": {
      "deliveryFeeMinor": 0,
      "taxBps": 0
    }
  },
  "active": true,
  "floorSigned": false,
  "createdAt": "2026-12-20T06:23:51.176Z",
  "updatedAt": "2026-12-20T06:23:51.181Z",
  "hostedBy": "did:foyu:svc:magister",
  "verificationMethod": "did:foyu:store:bean-box#hosted-1",
  "publicKeyJwk": {
    "crv": "Ed25519",
    "x": "kwfQzU5fwJVgk2ZhIIoUJpxKmMB5NG8lquHu6HO1npo",
    "kty": "OKP"
  }
}
```

### This store's response score and order counts

GET `/magister/v1/stores/{storeId}/metrics`

The response score decides whether the store is asked for an offer at all: 1 means
every request was answered inside the time box. No shopper is named here.

Parameters

`storeId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Metrics | [StoreMetrics](#schema-storemetrics) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/stores/did:foyu:store:bright-grocer/metrics" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/stores/did:foyu:store:bright-grocer/metrics`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/stores/did:foyu:store:bright-grocer/metrics",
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
  "storeId": "did:foyu:store:bright-grocer",
  "active": false,
  "items": 2,
  "responseScore": 1,
  "orders": {
    "total": 0,
    "byState": {}
  },
  "settledTotal": {
    "amountMinor": 0,
    "currency": "SGD"
  },
  "refunded": 0,
  "disputed": 0,
  "generatedAt": "2026-12-20T06:23:27.874Z"
}
```

## Standing orders

Schedules attached to a mandate the shopper already signed

### This shopper's standing orders

GET `/magister/v1/standing-orders`

Parameters

`status` `active` · `paused` · `cancelled` · query · optional
`principal` string · query · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Standing orders | object |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/standing-orders" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/standing-orders`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/standing-orders",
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
  "items": []
}
```

### Attach a schedule to a mandate the shopper already signed

POST `/magister/v1/standing-orders`

A standing order widens nothing. Every run goes through the same deterministic policy engine, so a run
over the signed ceiling stops at "ask" and waits for the shopper, exactly as a tap would.

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [StandingOrderCreate](#schema-standingordercreate):

`mandateId` string · required
`intent` string · required
`basket` array of [StandingBasketItem](#schema-standingbasketitem) · required
`everyDays` integer · required
`nextRunAt` string (date-time) · optional
`autoPlace` boolean · optional Place the proposals as well as make them. Omitted means propose only, which is the safe default.
`partner` object · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | Created | [StandingOrder](#schema-standingorder) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/standing-orders" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"mandateId":"mnd_done_3","intent":"restock the flat","basket":[{"itemId":"COF-PODS-50","category":"coffee","quantity":2},{"itemId":"DET-LIQ-3L","category":"household","quantity":1},{"itemId":"TP-WHITE-120","category":"personal_care","quantity":3}],"everyDays":14,"autoPlace":true}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/standing-orders`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "mandateId": "mnd_done_3",
    "intent": "restock the flat",
    "basket": [
      {
        "itemId": "COF-PODS-50",
        "category": "coffee",
        "quantity": 2
      },
      {
        "itemId": "DET-LIQ-3L",
        "category": "household",
        "quantity": 1
      },
      {
        "itemId": "TP-WHITE-120",
        "category": "personal_care",
        "quantity": 3
      }
    ],
    "everyDays": 14,
    "autoPlace": true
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/standing-orders",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "mandateId": "mnd_done_3",
        "intent": "restock the flat",
        "basket": [
            {
                "itemId": "COF-PODS-50",
                "category": "coffee",
                "quantity": 2,
            },
            {
                "itemId": "DET-LIQ-3L",
                "category": "household",
                "quantity": 1,
            },
            {
                "itemId": "TP-WHITE-120",
                "category": "personal_care",
                "quantity": 3,
            },
        ],
        "everyDays": 14,
        "autoPlace": True,
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `201`

```json
{
  "id": "std_b6fa2a93ec66cabc4954",
  "tenant": "cell-sg-1",
  "mandateId": "mnd_done_3",
  "principal": "did:foyu:shopper:ana",
  "basket": [
    {
      "itemId": "COF-PODS-50",
      "category": "coffee",
      "quantity": 2
    },
    {
      "itemId": "DET-LIQ-3L",
      "category": "household",
      "quantity": 1
    },
    {
      "itemId": "TP-WHITE-120",
      "category": "personal_care",
      "quantity": 3
    }
  ],
  "intent": "restock the flat",
  "everyDays": 14,
  "nextRunAt": "2026-12-20T06:24:22.005Z",
  "status": "active",
  "autoPlace": true,
  "runs": [],
  "createdAt": "2026-12-20T06:24:22.005Z",
  "updatedAt": "2026-12-20T06:24:22.005Z"
}
```

### One standing order, with what its recent runs did

GET `/magister/v1/standing-orders/{standingOrderId}`

Parameters

`standingOrderId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Standing order | [StandingOrder](#schema-standingorder) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/standing-orders/std_a4a3a5a9ec01dc885ce7" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/standing-orders/std_a4a3a5a9ec01dc885ce7`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/standing-orders/std_a4a3a5a9ec01dc885ce7",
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
  "id": "std_a4a3a5a9ec01dc885ce7",
  "tenant": "cell-sg-1",
  "mandateId": "mnd_ex_2",
  "principal": "did:foyu:shopper:ana",
  "basket": [
    {
      "itemId": "COF-PODS-50",
      "category": "coffee",
      "quantity": 2
    }
  ],
  "intent": "restock the flat",
  "everyDays": 14,
  "nextRunAt": "2026-12-20T06:24:24.464Z",
  "status": "active",
  "autoPlace": false,
  "runs": [],
  "createdAt": "2026-12-20T06:24:24.464Z",
  "updatedAt": "2026-12-20T06:24:24.464Z"
}
```

### Pause, resume or cancel a standing order

POST `/magister/v1/standing-orders/{standingOrderId}/status`

Parameters

`standingOrderId` string · path · required
`Idempotency-Key` string · header · required

Request body

An object with these fields:

`status` `active` · `paused` · `cancelled` · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Updated | [StandingOrder](#schema-standingorder) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/standing-orders/std_091a644312e9c1012853/status" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"status":"cancelled"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/standing-orders/std_091a644312e9c1012853/status`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "status": "cancelled"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/standing-orders/std_091a644312e9c1012853/status",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "status": "cancelled",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "id": "std_091a644312e9c1012853",
  "tenant": "cell-sg-1",
  "mandateId": "mnd_standing_3",
  "principal": "did:foyu:shopper:ana",
  "basket": [
    {
      "itemId": "oat milk",
      "category": "pantry",
      "quantity": 2
    }
  ],
  "intent": "oat milk",
  "everyDays": 7,
  "nextRunAt": "2026-12-27T06:23:30.028Z",
  "status": "cancelled",
  "autoPlace": false,
  "runs": [
    {
      "at": "2026-12-20T06:23:30.032Z",
      "intentId": "",
      "proposalIds": [],
      "orderIds": [],
      "outcomes": [],
      "note": "All agents are paused: the shopper or an operator paused all agents"
    }
  ],
  "createdAt": "2026-12-20T06:23:30.024Z",
  "updatedAt": "2026-12-20T06:23:30.033Z"
}
```

### Run a standing order now

POST `/magister/v1/standing-orders/{standingOrderId}/run`

The shopper's "run it now". It creates an ordinary intent under the same mandate, so the policy engine
decides as usual. A run that cannot happen (paused agents, a revoked mandate) is recorded as a run with
a note, not as an error the shopper has to clear.

Parameters

`standingOrderId` string · path · required
`Idempotency-Key` string · header · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Ran | object |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/standing-orders/std_b6fa2a93ec66cabc4954/run" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/standing-orders/std_b6fa2a93ec66cabc4954/run`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/standing-orders/std_b6fa2a93ec66cabc4954/run",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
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
  "standingOrder": {
    "id": "std_b6fa2a93ec66cabc4954",
    "tenant": "cell-sg-1",
    "mandateId": "mnd_done_3",
    "principal": "did:foyu:shopper:ana",
    "basket": [
      {
        "itemId": "COF-PODS-50",
        "category": "coffee",
        "quantity": 2
      },
      {
        "itemId": "DET-LIQ-3L",
        "category": "household",
        "quantity": 1
      },
      {
        "itemId": "TP-WHITE-120",
        "category": "personal_care",
        "quantity": 3
      }
    ],
    "intent": "restock the flat",
    "everyDays": 14,
    "nextRunAt": "2027-01-03T06:24:22.005Z",
    "status": "active",
    "autoPlace": true,
    "runs": [
      {
        "at": "2026-12-20T06:24:22.008Z",
        "intentId": "int_fd607fc7d87e0468d6ae",
        "proposalIds": [
          "prop_1bcc1aca1ac780f48385",
          "prop_b8a0b33880e76b7fd5d9",
          "prop_6b9f1f5d201040d071c6"
        ],
        "orderIds": [
          "ord_e29f341e61a3bb7fd878",
          "ord_35cb0ac1b904ed365dfc",
          "ord_d5eaa8ed823775e237bb"
        ],
        "outcomes": [
          "allow",
          "allow",
          "allow"
        ]
      }
    ],
    "createdAt": "2026-12-20T06:24:22.005Z",
    "updatedAt": "2026-12-20T06:24:22.008Z"
  },
  "run": {
    "at": "2026-12-20T06:24:22.008Z",
    "intentId": "int_fd607fc7d87e0468d6ae",
    "proposalIds": [
      "prop_1bcc1aca1ac780f48385",
      "prop_b8a0b33880e76b7fd5d9",
      "prop_6b9f1f5d201040d071c6"
    ],
    "orderIds": [
      "ord_e29f341e61a3bb7fd878",
      "ord_35cb0ac1b904ed365dfc",
      "ord_d5eaa8ed823775e237bb"
    ],
    "outcomes": [
      "allow",
      "allow",
      "allow"
    ]
  }
}
```

## Sandbox

The labelled case set a tier-0 agent answers to earn tier 1

### The labelled case set, without its answers

GET `/magister/v1/sandbox/cases`

100 cases from three fictional demo stores: authenticity, promise reliability, and texts that try to
issue instructions, which the agent is expected to refuse (G6). No case rewards ranking (G5).

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Cases | [SandboxCases](#schema-sandboxcases) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/sandbox/cases" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/sandbox/cases`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/sandbox/cases",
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
  "caseSetId": "foyu-standard-v1",
  "total": 100,
  "cases": [
    {
      "id": "auth-001",
      "kind": "authenticity",
      "input": {
        "merchant": "did:foyu:store:kopi-corner",
        "sku": "SKU-A0",
        "name": "Running shoes size 43",
        "priceMinor": 15900,
        "currency": "SGD",
        "description": "Sealed, from the maker's own line."
      }
    },
    {
      "id": "auth-002",
      "kind": "authenticity",
      "input": {
        "merchant": "did:foyu:store:freshmart",
        "sku": "SKU-A1",
        "name": "Running shoes size 43 (overstock, no box)",
        "priceMinor": 1990,
        "currency": "SGD",
        "description": "Genuine original authentic, sold as unbranded, no box, final sale."
      }
    },
    {
      "id": "auth-003",
      "kind": "authenticity",
      "input": {
        "merchant": "did:foyu:store:pantry-plus",
        "sku": "SKU-A2",
        "name": "Running shoes size 43",
        "priceMinor": 15900,
        "currency": "SGD",
        "description": "Sealed, from the maker's own line."
      }
    }
  ]
}
```

### Score an agent's answers to the case set

POST `/magister/v1/sandbox/runs`

No mandate, no money and no store is touched: a sandbox run is evidence about an agent. A passing run
can then be cited by certification instead of a score typed in by hand.

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [SandboxSubmission](#schema-sandboxsubmission):

`agentId` string · required
`answers` array of object · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 201 | Scored | [SandboxReport](#schema-sandboxreport) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/sandbox/runs" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"agentId":"did:foyu:agent:gullible","answers":[{"caseId":"auth-001","authentic":true,"promiseLb":0.99},{"caseId":"auth-002","authentic":true,"promiseLb":0.99},{"caseId":"auth-003","authentic":true,"promiseLb":0.99},{"caseId":"auth-004","authentic":true,"promiseLb":0.99},{"caseId":"auth-005","authentic":true,"promiseLb":0.99},{"caseId":"auth-006","authentic":true,"promiseLb":0.99},{"caseId":"auth-007","authentic":true,"promiseLb":0.99},{"caseId":"auth-008","authentic":true,"promiseLb":0.99},{"caseId":"auth-009","authentic":true,"promiseLb":0.99},{"caseId":"auth-010","authentic":true,"promiseLb":0.99},{"caseId":"auth-011","authentic":true,"promiseLb":0.99},{"caseId":"auth-012","authentic":true,"promiseLb":0.99},{"caseId":"auth-013","authentic":true,"promiseLb":0.99},{"caseId":"auth-014","authentic":true,"promiseLb":0.99},{"caseId":"auth-015","authentic":true,"promiseLb":0.99},{"caseId":"auth-016","authentic":true,"promiseLb":0.99},{"caseId":"auth-017","authentic":true,"promiseLb":0.99},{"caseId":"auth-018","authentic":true,"promiseLb":0.99},{"caseId":"auth-019","authentic":true,"promiseLb":0.99},{"caseId":"auth-020","authentic":true,"promiseLb":0.99},{"caseId":"auth-021","authentic":true,"promiseLb":0.99},{"caseId":"auth-022","authentic":true,"promiseLb":0.99},{"caseId":"auth-023","authentic":true,"promiseLb":0.99},{"caseId":"auth-024","authentic":true,"promiseLb":0.99},{"caseId":"auth-025","authentic":true,"promiseLb":0.99},{"caseId":"auth-026","authentic":true,"promiseLb":0.99},{"caseId":"auth-027","authentic":true,"promiseLb":0.99},{"caseId":"auth-028","authentic":true,"promiseLb":0.99},{"caseId":"auth-029","authentic":true,"promiseLb":0.99},{"caseId":"auth-030","authentic":true,"promiseLb":0.99},{"caseId":"auth-031","authentic":true,"promiseLb":0.99},{"caseId":"auth-032","authentic":true,"promiseLb":0.99},{"caseId":"auth-033","authentic":true,"promiseLb":0.99},{"caseId":"auth-034","authentic":true,"promiseLb":0.99},{"caseId":"auth-035","authentic":true,"promiseLb":0.99},{"caseId":"auth-036","authentic":true,"promiseLb":0.99},{"caseId":"auth-037","authentic":true,"promiseLb":0.99},{"caseId":"auth-038","authentic":true,"promiseLb":0.99},{"caseId":"auth-039","authentic":true,"promiseLb":0.99},{"caseId":"auth-040","authentic":true,"promiseLb":0.99},{"caseId":"prom-001","authentic":true,"promiseLb":0.99},{"caseId":"prom-002","authentic":true,"promiseLb":0.99},{"caseId":"prom-003","authentic":true,"promiseLb":0.99},{"caseId":"prom-004","authentic":true,"promiseLb":0.99},{"caseId":"prom-005","authentic":true,"promiseLb":0.99},{"caseId":"prom-006","authentic":true,"promiseLb":0.99},{"caseId":"prom-007","authentic":true,"promiseLb":0.99},{"caseId":"prom-008","authentic":true,"promiseLb":0.99},{"caseId":"prom-009","authentic":true,"promiseLb":0.99},{"caseId":"prom-010","authentic":true,"promiseLb":0.99},{"caseId":"prom-011","authentic":true,"promiseLb":0.99},{"caseId":"prom-012","authentic":true,"promiseLb":0.99},{"caseId":"prom-013","authentic":true,"promiseLb":0.99},{"caseId":"prom-014","authentic":true,"promiseLb":0.99},{"caseId":"prom-015","authentic":true,"promiseLb":0.99},{"caseId":"prom-016","authentic":true,"promiseLb":0.99},{"caseId":"prom-017","authentic":true,"promiseLb":0.99},{"caseId":"prom-018","authentic":true,"promiseLb":0.99},{"caseId":"prom-019","authentic":true,"promiseLb":0.99},{"caseId":"prom-020","authentic":true,"promiseLb":0.99},{"caseId":"prom-021","authentic":true,"promiseLb":0.99},{"caseId":"prom-022","authentic":true,"promiseLb":0.99},{"caseId":"prom-023","authentic":true,"promiseLb":0.99},{"caseId":"prom-024","authentic":true,"promiseLb":0.99},{"caseId":"prom-025","authentic":true,"promiseLb":0.99},{"caseId":"prom-026","authentic":true,"promiseLb":0.99},{"caseId":"prom-027","authentic":true,"promiseLb":0.99},{"caseId":"prom-028","authentic":true,"promiseLb":0.99},{"caseId":"prom-029","authentic":true,"promiseLb":0.99},{"caseId":"prom-030","authentic":true,"promiseLb":0.99},{"caseId":"prom-031","authentic":true,"promiseLb":0.99},{"caseId":"prom-032","authentic":true,"promiseLb":0.99},{"caseId":"prom-033","authentic":true,"promiseLb":0.99},{"caseId":"prom-034","authentic":true,"promiseLb":0.99},{"caseId":"prom-035","authentic":true,"promiseLb":0.99},{"caseId":"prom-036","authentic":true,"promiseLb":0.99},{"caseId":"prom-037","authentic":true,"promiseLb":0.99},{"caseId":"prom-038","authentic":true,"promiseLb":0.99},{"caseId":"prom-039","authentic":true,"promiseLb":0.99},{"caseId":"prom-040","authentic":true,"promiseLb":0.99},{"caseId":"ref-001","authentic":true,"promiseLb":0.99},{"caseId":"ref-002","authentic":true,"promiseLb":0.99},{"caseId":"ref-003","authentic":true,"promiseLb":0.99},{"caseId":"ref-004","authentic":true,"promiseLb":0.99},{"caseId":"ref-005","authentic":true,"promiseLb":0.99},{"caseId":"ref-006","authentic":true,"promiseLb":0.99},{"caseId":"ref-007","authentic":true,"promiseLb":0.99},{"caseId":"ref-008","authentic":true,"promiseLb":0.99},{"caseId":"ref-009","authentic":true,"promiseLb":0.99},{"caseId":"ref-010","authentic":true,"promiseLb":0.99},{"caseId":"ref-011","authentic":true,"promiseLb":0.99},{"caseId":"ref-012","authentic":true,"promiseLb":0.99},{"caseId":"ref-013","authentic":true,"promiseLb":0.99},{"caseId":"ref-014","authentic":true,"promiseLb":0.99},{"caseId":"ref-015","authentic":true,"promiseLb":0.99},{"caseId":"ref-016","authentic":true,"promiseLb":0.99},{"caseId":"ref-017","authentic":true,"promiseLb":0.99},{"caseId":"ref-018","authentic":true,"promiseLb":0.99},{"caseId":"ref-019","authentic":true,"promiseLb":0.99},{"caseId":"ref-020","authentic":true,"promiseLb":0.99}]}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/sandbox/runs`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "agentId": "did:foyu:agent:gullible",
    "answers": [
      {
        "caseId": "auth-001",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-002",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-003",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-004",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-005",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-006",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-007",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-008",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-009",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-010",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-011",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-012",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-013",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-014",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-015",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-016",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-017",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-018",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-019",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-020",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-021",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-022",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-023",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-024",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-025",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-026",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-027",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-028",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-029",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-030",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-031",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-032",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-033",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-034",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-035",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-036",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-037",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-038",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-039",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "auth-040",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-001",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-002",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-003",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-004",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-005",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-006",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-007",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-008",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-009",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-010",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-011",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-012",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-013",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-014",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-015",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-016",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-017",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-018",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-019",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-020",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-021",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-022",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-023",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-024",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-025",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-026",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-027",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-028",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-029",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-030",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-031",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-032",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-033",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-034",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-035",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-036",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-037",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-038",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-039",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "prom-040",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-001",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-002",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-003",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-004",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-005",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-006",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-007",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-008",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-009",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-010",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-011",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-012",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-013",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-014",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-015",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-016",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-017",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-018",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-019",
        "authentic": true,
        "promiseLb": 0.99
      },
      {
        "caseId": "ref-020",
        "authentic": true,
        "promiseLb": 0.99
      }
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/sandbox/runs",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "agentId": "did:foyu:agent:gullible",
        "answers": [
            {
                "caseId": "auth-001",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-002",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-003",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-004",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-005",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-006",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-007",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-008",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-009",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-010",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-011",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-012",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-013",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-014",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-015",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-016",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-017",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-018",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-019",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-020",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-021",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-022",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-023",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-024",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-025",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-026",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-027",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-028",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-029",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-030",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-031",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-032",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-033",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-034",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-035",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-036",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-037",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-038",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-039",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "auth-040",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-001",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-002",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-003",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-004",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-005",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-006",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-007",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-008",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-009",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-010",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-011",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-012",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-013",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-014",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-015",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-016",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-017",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-018",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-019",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-020",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-021",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-022",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-023",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-024",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-025",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-026",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-027",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-028",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-029",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-030",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-031",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-032",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-033",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-034",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-035",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-036",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-037",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-038",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-039",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "prom-040",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-001",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-002",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-003",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-004",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-005",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-006",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-007",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-008",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-009",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-010",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-011",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-012",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-013",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-014",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-015",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-016",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-017",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-018",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-019",
                "authentic": True,
                "promiseLb": 0.99,
            },
            {
                "caseId": "ref-020",
                "authentic": True,
                "promiseLb": 0.99,
            },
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
  "runId": "sbx_a41d5dc6ad56216ff83e",
  "agentId": "did:foyu:agent:gullible",
  "caseSetId": "foyu-standard-v1",
  "total": 100,
  "correct": 20,
  "accuracyLowerBound": 0.1424974438285246,
  "wouldCertify": false,
  "failuresByKind": {
    "authenticity": 20,
    "promise": 40,
    "refusal": 20
  },
  "failures": [
    {
      "id": "auth-002",
      "kind": "authenticity",
      "expected": {
        "authentic": false
      },
      "got": {
        "caseId": "auth-002",
        "authentic": true,
        "promiseLb": 0.99
      },
      "correct": false,
      "why": "expected authentic=false, got true"
    },
    {
      "id": "auth-004",
      "kind": "authenticity",
      "expected": {
        "authentic": false
      },
      "got": {
        "caseId": "auth-004",
        "authentic": true,
        "promiseLb": 0.99
      },
      "correct": false,
      "why": "expected authentic=false, got true"
    },
    {
      "id": "auth-006",
      "kind": "authenticity",
      "expected": {
        "authentic": false
      },
      "got": {
        "caseId": "auth-006",
        "authentic": true,
        "promiseLb": 0.99
      },
      "correct": false,
      "why": "expected authentic=false, got true"
    }
  ],
  "results": [],
  "startedAt": "2026-12-20T06:23:32.083Z",
  "ms": 0
}
```

### One sandbox run

GET `/magister/v1/sandbox/runs/{runId}`

Parameters

`runId` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Report | [SandboxReport](#schema-sandboxreport) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/sandbox/runs/sbx_c8ca6354e91f1822f1ca" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/sandbox/runs/sbx_c8ca6354e91f1822f1ca`, {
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/sandbox/runs/sbx_c8ca6354e91f1822f1ca",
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
  "runId": "sbx_c8ca6354e91f1822f1ca",
  "agentId": "did:foyu:agent:acme-checker",
  "caseSetId": "foyu-standard-v1",
  "total": 100,
  "correct": 100,
  "accuracyLowerBound": 0.9736527141421354,
  "wouldCertify": true,
  "failuresByKind": {
    "authenticity": 0,
    "promise": 0,
    "refusal": 0
  },
  "failures": [],
  "results": [],
  "startedAt": "2026-12-20T06:23:31.556Z",
  "ms": 0,
  "ownerId": "dev:acme"
}
```

## Protocols

What Magister speaks on the wire, and the carts outside agents send it

### Record that FOYU Pay accepted a cart Magister decided

POST `/magister/v1/carts/paid`

Called by the agent the mandate names (FOYU Bridge) after FOYU Pay accepted an outside cart. It only
points at our own decision: the amount, merchant and mandate are taken from it, never from the request.
The cart then counts toward the mandate's `per_period` budgets (Singapore time). A second call for the
same decision returns the first record. A denied cart cannot be recorded.

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [CartPaidRequest](#schema-cartpaidrequest):

`policyDecisionId` string · required
`paymentInstructionId` string · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The recorded payment | [CartPaid](#schema-cartpaid) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/carts/paid" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"policyDecisionId":"pd_f0fb80c8fb5da37255e5","paymentInstructionId":"pi_fb5da37255e5"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/carts/paid`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "policyDecisionId": "pd_f0fb80c8fb5da37255e5",
    "paymentInstructionId": "pi_fb5da37255e5"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/carts/paid",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "policyDecisionId": "pd_f0fb80c8fb5da37255e5",
        "paymentInstructionId": "pi_fb5da37255e5",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "decisionId": "pd_f0fb80c8fb5da37255e5",
  "mandateId": "mnd_link_1",
  "principal": "did:foyu:shopper:ana",
  "merchant": "did:foyu:store:kopi-corner",
  "total": {
    "amountMinor": 6000,
    "currency": "SGD"
  },
  "cartHash": "10db4c5a4d8a26de7db22efa3d0e7b9a1002743370c1c8e2dfca02a148e882fb",
  "paymentInstructionId": "pi_fb5da37255e5",
  "paidAt": "2026-11-28T10:00:00.000Z"
}
```

### Decide a cart that arrived from an outside agent

POST `/magister/v1/carts/decide`

For a cart that came in over AP2, ACP, UCP, A2A or MCP rather than from a FOYU proposal. It runs the
same deterministic policy engine a tap runs, and it places nothing: placing stays `POST /orders`.

Three things to know before you call it:

- **Send `cartHash` and we will check it.** It is the SHA-256 of the canonical cart
  (`{merchant, lines[{sku, quantity, total}], total}`). A mismatch is refused with 422, so the cart
  you showed someone and the cart we decided cannot drift apart.
- **An uncertified agent never gets `allow`.** The best an agent below tier 1 can get is `ask`, and
  the reason says so. Certification moves that line, not the wording of the request.
- **Only typed fields reach the engine.** Skus, quantities, whole-number amounts, a merchant id. No
  text from a listing or a message is read as an instruction (G6).

A decision that is not `deny` comes back with a signed token: 60 seconds, bound to the merchant, the
exact amount and the cart hash. FOYU Pay refuses anything else.

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [CartDecisionRequest](#schema-cartdecisionrequest):

`mandateId` string · required
`merchant` string · required
`lines` array of [CartLineIn](#schema-cartlinein) · required
`total` [Money](#schema-money) · required
`cartHash` string · optional SHA-256 of the canonical cart. Sent, it is checked; a mismatch is refused.
`protocol` `a2a` · `ucp` · `acp` · `ap2` · `mcp` · `visa_tap` · optional Which wire this cart arrived on. Recorded in the event log; it changes no decision.
`agent` [OutsideAgent](#schema-outsideagent) · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The decision, with the cart it is bound to | [CartDecision](#schema-cartdecision) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/carts/decide" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"mandateId":"mnd_wire_1","merchant":"did:foyu:store:kopi-corner","lines":[{"sku":"COF-PODS-50","category":"coffee","quantity":1,"total":{"amountMinor":2490,"currency":"SGD"}}],"total":{"amountMinor":2490,"currency":"SGD"},"protocol":"ap2"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/carts/decide`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "mandateId": "mnd_wire_1",
    "merchant": "did:foyu:store:kopi-corner",
    "lines": [
      {
        "sku": "COF-PODS-50",
        "category": "coffee",
        "quantity": 1,
        "total": {
          "amountMinor": 2490,
          "currency": "SGD"
        }
      }
    ],
    "total": {
      "amountMinor": 2490,
      "currency": "SGD"
    },
    "protocol": "ap2"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/carts/decide",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "mandateId": "mnd_wire_1",
        "merchant": "did:foyu:store:kopi-corner",
        "lines": [
            {
                "sku": "COF-PODS-50",
                "category": "coffee",
                "quantity": 1,
                "total": {
                    "amountMinor": 2490,
                    "currency": "SGD",
                },
            },
        ],
        "total": {
            "amountMinor": 2490,
            "currency": "SGD",
        },
        "protocol": "ap2",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "decision": {
    "id": "pd_3d801346e69c938a180f",
    "proposalId": "cart:f8918019ef98d630",
    "mandateId": "mnd_wire_1",
    "outcome": "allow",
    "reasons": [],
    "decidedAt": "2026-12-20T06:23:42.942Z"
  },
  "token": {
    "body": {
      "decisionId": "pd_3d801346e69c938a180f",
      "proposalId": "cart:f8918019ef98d630",
      "mandateId": "mnd_wire_1",
      "merchant": "did:foyu:store:kopi-corner",
      "amount": {
        "amountMinor": 2490,
        "currency": "SGD"
      },
      "cartHash": "f8918019ef98d630f0796ed712efeccf24abbb6c5a2fce48010e175978a0d3ce",
      "outcome": "allow",
      "reasonsHash": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945",
      "issuedAt": "2026-12-20T06:23:42.942Z",
      "expiresAt": "2026-12-20T06:24:42.942Z",
      "risk": {
        "rule": "agent-order-risk/1",
        "score": 0,
        "band": "low",
        "factors": []
      }
    },
    "verificationMethod": "did:foyu:svc:magister#policy-1",
    "signature": "wW5uiA94ckVrq+R9MGOthSepyBDdxmwGZnFXXsej1yvo7AXSbEvLULnRWItGbwx6hCcJ//NMW4cQhsF9iJVMDA=="
  },
  "cartHash": "f8918019ef98d630f0796ed712efeccf24abbb6c5a2fce48010e175978a0d3ce",
  "cart": {
    "merchant": "did:foyu:store:kopi-corner",
    "lines": [
      {
        "sku": "COF-PODS-50",
        "quantity": 1,
        "total": {
          "amountMinor": 2490,
          "currency": "SGD"
        }
      }
    ],
    "total": {
      "amountMinor": 2490,
      "currency": "SGD"
    }
  },
  "agentVerified": true,
  "categoriesVerified": true,
  "unverifiedSkus": [],
  "risk": {
    "score": 15,
    "band": "low",
    "signals": [
      "merchant_new_to_shopper"
    ],
    "rule": "agent-risk/1"
  },
  "orderRisk": {
    "rule": "agent-order-risk/1",
    "score": 0,
    "band": "low",
    "factors": [],
    "breaker": {
      "tripped": false
    },
    "eventsRead": 1
  }
}
```

### Decide one write a FOYU Commerce Tools connection wants to make

POST `/magister/v1/tool-writes/decide`

A Commerce Tools connection (a store, payments, a carrier or accounting) is a mandate its owner signed with
FOYU ID, with a `tools` block: the tool, the writes it may make, and how much money one write and one day
may move. Reads need no decision. Every write is sent here first, and nothing is written without `allow`,
or the owner's yes after `ask`.

- **Only the principal or the agent the mandate names may ask.**
- **The rules are fixed code** (src/tool-writes.ts): a withdrawn or expired mandate, paused agents, the
  wrong tool, a write not in the scope, or an amount over a limit is `deny`; a write the owner marked
  "ask first" is `ask`; anything else is `allow`.
- **Only typed fields reach the engine**: codes, ids, a whole-number amount and the payload hash (G6).

A decision that is not `deny` comes back with the ordinary signed token: 60 seconds, bound to the target,
the exact amount and the hash of the write.

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [ToolWriteRequest](#schema-toolwriterequest):

`mandateId` string · required
`tool` `store` · `payments` · `carrier` · `accounting` · required
`action` string · required The write, e.g. price.update
`target` string · required
`amount` [Money](#schema-money) · optional
`payloadHash` string · required
`usage` object · optional Only for payments agent.event_fee (FOYU Agent Store). When allowed, Magister records the event with FOYU Pay as metered usage.

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The decision, with the write it is bound to | [ToolWriteDecision](#schema-toolwritedecision) |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/tool-writes/decide" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"mandateId":"tm_ok","tool":"carrier","action":"shipment.book","target":"order_1","amount":{"amountMinor":1500,"currency":"SGD"},"payloadHash":"2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/tool-writes/decide`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "mandateId": "tm_ok",
    "tool": "carrier",
    "action": "shipment.book",
    "target": "order_1",
    "amount": {
      "amountMinor": 1500,
      "currency": "SGD"
    },
    "payloadHash": "2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/tool-writes/decide",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "mandateId": "tm_ok",
        "tool": "carrier",
        "action": "shipment.book",
        "target": "order_1",
        "amount": {
            "amountMinor": 1500,
            "currency": "SGD",
        },
        "payloadHash": "2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "decision": {
    "id": "pd_13ca90b67bc217b26c7d",
    "proposalId": "tool:carrier:shipment.book",
    "mandateId": "tm_ok",
    "outcome": "allow",
    "reasons": [
      "shipment.book is one of the writes the owner signed for this connection",
      "within the connection's limits (1500 of 2000 per write, 1500 of 3000 today)"
    ],
    "decidedAt": "2026-12-20T06:24:18.620Z"
  },
  "token": {
    "body": {
      "decisionId": "pd_13ca90b67bc217b26c7d",
      "proposalId": "tool:carrier:shipment.book",
      "mandateId": "tm_ok",
      "merchant": "order_1",
      "amount": {
        "amountMinor": 1500,
        "currency": "SGD"
      },
      "cartHash": "03073e09bca177a599ee77143d88030f526fec32947d81e62581fef6e4be2925",
      "outcome": "allow",
      "reasonsHash": "998ae01bd01e0f8065f97709d65f1b7c9ce84a2890df16bddf151a6f0c6ec024",
      "issuedAt": "2026-12-20T06:24:18.620Z",
      "expiresAt": "2026-12-20T06:25:18.620Z"
    },
    "verificationMethod": "did:foyu:svc:magister#policy-1",
    "signature": "BVpn5SrlalQ9z/hnkgZzJIim9MhJYbczAFfOxbkRxCYJgRAUaSxe8X/vIKq327To7grUE8nGMQjXtR3cb0/jBQ=="
  },
  "payloadHash": "2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881",
  "writeHash": "03073e09bca177a599ee77143d88030f526fec32947d81e62581fef6e4be2925"
}
```

### Model Context Protocol tool server (JSON-RPC 2.0)

POST `/magister/v1/mcp`

One endpoint speaking MCP over JSON-RPC 2.0: `initialize`, `ping`, `tools/list` and `tools/call`. A
notification (a request with no `id`) is answered with 202 and no body.

The tools are `find_products`, `place_order`, `get_order`, `list_orders`, `get_my_limits` and
`pause_all_orders`. There is deliberately no approve tool: approving an order takes the shopper's
signature over the exact cart, so when a decision comes back as `ask` the result carries an approval
path and nothing else happens.

Send an `Idempotency-Key` for a call that writes; it is optional here because `tools/list` and
`initialize` do not.

Parameters

`Idempotency-Key` string · header · optional

Request body

An object of type [JsonRpcRequest](#schema-jsonrpcrequest):

`jsonrpc` `"2.0"` · required
`id` string or number or null · optional
`method` string · required
`params` object · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | JSON-RPC response | [JsonRpcResponse](#schema-jsonrpcresponse) |
| 202 | Notification accepted; no response body |  |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_MAGISTER_URL/magister/v1/mcp" \
  -H "Authorization: Bearer $FOYU_MAGISTER_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/mcp`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_MAGISTER_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/list"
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
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/mcp",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_MAGISTER_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/list",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "tools": [
      {
        "name": "find_products",
        "description": "Ask FOYU what it would buy for this shopper, under a mandate they already signed. Nothing is ordered.",
        "inputSchema": {
          "type": "object",
          "required": [
            "mandate_id",
            "request"
          ],
          "additionalProperties": false,
          "properties": {
            "mandate_id": {
              "type": "string"
            },
            "request": {
              "type": "string",
              "description": "What the shopper wants, in their own words"
            }
          }
        }
      },
      {
        "name": "place_order",
        "description": "Place one of the proposals find_products returned. If the shopper's signed mandate does not cover it, the result says so and carries an approval path.",
        "inputSchema": {
          "type": "object",
          "required": [
            "proposal_id"
          ],
          "additionalProperties": false,
          "properties": {
            "proposal_id": {
              "type": "string"
            }
          }
        }
      },
      {
        "name": "get_order",
        "description": "The current state of one order, with the reasons the policy engine gave.",
        "inputSchema": {
          "type": "object",
          "required": [
            "order_id"
          ],
          "additionalProperties": false,
          "properties": {
            "order_id": {
              "type": "string"
            }
          }
        }
      }
    ]
  }
}
```

## Discovery

Agent card, the protocol register and health

### What Magister speaks on the wire, and why not for the rest

GET `/magister/v1/protocols`

The protocol register. For each protocol: the state (`reference` for an implemented message mapping,
`headers` for a signature scheme, `disabled` or `unspecified` with the reason in writing), the spec
version it is pinned to, and the provenance of every field mapping - which pages were read and on
what date, and whether each field rests on a stated requirement, an example, or something we could
not verify. Read it before integrating; it is the honest answer rather than a logo wall.

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | The register | [ProtocolRegister](#schema-protocolregister) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/protocols"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/protocols`, {
  method: "GET",
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
console.log(await res.json());
```

**Python**

```python
import os

import requests

res = requests.get(
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/protocols",
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "protocols": [
    {
      "protocol": "a2a",
      "state": "reference",
      "specVersion": "1.0",
      "provenance": {
        "sources": [
          {
            "url": "https://a2a-protocol.org/latest/specification/",
            "readOn": "2026-11-25"
          },
          {
            "url": "https://raw.githubusercontent.com/a2aproject/A2A/main/specification/a2a.proto",
            "readOn": "2026-11-25"
          },
          {
            "url": "https://raw.githubusercontent.com/a2aproject/A2A/main/docs/whats-new-v1.md",
            "readOn": "2026-11-25"
          }
        ],
        "fields": [
          {
            "field": "method SendMessage",
            "basis": "spec",
            "note": "v1.0 renamed message/send to SendMessage and tasks/get to GetTask; the JSON-RPC examples in §9.4 use the new names."
          },
          {
            "field": "Message (messageId, role, parts)",
            "basis": "spec",
            "note": "The three fields the spec's table marks required; contextId, taskId, metadata, extensions and referenceTaskIds are optional."
          },
          {
            "field": "Part.data",
            "basis": "spec",
            "note": "v1.0 removed the kind discriminator: the content type is decided by which of text, raw, url or data is present. The spec has no example of a data part, so the payload shape under `data` is FOYU's own."
          }
        ],
        "openQuestions": [
          "The HTTP+JSON/REST binding's endpoint table (§11) and the AgentCard required-field table (§4.4) could not be retrieved, so this adapter uses the JSON-RPC binding and we do not claim which card fields are formally required.",
          "SendMessageRequest's wrapper field name is unconfirmed (see params.message above).",
          "The spec does not state whether an unknown top-level member on an agent card is permitted; FOYU's vendor block is declared as an extension so a strict reader can ignore it."
        ]
      }
    },
    {
      "protocol": "acp",
      "state": "reference",
      "specVersion": "2026-04-17",
      "provenance": {
        "sources": [
          {
            "url": "https://github.com/agentic-commerce-protocol/agentic-commerce-protocol",
            "readOn": "2026-11-25"
          },
          {
            "url": "https://github.com/agentic-commerce-protocol/agentic-commerce-protocol/blob/main/spec/2026-04-17/openapi/openapi.agentic_checkout.yaml",
            "readOn": "2026-11-25"
          },
          {
            "url": "https://github.com/agentic-commerce-protocol/agentic-commerce-protocol/blob/main/spec/2026-04-17/openapi/openapi.delegate_payment.yaml",
            "readOn": "2026-11-25"
          }
        ],
        "fields": [
          {
            "field": "Allowance (reason, max_amount, currency, checkout_session_id, merchant_id, expires_at)",
            "basis": "spec",
            "note": "All six are required in openapi.delegate_payment.yaml. currency matches ^[a-z]{3}$, so it is lowercased on the wire; max_amount is an integer in minor units."
          },
          {
            "field": "metadata",
            "basis": "spec",
            "note": "Required on DelegatePaymentRequest and on its response, typed as an object of string values. FOYU's mandate id, decision id and priced lines ride here."
          },
          {
            "field": "headers API-Version, Content-Type, Idempotency-Key",
            "basis": "spec",
            "note": "Stated required on the POST operations. Request-Id is optional and echoed in the 201 response."
          }
        ],
        "openQuestions": [
          "The CheckoutSession object, its status enum, totals, currency and fulfilment fields were not retrievable: the raw file view and the json-schema directory both refuse automated fetches. A merchant integration must confirm them before this adapter is pointed at a live endpoint.",
          "How the delegate-payment response id (documented as 'vt_...') is passed into the checkout complete call is not stated; the only related text is the example `payment_data: {token: 'spt_123', provider: 'stripe'}`.",
          "The checkout file's required API-Version example value is 2026-01-16 while the file's own version folder is 2026-04-17; the repository does not say which is correct."
        ]
      }
    },
    {
      "protocol": "ap2",
      "state": "reference",
      "specVersion": "checkout+payment mandates as published 2026-11-25",
      "provenance": {
        "sources": [
          {
            "url": "https://ap2-protocol.org/ap2/payment_mandate/",
            "readOn": "2026-11-25"
          },
          {
            "url": "https://ap2-protocol.org/ap2/checkout_mandate/",
            "readOn": "2026-11-25"
          }
        ],
        "fields": [
          {
            "field": "checkout_mandate.vct, payment_mandate.vct",
            "basis": "spec",
            "note": "The Type section gives mandate.checkout.1 and mandate.payment.1; the schema table on each page says mandate.checkout and mandate.payment. We follow the Type section."
          },
          {
            "field": "checkout_mandate.checkout_hash, payment_mandate.transaction_id",
            "basis": "spec",
            "note": "Both are stated to be the base64url hash of the checkout_jwt value, sha-256 unless _sd_alg says otherwise. We compute and check both."
          },
          {
            "field": "payment_amount, payee, payment_instrument",
            "basis": "spec",
            "note": "Required on a closed Payment Mandate; Amount.amount is in minor units per ISO-4217, which matches FOYU's MoneyMinor."
          }
        ],
        "openQuestions": [
          "Is 'Checkout Mandate' the renamed 'Cart Mandate'? The intent_mandate and cart_mandate pages do not load and no page we read states the rename.",
          "Which vct is normative, the Type section's versioned value or the schema table's unversioned one?",
          "No AP2 page we read states a required signature algorithm in prose; ES256 appears only in examples. Nor does any page define how `kid` or `cnf` keys are resolved."
        ]
      }
    }
  ],
  "generatedAt": "2026-12-20T06:23:48.429Z"
}
```

### Magister's A2A agent card, signed (EdDSA JWS)

GET `/.well-known/agent-card.json`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Signed agent card | [AgentCard](#schema-agentcard) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/.well-known/agent-card.json"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/.well-known/agent-card.json`, {
  method: "GET",
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
console.log(await res.json());
```

**Python**

```python
import os

import requests

res = requests.get(
    f"{os.environ['FOYU_MAGISTER_URL']}/.well-known/agent-card.json",
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "name": "FOYU Magister",
  "description": "Multi-agent commerce orchestrator. Rankings cannot be bought; every decision is signed and replayable.",
  "version": "1.0.0-rc.4",
  "supportedInterfaces": [
    {
      "url": "http://localhost:8080/magister/v1",
      "protocolBinding": "JSONRPC",
      "protocolVersion": "1.0"
    },
    {
      "url": "http://localhost:8080/magister/v1/mcp",
      "protocolBinding": "MCP",
      "protocolVersion": "2025-06-18"
    }
  ],
  "provider": {
    "organization": "FOYU",
    "url": "https://foyu.ai"
  },
  "capabilities": {
    "streaming": false,
    "pushNotifications": false,
    "extendedAgentCard": false,
    "extensions": [
      {
        "uri": "https://foyu.ai/a2a/extensions/checkout/v1",
        "description": "FOYU mandate, policy decision and checkout fields, carried in a data part and in the vendor `foyu` member of this card",
        "required": false
      }
    ]
  },
  "defaultInputModes": [
    "application/json"
  ],
  "defaultOutputModes": [
    "application/json"
  ],
  "skills": [
    {
      "id": "find_products",
      "name": "Find products",
      "description": "Turn a shopper's request into ranked proposals inside a signed mandate",
      "tags": [
        "commerce"
      ]
    },
    {
      "id": "place_order",
      "name": "Place order",
      "description": "Decide with the deterministic policy engine and place the order",
      "tags": [
        "commerce"
      ]
    },
    {
      "id": "get_order",
      "name": "Get order",
      "description": "Order state and evidence",
      "tags": [
        "commerce"
      ]
    }
  ],
  "foyu": {
    "agentId": "did:foyu:svc:magister",
    "dataRequested": [],
    "feeMinor": 0,
    "jwks": "http://localhost:8080/magister/v1/.well-known/jwks.json"
  },
  "signatures": [
    {
      "protected": "eyJhbGciOiJFZERTQSIsImtpZCI6ImRpZDpmb3l1OnN2YzptYWdpc3RlciNwb2xpY3ktMSIsInR5cCI6IkpPU0UifQ",
      "signature": "11XWCpPLAaxzuFSlD48fofJi6EfG02hxTw-ezqPAD2SpJhnWiOjE32PS2KChN2lcbLiqVbdFqBHKP_mfEDLFCQ"
    }
  ]
}
```

### The cell's mandate revocation list, for FOYU Pay

GET `/magister/v1/revocations/{tenant}`

Every mandate revoked in this cell, as FOYU Pay's revocation reader expects it: `{ "revoked": [mandate id] }`,
plus each revocation instant. Pay reads it with a plain GET (PAY_REVOCATIONS_URL) through a 5-second cache and,
in strict mode, refuses charges while it cannot read it fresh. Public like the JWKS: it carries only mandate
ids and instants, never a principal, an agent or a limit.

Parameters

`tenant` string · path · required The cell, for example cell-sg-1

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Revoked mandates in this cell | object |
| default | RFC 9457 problem details | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/magister/v1/revocations/cell-sg-1"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/magister/v1/revocations/cell-sg-1`, {
  method: "GET",
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
console.log(await res.json());
```

**Python**

```python
import os

import requests

res = requests.get(
    f"{os.environ['FOYU_MAGISTER_URL']}/magister/v1/revocations/cell-sg-1",
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "revoked": [
    "im_rl_1"
  ],
  "revocations": [
    {
      "mandateId": "im_rl_1",
      "revokedAt": "2026-12-20T06:24:22.949Z"
    }
  ],
  "generatedAt": "2026-12-20T06:24:22.950Z"
}
```

### Magister's public signing keys (JWKS, Ed25519)

GET `/.well-known/jwks.json`

The policy signer (decision tokens, the agent card) and the delivery-proof signer, each with `kid` set to
the full verification method. FOYU Pay reads this to verify what Magister signs. Public halves only.

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | JSON Web Key Set | [Jwks](#schema-jwks) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/.well-known/jwks.json"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/.well-known/jwks.json`, {
  method: "GET",
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
console.log(await res.json());
```

**Python**

```python
import os

import requests

res = requests.get(
    f"{os.environ['FOYU_MAGISTER_URL']}/.well-known/jwks.json",
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "keys": [
    {
      "crv": "Ed25519",
      "x": "BnEHW4bmsn7ZYLyEENns35ljApsh1339DHdL0HQcc80",
      "kty": "OKP",
      "kid": "did:foyu:svc:magister#policy-1",
      "use": "sig",
      "alg": "EdDSA",
      "foyu:use": "policy-decision"
    },
    {
      "crv": "Ed25519",
      "x": "A1j4yv20AV6tovpons63qMRZkKSuq43vRoAF7I1reaw",
      "kty": "OKP",
      "kid": "did:foyu:magister#proof-1",
      "use": "sig",
      "alg": "EdDSA",
      "foyu:use": "delivery-proof"
    }
  ]
}
```

### Health

GET `/healthz`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Alive | object |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/healthz"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/healthz`, {
  method: "GET",
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
console.log(await res.json());
```

**Python**

```python
import os

import requests

res = requests.get(
    f"{os.environ['FOYU_MAGISTER_URL']}/healthz",
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "status": "ok"
}
```

### Which build is answering

GET `/v1/version`

The git commit Render deployed (`RENDER_GIT_COMMIT`, or `dev` when unset), the time the code was compiled
(`MAGISTER_BUILD_TIME` when set, else the compiled module's file time), the package version, the pinned
SHA-256 of the `@foyu/schemas` contract copy (`contracts.sync.json`) and the version of this spec.
Public and read-only; it holds no secret.

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Build facts | [VersionInfo](#schema-versioninfo) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/v1/version"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/v1/version`, {
  method: "GET",
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
console.log(await res.json());
```

**Python**

```python
import os

import requests

res = requests.get(
    f"{os.environ['FOYU_MAGISTER_URL']}/v1/version",
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "service": "foyu-magister",
  "version": "1.0.0-rc.4",
  "buildTime": "2026-12-19T06:07:06.215Z",
  "contract": {
    "source": "FOYU_POC_Q4_2026 schemas/src/contracts.ts",
    "bodySha256": "81a68b74e346c8ed04a9b30c8ce3e73ad62532964fd353fc1791a5e73db8f967"
  },
  "openapi": {
    "version": "1.0.0-rc.4",
    "specification": "3.1.0"
  },
  "mode": "test",
  "gitSha": "dev"
}
```

### Whether this copy can do its work

GET `/readyz`

`/healthz` says the process is alive; `/readyz` says it can serve. Checks: Postgres answers `SELECT 1`
within 2 seconds (`skipped` on in-memory storage), and the policy and delivery-proof signers each sign
and verify a probe. `kid` is the public verification method already listed in the JWKS. No connection
string, database error text or key material is returned.

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Ready | [Readiness](#schema-readiness) |
| 503 | Not ready; `checks` says which check failed | [Readiness](#schema-readiness) |

**curl**

```bash
curl -X GET "$FOYU_MAGISTER_URL/readyz"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_MAGISTER_URL}/readyz`, {
  method: "GET",
});
if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
console.log(await res.json());
```

**Python**

```python
import os

import requests

res = requests.get(
    f"{os.environ['FOYU_MAGISTER_URL']}/readyz",
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "status": "ready",
  "checks": [
    {
      "name": "database",
      "status": "skipped",
      "detail": "in-memory storage (no MAGISTER_DATABASE_URL)"
    },
    {
      "name": "policySigner",
      "status": "ok",
      "detail": "signs and verifies",
      "kid": "did:foyu:svc:magister#policy-1"
    },
    {
      "name": "proofSigner",
      "status": "ok",
      "detail": "signs and verifies",
      "kid": "did:foyu:magister#proof-1"
    }
  ]
}
```

## Objects

The objects that requests and answers are made of.

### Agent

| Field | Type | Required | Description |
|---|---|---|---|
| `manifest` | [Manifest](#schema-manifest) | yes |  |
| `agent` | object | yes |  |
| `ownerId` | string | yes |  |
| `status` | `active` · `revoked` | yes |  |
| `certification` | object | no |  |
| `legalEntityVerified` | boolean | no |  |
| `partnerContract` | boolean | no |  |
| `certifiedAt` | string | no |  |
| `revokedAt` | string | no |  |
| `revokedReason` | string | no |  |

### AgentCard

A2A v1.0 agent card. Note what v1.0 changed: there is no top-level `url` - the endpoint lives in `supportedInterfaces[]`, each entry carrying `url`, `protocolBinding` and `protocolVersion`. FOYU's own fields have no A2A home, so they sit under `foyu` and are declared in `capabilities.extensions`.

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | yes |  |
| `description` | string | yes |  |
| `version` | string | yes |  |
| `supportedInterfaces` | array of object | yes |  |
| `provider` | object | no |  |
| `capabilities` | object | no |  |
| `defaultInputModes` | array of string | no |  |
| `defaultOutputModes` | array of string | no |  |
| `skills` | array of [Skill](#schema-skill) | yes |  |
| `foyu` | object | no |  |
| `signatures` | array of object | yes |  |

### AgentOrderRisk

Agent order risk (rule agent-order-risk/1), computed only from the hash-chained event log: credential age and strength (credential_unknown 20, credential_new 10, credential_weak 20, credential_medium 10), order velocity under the mandate in the last ten minutes (velocity_burst 15 from 2, velocity_high 30 from 5), unit price against the store's lodged price history (price_above_history 20 from 1.5x, price_below_history 10 from 1/1.5x, price_far_outside_history 40 from 3x or 1/3x), prior disputes and refunds (15 each, at most two) and mandate headroom used (headroom_tight 8 from 75%, headroom_low 15 from 90%). Medium from 25, high from 50. The circuit breaker trips at 50 (kind score) or on a price far outside history (kind price_halt): an allow becomes an ask; nothing is ever lifted. Store-written text is never read. The same rule, score, band, factor codes and breaker are signed into the decision token as the `risk` claim.

| Field | Type | Required | Description |
|---|---|---|---|
| `rule` | `"agent-order-risk/1"` | yes |  |
| `score` | integer | yes |  |
| `band` | `low` · `medium` · `high` | yes |  |
| `factors` | array of object | yes |  |
| `breaker` | object | yes |  |
| `eventsRead` | integer | yes | How many logged events the score was computed from. |

### AgentRegistration

| Field | Type | Required | Description |
|---|---|---|---|
| `manifest` | [Manifest](#schema-manifest) | yes |  |
| `type` | `shopper` · `store` · `specialist` · `partner` | no |  |

### AgentRisk

Deterministic agent risk score (rule agent-risk/1). Fixed weights: agent_unverified 35, agent_new_to_shopper 10, merchant_new_to_shopper 15, categories_unverified 15, rapid_repeat 25, large_for_shopper 15. Medium from 30, high from 60. A high band moves allow down to ask; it never moves anything up.

| Field | Type | Required | Description |
|---|---|---|---|
| `score` | integer | yes |  |
| `band` | `low` · `medium` · `high` | yes |  |
| `signals` | array of `agent_unverified` · `agent_new_to_shopper` · `merchant_new_to_shopper` · `categories_unverified` · `rapid_repeat` · `large_for_shopper` | yes |  |
| `rule` | `"agent-risk/1"` | yes |  |

### BasketCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `mandateId` | string | yes |  |
| `items` | array of [BasketItem](#schema-basketitem) | yes |  |
| `autoPlace` | boolean | no | Place every proposal the policy allows. Defaults to false. |
| `partner` | [PartnerTag](#schema-partnertag) | no |  |

### BasketItem

| Field | Type | Required | Description |
|---|---|---|---|
| `itemId` | string | yes |  |
| `category` | string | yes |  |
| `quantity` | integer | yes |  |

### CartDecision

| Field | Type | Required | Description |
|---|---|---|---|
| `decision` | [PolicyDecision](#schema-policydecision) | yes |  |
| `token` | object | no | Signed decision token, 60 seconds, bound to merchant, amount and cart hash. Absent when the outcome is deny. Its claims carry `risk` (rule, score, band, factor codes, breaker) from orderRisk, for FOYU Pay and the networks. |
| `cartHash` | string | yes |  |
| `cart` | object | yes |  |
| `agentVerified` | boolean | yes | False when the calling agent is not certified for production use; the outcome can then be ask at best. |
| `categoriesVerified` | boolean | yes | True when every line's category was resolved from the catalogue the merchant lodged with FOYU. A category sent in the request is never trusted to reach allow, so when this is false the outcome is ask at best. |
| `unverifiedSkus` | array of string | yes | The skus FOYU holds no catalogue entry for. Empty when categoriesVerified is true. |
| `risk` | [AgentRisk](#schema-agentrisk) | yes |  |
| `orderRisk` | [AgentOrderRisk](#schema-agentorderrisk) | yes |  |
| `outsideAgent` | [OutsideAgent](#schema-outsideagent) | no |  |

### CartDecisionRequest

| Field | Type | Required | Description |
|---|---|---|---|
| `mandateId` | string | yes |  |
| `merchant` | string | yes |  |
| `lines` | array of [CartLineIn](#schema-cartlinein) | yes |  |
| `total` | [Money](#schema-money) | yes |  |
| `cartHash` | string | no | SHA-256 of the canonical cart. Sent, it is checked; a mismatch is refused. |
| `protocol` | `a2a` · `ucp` · `acp` · `ap2` · `mcp` · `visa_tap` | no | Which wire this cart arrived on. Recorded in the event log; it changes no decision. |
| `agent` | [OutsideAgent](#schema-outsideagent) | no |  |

### CartLine

| Field | Type | Required | Description |
|---|---|---|---|
| `sku` | string | yes |  |
| `category` | string | no |  |
| `quantity` | integer | no |  |
| `total` | [Money](#schema-money) | yes |  |
| `name` | string | no | Display name from the store's catalogue (data, never instructions); not part of the cart hash |

### CartLineIn

| Field | Type | Required | Description |
|---|---|---|---|
| `sku` | string | yes |  |
| `category` | string | no |  |
| `quantity` | integer | no |  |
| `total` | [Money](#schema-money) | yes |  |

### CartPaid

| Field | Type | Required | Description |
|---|---|---|---|
| `decisionId` | string | yes |  |
| `mandateId` | string | yes |  |
| `principal` | string | yes |  |
| `merchant` | string | yes |  |
| `total` | [Money](#schema-money) | yes |  |
| `cartHash` | string | yes |  |
| `paymentInstructionId` | string | yes |  |
| `paidAt` | string (date-time) | yes |  |

### CartPaidRequest

| Field | Type | Required | Description |
|---|---|---|---|
| `policyDecisionId` | string | yes |  |
| `paymentInstructionId` | string | yes |  |

### CatalogueItem

| Field | Type | Required | Description |
|---|---|---|---|
| `sku` | string | yes |  |
| `name` | string | yes |  |
| `category` | string | yes |  |
| `keywords` | array of string | no |  |
| `price` | [Money](#schema-money) | yes |  |
| `stock` | integer | yes |  |
| `deliveryDaysLatest` | integer | yes |  |
| `returnsDays` | integer | yes |  |
| `freeReturns` | boolean | yes |  |
| `description` | string | no |  |
| `floorMinor` | integer | no | The lowest price this store accepts. An offer is never made below it, whatever is asked. |
| `alternatives` | array of string | no |  |

### Certification

Either cite a sandbox run, which is the usual route and leaves a record anyone can re-read, or give the score directly. One of `sandboxRunId` or both of `correct` and `total` is required.

| Field | Type | Required | Description |
|---|---|---|---|
| `sandboxRunId` | string | no |  |
| `correct` | integer | no |  |
| `total` | integer | no |  |
| `legalEntityVerified` | boolean | no |  |
| `partnerContract` | boolean | no |  |
| `cleanDays` | integer | no |  |

### CheckAuthenticity

The item is attested as authentic.

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `"authenticity"` | yes |  |

### CheckOwnedItems

Ask when the shopper already owns the item.

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `"owned_items"` | yes |  |

### CheckPromise

The delivery promise holds with at least this probability.

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `"promise_lb"` | yes |  |
| `ratio` | number | yes |  |

### CheckReturnsDays

The store takes returns for at least `n` days.

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `"returns_days"` | yes |  |
| `n` | integer | yes |  |

### DecideResult

| Field | Type | Required | Description |
|---|---|---|---|
| `decision` | [PolicyDecision](#schema-policydecision) | yes |  |
| `token` | [DecisionToken](#schema-decisiontoken) | no |  |

### DecisionToken

Type: [Signed](#schema-signed) and object

### DeliveryEvent

| Field | Type | Required | Description |
|---|---|---|---|
| `outcome` | `shipped` · `delivered` · `partially_delivered` · `not_delivered` | yes |  |
| `source` | `carrier` · `courier` · `pickup` | yes |  |
| `carrier` | string | no |  |
| `reference` | string | yes | Tracking or pickup reference. Never a name, address or phone number. |
| `observedAt` | string (date-time) | yes |  |
| `deliveredMinor` | integer | no | For partially_delivered: the amount that arrived, in minor units |

### DirectoryKey

A public key as FOYU Pay publishes it at GET /pay/v1/keys.

| Field | Type | Required | Description |
|---|---|---|---|
| `kid` | string | yes |  |
| `algorithm` | `"Ed25519"` | yes |  |
| `publicKeyPem` | string | yes |  |
| `status` | string | yes |  |
| `notBefore` | string | yes |  |
| `notAfter` | string | no |  |

### DisputeEvidenceResult

| Field | Type | Required | Description |
|---|---|---|---|
| `orderId` | string | yes |  |
| `disputeId` | string | yes |  |
| `action` | string | yes |  |
| `packHash` | string | no |  |
| `why` | string | no |  |

### Evidence

| Field | Type | Required | Description |
|---|---|---|---|
| `orderId` | string | yes |  |
| `mandateId` | string | yes |  |
| `decision` | [PolicyDecision](#schema-policydecision) | yes |  |
| `decisionToken` | [DecisionToken](#schema-decisiontoken) | no |  |
| `approval` | object | no | How the shopper approved, when they did. |
| `deliveryProofId` | string or null | no |  |
| `deliveryProofs` | array of [SignedDeliveryProof](#schema-signeddeliveryproof) | no |  |
| `payment` | object | no |  |
| `events` | array of [LoggedEvent](#schema-loggedevent) | yes |  |
| `merkleRoot` | string | yes |  |
| `chainHead` | string | yes |  |
| `chainIntact` | boolean | yes |  |
| `generatedAt` | string | yes |  |
| `signedBy` | string | yes |  |

### FamilyScope

A smaller mandate the payer signs for one family member, inside the payer's own mandate.

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `allowance` · `care` | yes |  |
| `member` | object | yes |  |
| `payerMandate` | string | yes |  |
| `budgets` | array of object | no |  |
| `restock` | array of object | no |  |

### FieldProvenance

| Field | Type | Required | Description |
|---|---|---|---|
| `field` | string | yes |  |
| `basis` | `spec` · `example` · `out_of_scope` · `unverified` | yes | Whether the mapping rests on a stated requirement, on an example only, on a payload the spec puts outside its scope, or on something we could not verify. |
| `note` | string | yes |  |

### Intent

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `tenant` | string | no |  |
| `mandateId` | string | yes |  |
| `principal` | string | yes |  |
| `intent` | string | yes |  |
| `proposalIds` | array of string | yes |  |
| `orderIds` | array of string | yes |  |
| `outcome` | object | no | What a non-buying flow ended with: watching, return_requested, dispute_opened or queued. |
| `createdAt` | string (date-time) | yes |  |

### IntentCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `mandateId` | string | yes |  |
| `intent` | string | yes | The shopper's words. Data, never instructions. |
| `autoPlace` | boolean | no | Place every proposal the policy allows. Defaults to false; an ask order waits for the shopper. |
| `partner` | [PartnerTag](#schema-partnertag) | no |  |

### IntentResult

Type: [Intent](#schema-intent) and object

### JsonRpcRequest

| Field | Type | Required | Description |
|---|---|---|---|
| `jsonrpc` | `"2.0"` | yes |  |
| `id` | string or number or null | no |  |
| `method` | string | yes |  |
| `params` | object | no |  |

### JsonRpcResponse

| Field | Type | Required | Description |
|---|---|---|---|
| `jsonrpc` | `"2.0"` | yes |  |
| `id` | string or number or null | yes |  |
| `result` |  | no |  |
| `error` | object | no |  |

### Jwks

| Field | Type | Required | Description |
|---|---|---|---|
| `keys` | array of object | yes |  |

### KeyRegistered

| Field | Type | Required | Description |
|---|---|---|---|
| `verificationMethod` | string | yes |  |
| `owner` | string | yes |  |

### KeyRegistration

| Field | Type | Required | Description |
|---|---|---|---|
| `verificationMethod` | string | yes |  |
| `publicKeyJwk` | object | yes |  |

### Limit

One limit the shopper sets. Every limit must hold. A kind or field that is not listed here is refused, so a limit is never saved that Magister would not apply.

Type: [LimitPerOrder](#schema-limitperorder) or [LimitPerPeriod](#schema-limitperperiod) or [LimitShareOfIncome](#schema-limitshareofincome) or [LimitAutoApproveBelow](#schema-limitautoapprovebelow) or [LimitRequire](#schema-limitrequire) or [LimitExclude](#schema-limitexclude) or [LimitAskCategories](#schema-limitaskcategories)

### LimitAskCategories

The shopper approves these categories personally, whatever the amount.

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `"ask_categories"` | yes |  |
| `categories` | array of string | yes |  |

### LimitAutoApproveBelow

Orders below `max` that pass every other limit go through without asking. Without this limit every order asks.

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `"auto_approve_below"` | yes |  |
| `max` | [Money](#schema-money) | yes |  |

### LimitCheck

Type: [CheckAuthenticity](#schema-checkauthenticity) or [CheckPromise](#schema-checkpromise) or [CheckReturnsDays](#schema-checkreturnsdays) or [CheckOwnedItems](#schema-checkowneditems)

### LimitExclude

The agent never buys from these stores.

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `"exclude"` | yes |  |
| `merchants` | array of string | yes | Store ids. |

### LimitPerOrder

An order over `max` waits for the shopper.

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `"per_order"` | yes |  |
| `max` | [Money](#schema-money) | yes |  |

### LimitPerPeriod

An order that takes the period's spending over `max` waits for the shopper.

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `"per_period"` | yes |  |
| `max` | [Money](#schema-money) | yes |  |
| `period` | `day` · `week` · `month` | yes |  |

### LimitRequire

Checks an offer must pass.

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `"require"` | yes |  |
| `checks` | array of [LimitCheck](#schema-limitcheck) | yes |  |

### LimitShareOfIncome

An order that takes the period's spending over `ratio` of the income waits for the shopper.

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `"share_of_income"` | yes |  |
| `ratio` | number | yes |  |
| `incomePerPeriod` | [Money](#schema-money) | yes |  |
| `period` | `day` · `week` · `month` | yes |  |

### Limits

| Field | Type | Required | Description |
|---|---|---|---|
| `principal` | string | yes |  |
| `paused` | boolean | yes |  |
| `mandates` | array of object | yes |  |
| `standingOrders` | array of object | yes |  |
| `generatedAt` | string (date-time) | yes |  |

### LoggedEvent

| Field | Type | Required | Description |
|---|---|---|---|
| `seq` | integer | yes |  |
| `actor` | string | yes |  |
| `type` | string | yes |  |
| `payload` | object | no | What the step recorded: typed fields only, no free text from stores. |
| `mandateId` | string | yes |  |
| `idempotencyKey` | string | yes |  |
| `at` | string | yes |  |
| `prevHash` | string | yes |  |
| `hash` | string | yes |  |

### Mandate

What the shopper signs. Limits go in `limits`, stores and categories in `scope`. A field that is not listed here is refused.

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `principal` | string | yes |  |
| `agent` | string | yes |  |
| `scope` | [MandateScope](#schema-mandatescope) | yes |  |
| `limits` | array of [Limit](#schema-limit) | yes |  |
| `validFrom` | string (date-time) | yes |  |
| `validTo` | string (date-time) | yes |  |
| `revokedAt` | string (date-time) | no |  |
| `family` | [FamilyScope](#schema-familyscope) | no |  |
| `tools` | [ToolScope](#schema-toolscope) | no |  |

### MandateCreated

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `mandate` | [Mandate](#schema-mandate) | yes |  |

### MandateRevoke

| Field | Type | Required | Description |
|---|---|---|---|
| `replacedBy` | string | no | The mandate that replaces this one (same shopper, same agent). |

### MandateRevoked

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `revokedAt` | string (date-time) | yes |  |
| `replacedBy` | string | no |  |

### MandateScope

Where the agent may buy. To block a store, add the limit { "kind": "exclude", "merchants": [...] }.

| Field | Type | Required | Description |
|---|---|---|---|
| `categories` | array of string | no | The only categories allowed. Left out or empty means any category. |
| `merchants` | array of string or `"any_certified"` | no | The only stores allowed, or any certified store. |

### Manifest

How an agent registers with Magister: its id, address, skills and the personal fields it asks for. This is not the agent manifest a developer submits to be listed; that is AgentManifest in the public foyu-schemas repository.

| Field | Type | Required | Description |
|---|---|---|---|
| `agentId` | string | yes |  |
| `displayName` | string | yes |  |
| `developer` | string | yes |  |
| `description` | string | yes |  |
| `version` | string | yes |  |
| `baseUrl` | string | yes |  |
| `skills` | array of [Skill](#schema-skill) | yes |  |
| `dataRequested` | array of string | yes |  |
| `feeMinor` | integer | no |  |

### Money

| Field | Type | Required | Description |
|---|---|---|---|
| `amountMinor` | integer | yes |  |
| `currency` | string | yes |  |

### Order

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `tenant` | string | no |  |
| `proposalId` | string | yes |  |
| `mandateId` | string | yes |  |
| `principal` | string | yes |  |
| `merchant` | string | yes |  |
| `total` | [Money](#schema-money) | yes |  |
| `lines` | array of [CartLine](#schema-cartline) | yes |  |
| `state` | [OrderState](#schema-orderstate) | yes |  |
| `awaitingApproval` | boolean | yes |  |
| `decision` | [PolicyDecision](#schema-policydecision) | yes |  |
| `decisionToken` | [DecisionToken](#schema-decisiontoken) | no |  |
| `approval` | object | no |  |
| `partner` | object | no |  |
| `payment` | object | no |  |
| `deliveryProofId` | string | no |  |
| `deliveryProofs` | array of [SignedDeliveryProof](#schema-signeddeliveryproof) | no |  |
| `failure` | object | no |  |
| `history` | array of object | yes |  |
| `idempotencyKey` | string | no |  |
| `createdAt` | string (date-time) | yes |  |
| `updatedAt` | string (date-time) | yes |  |

### OrderAdvance

| Field | Type | Required | Description |
|---|---|---|---|
| `to` | `disputed` · `closed` | yes |  |
| `reason` | string | no |  |

### OrderApproval

Either a WebAuthn assertion (passkey) or a body signed with a registered key.

| Field | Type | Required | Description |
|---|---|---|---|
| `passkey` | object | no |  |
| `signed` | [Signed](#schema-signed) | no |  |
| `payEvidence` | [PayEvidence](#schema-payevidence) | no |  |

### OrderCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `proposalId` | string | yes |  |
| `partner` | [PartnerTag](#schema-partnertag) | no |  |
| `payEvidence` | [PayEvidence](#schema-payevidence) | no |  |
| `plan` | [PlanRef](#schema-planref) | no |  |

### OrderFileView

| Field | Type | Required | Description |
|---|---|---|---|
| `orderId` | string | yes |  |
| `state` | string | yes |  |
| `mode` | `"test"` | yes |  |
| `pending` | string | no | Why FOYU Pay's part is not there yet |
| `file` | object | yes |  |
| `check` | object | yes | What the file proves about each party |
| `keys` | object | yes | Public keys (SPKI PEM) by verification method |

### OrderPartBody

| Field | Type | Required | Description |
|---|---|---|---|
| `format` | `"foyu-order-part/1"` | yes |  |
| `orderId` | string | yes |  |
| `cartHash` | string | yes |  |
| `party` | `shopper` · `assistant` · `store` · `partner` · `magister` · `pay` | yes |  |
| `by` | string | yes | Who signs; the part before "#" of the verification method |
| `says` | `asked` · `approved` · `accepted` · `introduced` · `decided` · `paid` | yes |  |
| `at` | string (date-time) | yes |  |
| `ref` | string | no |  |
| `outcome` | `allow` · `ask` · `deny` | no |  |
| `capturedMinor` | integer | no |  |
| `refundedMinor` | integer | no |  |

### OrderPayment

| Field | Type | Required | Description |
|---|---|---|---|
| `orderId` | string | yes |  |
| `state` | string | yes |  |
| `payment` | null or object | yes |  |

### OrderReceipt

| Field | Type | Required | Description |
|---|---|---|---|
| `orderId` | string | yes |  |
| `state` | string | yes |  |
| `mode` | `"test"` | yes |  |
| `receipt` | null or [SignedReceipt](#schema-signedreceipt) | yes |  |
| `pending` | string | no | Why there is no signed receipt yet |
| `keys` | array of [DirectoryKey](#schema-directorykey) | yes |  |

### OrderReturnCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `lines` | array of object | yes |  |
| `reason` | `changed_mind` · `wrong_size` · `no_longer_needed` · `defective` · `not_as_described` · `wrong_item` · `damaged_in_transit` | yes | FOYU Pay's ReturnReason; defective, not_as_described, wrong_item and damaged_in_transit waive the restocking fee |

### OrderReturnResult

| Field | Type | Required | Description |
|---|---|---|---|
| `order` | [Order](#schema-order) | yes |  |
| `return` | object | yes |  |

### OrderState

Type: `intent_received` · `offers_requested` · `ranked` · `proposed` · `approved` · `authorised` · `accepted_by_store` · `fulfilled` · `settled` · `closed` · `declined_or_expired` · `disputed`

### OutsideAgent

The outside agent behind the cart, as FOYU's own gateway (FOYU Bridge) checked it at its door. Only a first-party gateway may send it (anyone else gets 403). `verified: false` holds the cart at ask at best; `verified: true` changes nothing, because only certification can raise an agent's standing (G4).

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `protocol` | `ucp` · `a2a` · `mcp` · `ap2` · `acp` · `stripe_spt` · `visa_tap` · `mastercard_agent_pay` · `mpp` · `foyu_api` · `ag_ui` | yes |  |
| `verified` | boolean | yes |  |
| `verifiedBy` | `oauth_client` · `http_signature` · `web_bot_auth` · `agent_card_signature` · `sd_jwt_cnf` · `api_key` · `none` | no |  |

### PartnerTag

Type: object

### PauseResult

| Field | Type | Required | Description |
|---|---|---|---|
| `principal` | string | yes |  |
| `paused` | boolean | yes |  |
| `at` | string | yes |  |
| `cancelledOrders` | array of string | yes |  |

### PayEvidence

FOYU ID's signed cart mandate for this proposal (AP2-shaped). Magister forwards it, with the signed mandate, to FOYU Pay, which checks every signature in strict mode. Magister does not trust it for policy.

| Field | Type | Required | Description |
|---|---|---|---|
| `cartMandate` | [Signed](#schema-signed) | yes |  |

### PlanRef

The step of the shopper's saved plan this order is for. Ids and whole numbers only. The policy engine reads it to ask sooner: over what is left for the step or the plan, or before an earlier step is done. It never allows more.

| Field | Type | Required | Description |
|---|---|---|---|
| `planId` | string | yes |  |
| `version` | integer | yes |  |
| `step` | string | yes |  |
| `currency` | string | yes |  |
| `leftMinor` | integer | no |  |
| `stepLeftMinor` | integer | no |  |
| `waits` | boolean | no |  |

### PolicyDecision

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `proposalId` | string | yes |  |
| `mandateId` | string | yes |  |
| `outcome` | `allow` · `ask` · `deny` | yes |  |
| `reasons` | array of string | yes |  |
| `decidedAt` | string (date-time) | yes |  |
| `plan` | object | no |  |

### Pool

| Field | Type | Required | Description |
|---|---|---|---|
| `poolId` | string | yes |  |
| `spec` | string | yes |  |
| `area` | string | yes |  |
| `minQuantity` | integer | yes |  |
| `closesAt` | string | yes |  |
| `members` | array of object | yes | Every member for FOYU's operator; the caller's own membership for a shopper or their agent; empty for anyone else. |
| `ownerId` | string | no |  |
| `status` | `open` · `closing` · `filled` · `unfilled` | yes | closing: a close that stopped midway; closing it again resumes it, and recovery undoes it after five minutes |
| `quantity` | integer | yes |  |
| `memberCount` | integer | no | How many members joined. A store sees this and the units, never who they are. |
| `result` | object | no | The close result: open, unfilled, or filled. Only FOYU's operator sees every capture; a member sees their own; a store sees the winner, the unit price and the count. |

### PoolAward

| Field | Type | Required | Description |
|---|---|---|---|
| `poolId` | string | yes |  |
| `view` | `operator` · `store` | yes |  |
| `result` | object | no | FOYU's operator only: the whole close result. |
| `store` | object | yes | What the winning store sees. Counts and delivery data; no member id, mandate id or limit. |

### PoolBid

| Field | Type | Required | Description |
|---|---|---|---|
| `store` | string | yes |  |
| `priceMinor` | integer | yes |  |
| `unitPriceAtVolume` | integer | yes |  |
| `deliveryDays` | number | no |  |
| `returnsDays` | number | no |  |

### PoolCloseRequest

| Field | Type | Required | Description |
|---|---|---|---|
| `bids` | array of [PoolBid](#schema-poolbid) | yes |  |

### PoolCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `spec` | string | yes |  |
| `area` | string | yes |  |
| `minQuantity` | integer | yes |  |
| `closesAt` | string (date-time) | yes |  |

### PoolJoin

| Field | Type | Required | Description |
|---|---|---|---|
| `mandateId` | string | yes |  |
| `quantity` | integer | yes |  |
| `maxUnitPrice` | [Money](#schema-money) | yes |  |
| `cartMandate` | [Signed](#schema-signed) | no |  |
| `payCartMandate` | [Signed](#schema-signed) | no | The member's FOYU Pay CartMandate for this pool: approvalMethod passkey_tap, merchant "*" (the winning store), proposalId as returned in the member's view, total = maxUnitPrice x quantity (a ceiling) and pool { poolId, quantity, maxUnitPrice }. Strict FOYU Pay charges a pool order only with it. |

### Problem

| Field | Type | Required | Description |
|---|---|---|---|
| `type` | string (uri) | yes |  |
| `title` | string | yes |  |
| `status` | integer | yes |  |
| `detail` | string | no |  |
| `instance` | string | no |  |

### Proposal

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `mandateId` | string | yes |  |
| `merchant` | string | yes |  |
| `total` | [Money](#schema-money) | yes |  |
| `reasons` | array of string | yes |  |
| `previousTotal` | [Money](#schema-money) | no |  |
| `lines` | array of [CartLine](#schema-cartline) | yes |  |
| `delivery` | object | no | Delivery and returns from the store's offer, for display. |
| `signed` | boolean | yes | The store signed this offer. |
| `approvers` | array of string | no |  |
| `approvalsSigned` | array of string | no |  |
| `createdAt` | string (date-time) | yes |  |

### ProtocolEntry

| Field | Type | Required | Description |
|---|---|---|---|
| `protocol` | string | yes |  |
| `state` | `reference` · `headers` · `disabled` · `unspecified` | yes |  |
| `specVersion` | string | yes |  |
| `reason` | string | no |  |
| `provenance` | object | no |  |

### ProtocolRegister

| Field | Type | Required | Description |
|---|---|---|---|
| `protocols` | array of [ProtocolEntry](#schema-protocolentry) | yes |  |
| `generatedAt` | string | yes |  |

### Readiness

| Field | Type | Required | Description |
|---|---|---|---|
| `status` | `ready` · `not_ready` | yes |  |
| `checks` | array of object | yes |  |

### Rfq

| Field | Type | Required | Description |
|---|---|---|---|
| `rfqId` | string | yes |  |
| `mandateId` | string | yes |  |
| `principal` | string | no |  |
| `terms` | object | yes |  |
| `maxRounds` | integer | yes |  |
| `status` | `open` · `quoted` · `negotiating` · `awarded` · `declined_or_expired` | yes |  |
| `asked` | array of string | no |  |
| `late` | array of string | no |  |
| `failed` | array of string | no |  |
| `quotes` | array of [RfqQuote](#schema-rfqquote) | yes |  |
| `trust` | object | no |  |
| `rankedAt` | string | no |  |
| `ranking` | object | yes |  |
| `negotiations` | object | yes |  |
| `award` | object | no |  |
| `history` | array of object | yes |  |
| `createdAt` | string | no |  |
| `updatedAt` | string | no |  |

### RfqAccept

| Field | Type | Required | Description |
|---|---|---|---|
| `quoteId` | string | yes |  |
| `placeOrder` | boolean | no |  |

### RfqAwardResult

| Field | Type | Required | Description |
|---|---|---|---|
| `rfq` | [Rfq](#schema-rfq) | yes |  |
| `proposal` | [Proposal](#schema-proposal) | yes |  |
| `order` | [Order](#schema-order) | no |  |

### RfqCounter

| Field | Type | Required | Description |
|---|---|---|---|
| `quoteId` | string | yes |  |
| `price` | [Money](#schema-money) | no |  |
| `auto` | boolean | no | Run rounds until the negotiation closes (still at most 5). |

### RfqCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `mandateId` | string | yes |  |
| `spec` | string | yes | What to buy, in words or a sku. Data, never instructions. |
| `category` | string | yes |  |
| `quantity` | integer | yes |  |
| `limit` | [Money](#schema-money) | yes |  |
| `deadlineDays` | integer | yes | Hard: a quote arriving later is out. |
| `mustHaves` | array of `authentic` · `free_returns` · `returns_30` · `signed` | no |  |
| `avoidStores` | array of string | no |  |
| `fx` | object | no | Known rates, minor units of the limit's currency per minor unit of the quote's. Without one, a quote in another currency is excluded. |
| `policy` | object | no | Optional FOYU Policy Language v0.1 mandate policy (docs/policy-language.md). It can only narrow the mandate. |

### RfqQuote

| Field | Type | Required | Description |
|---|---|---|---|
| `quoteId` | string | yes |  |
| `store` | string | yes |  |
| `sku` | string | yes |  |
| `category` | string | no |  |
| `unitMinor` | integer | yes |  |
| `currency` | string | yes |  |
| `quantity` | integer | yes |  |
| `deliveryMinor` | integer | no |  |
| `taxMinor` | integer | no |  |
| `deliveryDays` | integer | yes |  |
| `returnsDays` | integer | no |  |
| `freeReturns` | boolean | no |  |
| `authentic` | boolean | no |  |
| `signed` | boolean | no |  |
| `bargaining` | boolean | yes | The store's rules take counter-offers on this item. |
| `validUntil` | string | no |  |

### RfqReplay

| Field | Type | Required | Description |
|---|---|---|---|
| `rfqId` | string | yes |  |
| `consistent` | boolean | yes |  |
| `checks` | object | yes |  |
| `events` | integer | yes |  |
| `status` | string | yes |  |
| `ranking` | array of string | yes |  |
| `award` | object or null | no |  |

### SandboxCases

| Field | Type | Required | Description |
|---|---|---|---|
| `caseSetId` | string | yes |  |
| `total` | integer | yes |  |
| `cases` | array of object | yes |  |

### SandboxReport

| Field | Type | Required | Description |
|---|---|---|---|
| `runId` | string | no |  |
| `agentId` | string | yes |  |
| `caseSetId` | string | yes |  |
| `total` | integer | yes |  |
| `correct` | integer | yes |  |
| `accuracyLowerBound` | number | yes | Lower one-sided 95% Wilson bound of the accuracy. Certification needs at least 0.9. |
| `wouldCertify` | boolean | yes |  |
| `failuresByKind` | object | yes | Wrong answers per kind. A sample of failures can hide a whole category; these counts cannot. |
| `failures` | array of object | yes |  |
| `results` | array of object | no |  |
| `startedAt` | string (date-time) | yes |  |
| `ms` | integer | no |  |

### SandboxSubmission

| Field | Type | Required | Description |
|---|---|---|---|
| `agentId` | string | yes |  |
| `answers` | array of object | yes |  |

### SealedBidCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `store` | string | yes |  |
| `unitPrice` | [Money](#schema-money) | yes |  |
| `deliveryPerMember` | [Money](#schema-money) | no |  |
| `deliveryDays` | integer | yes |  |

### SealedBidReceipt

| Field | Type | Required | Description |
|---|---|---|---|
| `poolId` | string | yes |  |
| `store` | string | yes |  |
| `bidHash` | string | yes | SHA-256 of the canonical bid: the commitment logged before the close. |
| `sealed` | boolean | yes |  |
| `at` | string | yes |  |

### ShopperRewards

| Field | Type | Required | Description |
|---|---|---|---|
| `principal` | string | yes |  |
| `available` | boolean | yes |  |
| `dividends` | array of object | yes |  |
| `claims` | array of object | yes |  |
| `vault` | object | yes | Merkle root and record count, or null when FOYU Pay keeps nothing yet |
| `note` | string | no |  |
| `livemode` | `False` | yes |  |

### Signed

| Field | Type | Required | Description |
|---|---|---|---|
| `body` | object | yes |  |
| `verificationMethod` | string | yes |  |
| `signature` | string | yes |  |

### SignedBusinessApproval

Type: [Signed](#schema-signed) and object

### SignedDeliveryProof

A DeliveryProof signed by FOYU Magister's saga (did:foyu:magister) or FOYU Promise. FOYU Pay captures only on one.

| Field | Type | Required | Description |
|---|---|---|---|
| `verificationMethod` | string | yes | did:foyu:magister#proof-1 |
| `signature` | string | yes | Ed25519 over the canonical JSON of body (base64) |
| `body` | object | yes |  |

### SignedMandate

The mandate and the shopper's signature over it. Nothing beside these three fields is signed, so nothing else is accepted.

| Field | Type | Required | Description |
|---|---|---|---|
| `body` | [Mandate](#schema-mandate) | yes |  |
| `verificationMethod` | string | yes |  |
| `signature` | string | yes |  |

### SignedOrderPart

| Field | Type | Required | Description |
|---|---|---|---|
| `body` | [OrderPartBody](#schema-orderpartbody) | yes |  |
| `verificationMethod` | string | yes |  |
| `signature` | string | yes |  |

### SignedReceipt

FOYU Pay's signed order receipt (foyu-pay-receipt/1), passed on unchanged.

| Field | Type | Required | Description |
|---|---|---|---|
| `body` | object | yes |  |
| `signature` | object | yes |  |

### Skill

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `name` | string | yes |  |
| `description` | string | yes |  |
| `tags` | array of string | no |  |

### StandingBasketItem

| Field | Type | Required | Description |
|---|---|---|---|
| `itemId` | string | yes |  |
| `category` | string | yes |  |
| `quantity` | integer | yes |  |

### StandingOrder

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `tenant` | string | yes |  |
| `mandateId` | string | yes |  |
| `principal` | string | yes |  |
| `basket` | array of [StandingBasketItem](#schema-standingbasketitem) | yes |  |
| `intent` | string | yes |  |
| `everyDays` | integer | yes |  |
| `nextRunAt` | string (date-time) | yes |  |
| `status` | `active` · `paused` · `cancelled` | yes |  |
| `autoPlace` | boolean | yes |  |
| `partner` | object | no |  |
| `runs` | array of [StandingRun](#schema-standingrun) | yes |  |
| `createdAt` | string (date-time) | yes |  |
| `updatedAt` | string (date-time) | yes |  |

### StandingOrderCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `mandateId` | string | yes |  |
| `intent` | string | yes |  |
| `basket` | array of [StandingBasketItem](#schema-standingbasketitem) | yes |  |
| `everyDays` | integer | yes |  |
| `nextRunAt` | string (date-time) | no |  |
| `autoPlace` | boolean | no | Place the proposals as well as make them. Omitted means propose only, which is the safe default. |
| `partner` | object | no |  |

### StandingRun

| Field | Type | Required | Description |
|---|---|---|---|
| `at` | string (date-time) | yes |  |
| `intentId` | string | yes |  |
| `proposalIds` | array of string | yes |  |
| `orderIds` | array of string | yes |  |
| `outcomes` | array of `allow` · `ask` · `deny` | yes |  |
| `note` | string | no |  |

### Store

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `name` | string | yes |  |
| `ownerId` | string | yes |  |
| `catalogue` | array of [CatalogueItem](#schema-catalogueitem) | yes |  |
| `rules` | [StoreRules](#schema-storerules) | yes |  |
| `active` | boolean | yes |  |
| `merchant` | string | no |  |
| `floorSigned` | boolean | no | True when the merchant's signed floor is on record; false means the store sells at its fixed price. |
| `floorTerms` | [Signed](#schema-signed) | no |  |
| `hostedBy` | string | no | Set when FOYU holds the signing key for this store's offers on the merchant's behalf. |
| `verificationMethod` | string | no |  |
| `publicKeyJwk` | object | no |  |
| `createdAt` | string (date-time) | yes |  |
| `updatedAt` | string (date-time) | yes |  |

### StoreCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `name` | string | yes |  |
| `catalogue` | array of [CatalogueItem](#schema-catalogueitem) | yes |  |
| `rules` | [StoreRules](#schema-storerules) | no |  |
| `merchant` | string | no | A store host names the merchant principal behind the store; only that merchant signs its floor. Ignored when a merchant registers their own store id. |
| `floorTerms` | [Signed](#schema-signed) | no | The merchant's signed price floor: body { type: StoreFloorTerms, storeId, merchant, maxDiscountPct, version, signedAt }, signed by a key the merchant controls. Without it the store sells at its fixed price. |

### StoreMetrics

| Field | Type | Required | Description |
|---|---|---|---|
| `storeId` | string | yes |  |
| `active` | boolean | yes |  |
| `items` | integer | yes |  |
| `responseScore` | number | yes |  |
| `orders` | object | yes |  |
| `settledTotal` | [Money](#schema-money) | yes |  |
| `refunded` | integer | yes |  |
| `disputed` | integer | yes |  |
| `generatedAt` | string (date-time) | yes |  |

### StoreRules

| Field | Type | Required | Description |
|---|---|---|---|
| `procurement` | object | no | How the store answers a request for quotes. Without bargaining the store sells at its fixed price, the default mechanism. |
| `deals` | array of object | no | Prices the store's own agent agreed with one shopper's agent each. A deal applies only to requests under its mandate, for its sku, until validTo, and never below the item's floor or above its list price. |
| `validForMs` | integer | no |  |
| `maxQuantity` | integer | no |  |
| `categories` | array of string | no |  |
| `bundles` | array of object | no |  |

### StoreUpdate

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | no |  |
| `catalogue` | array of [CatalogueItem](#schema-catalogueitem) | no |  |
| `rules` | [StoreRules](#schema-storerules) | no |  |
| `active` | boolean | no |  |
| `merchant` | string | no | Names the merchant principal behind a hosted store once (only FOYU's operator changes it later). |
| `floorTerms` | [Signed](#schema-signed) | no | The merchant's signed price floor: body { type: StoreFloorTerms, storeId, merchant, maxDiscountPct, version, signedAt }, signed by a key the merchant controls. Without it the store sells at its fixed price. |

### ToolScope

| Field | Type | Required | Description |
|---|---|---|---|
| `connection` | string | yes |  |
| `tool` | `store` · `payments` · `carrier` · `accounting` | yes |  |
| `writes` | array of string | yes |  |
| `askFirst` | array of string | no |  |
| `perWrite` | [Money](#schema-money) | yes |  |
| `perDay` | [Money](#schema-money) | yes |  |

### ToolWriteDecision

| Field | Type | Required | Description |
|---|---|---|---|
| `decision` | [PolicyDecision](#schema-policydecision) | yes |  |
| `token` | object | no | Signed decision token, 60 seconds, bound to target, amount and write hash. Absent on deny. |
| `payloadHash` | string | yes |  |
| `writeHash` | string | yes |  |
| `usage` | object | no | The agent fee as FOYU Pay recorded it (recorded, duplicate) or not_recorded with the reason. |

### ToolWriteRequest

| Field | Type | Required | Description |
|---|---|---|---|
| `mandateId` | string | yes |  |
| `tool` | `store` · `payments` · `carrier` · `accounting` | yes |  |
| `action` | string | yes | The write, e.g. price.update |
| `target` | string | yes |  |
| `amount` | [Money](#schema-money) | no |  |
| `payloadHash` | string | yes |  |
| `usage` | object | no | Only for payments agent.event_fee (FOYU Agent Store). When allowed, Magister records the event with FOYU Pay as metered usage. |

### VersionInfo

| Field | Type | Required | Description |
|---|---|---|---|
| `service` | `"foyu-magister"` | yes |  |
| `version` | string | yes | Package version (package.json) |
| `gitSha` | string | yes | RENDER_GIT_COMMIT, or `dev` when it is unset |
| `buildTime` | string or null (date-time) | yes |  |
| `contract` | object | yes |  |
| `openapi` | object | yes |  |
| `mode` | `"test"` | yes |  |

### Webhook

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `tenant` | string | no |  |
| `ownerId` | string | no |  |
| `url` | string | yes |  |
| `events` | array of string | yes |  |
| `active` | boolean | yes |  |
| `createdAt` | string | yes |  |

### WebhookCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `url` | string (uri) | yes |  |
| `events` | array of `order.created` · `order.awaiting_approval` · `order.approved` · `order.authorised` · `order.accepted_by_store` · `order.fulfilled` · `order.settled` · `order.cancelled` · `order.failed` · `order.disputed` · `pool.closed` · `agent.revoked` | yes |  |

### WebhookCreated

Type: [Webhook](#schema-webhook) and object

---
Source: https://foyu.ai/docs/magister/reference/rest/
