# REST API

API version 1.0.0 · Pay 1.1.0 · OpenAPI 3.1.0 · [download the OpenAPI file](https://foyu.ai/docs/pay/reference/pay-v1.public.json)

Every route is under `/pay/v1`, apart from the health and version checks. Send your API key as `Authorization: Bearer <key>`; each key carries scopes. Every `POST` needs an `Idempotency-Key` header: a retry with the same key returns the first answer and never creates a second charge. Amounts are integers in minor units. Errors are RFC 9457 problem documents.

The examples set two environment variables: `FOYU_PAY_URL`, your sandbox's address, and `FOYU_PAY_KEY`, your sandbox key (see [Using the API](https://foyu.ai/docs/pay/api/)). Every answer shown is a real answer from the API, recorded by its test suite against the payment partners' test simulators; lists are cut to three items. FOYU's own fee lines and the ledger's postings are left out of the examples. Operator routes are not listed.

## System

Health, version, the OpenAPI file and the public keys that verify Pay's signed records

### Liveness and readiness

GET `/healthz`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Health](#schema-health) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/healthz"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/healthz`, {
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
    f"{os.environ['FOYU_PAY_URL']}/healthz",
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "status": "ok",
  "mode": "test",
  "version": "1.0.0",
  "checks": {
    "database": true,
    "keyDirectory": true
  }
}
```

### Readiness: the database answers and the key directory is loaded (same checks as /healthz)

GET `/readyz`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Health](#schema-health) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/readyz"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/readyz`, {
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
    f"{os.environ['FOYU_PAY_URL']}/readyz",
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "status": "ok",
  "mode": "test",
  "version": "1.0.0",
  "checks": {
    "database": true,
    "keyDirectory": true
  }
}
```

### Git commit, build time, package and API version, pinned contract hash and mode

GET `/v1/version`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Version](#schema-version) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/v1/version"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/v1/version`, {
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
    f"{os.environ['FOYU_PAY_URL']}/v1/version",
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "gitSha": "dev",
  "buildTime": "2026-12-19T06:07:07.785Z",
  "packageVersion": "1.1.0",
  "apiVersion": "1.0.0",
  "contract": {
    "source": "FOYU_POC_Q4_2026 schemas/src/contracts.ts",
    "sourceCommit": "claude/project-thread-divojy",
    "bodySha256": "81a68b74e346c8ed04a9b30c8ce3e73ad62532964fd353fc1791a5e73db8f967"
  },
  "mode": "test"
}
```

### This document

GET `/pay/v1/openapi.json`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [OpenApiDocument](#schema-openapidocument) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/openapi.json"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/openapi.json`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/openapi.json",
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "FOYU Pay",
    "version": "1.0.0",
    "description": "FOYU's zero-custody commerce kernel. TEST MODE ONLY: no live keys, no live money. FOYU sends instructions to a licensed partner; the partner moves the money. Amounts are integers in minor units. Every POST needs an Idempotency-Key. Errors are RFC 9457 problem details.",
    "license": {
      "name": "Proprietary. All rights reserved."
    }
  }
}
```

### Public keys that verify FOYU Pay's signed records (active and retired)

GET `/pay/v1/keys`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [SigningKeyList](#schema-signingkeylist) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/keys"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/keys`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/keys",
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
      "kid": "pay-anchor-dev-1",
      "algorithm": "Ed25519",
      "publicKeyPem": "-----BEGIN PUBLIC KEY-----\nMCowBQYDK2VwAyEAiyTutI8kJvJIcKOwbokFzxToZ8JtBmTKq61FlA+jZi8=\n-----END PUBLIC KEY-----\n",
      "status": "active",
      "notBefore": "2026-12-20T06:18:04.119Z"
    }
  ]
}
```

## Charges

Fee quotes and charges: Pay tells the licensed partner to authorise, after checking the mandate and the policy decision

### Preview every fee before authorisation

POST `/pay/v1/fee-quotes`

**Scopes:** `charges:write` or `charges:read`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [FeeQuoteRequest](#schema-feequoterequest):

`merchant` string · required
`total` [Money](#schema-money) · required
`dividendMinor` integer · optional Result Dividend the shopper will use: the total is after the cut, and FOYU's fee is cut by the same amount
`shopperCurrency` string · optional The shopper pays in this currency; the quote shows the mid rate and the disclosed 0.8% spread

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [FeeQuoteResult](#schema-feequoteresult) |
| default | Problem | [Problem](#schema-problem) |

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

### List this tenant's charges

GET `/pay/v1/charges`

**Scopes:** `charges:read` or `charges:write`

Parameters

`status` string · query · optional Comma-separated statuses
`limit` integer · query · optional Page size (default 100)

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [ChargeList](#schema-chargelist) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/charges" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/charges`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/charges",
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
    {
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
  ],
  "hasMore": false
}
```

### Instruct the partner to authorise a charge

POST `/pay/v1/charges`

**Scopes:** `charges:write`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [ChargeCreate](#schema-chargecreate):

`mandateId` string · required
`policyDecisionId` string · required
`proposalId` string · required
`merchant` string · required
`total` [Money](#schema-money) · required
`shopperApprovedAt` string (date-time) · optional
`orderId` string · optional
`cartHash` string · optional
`credential` [AgentPaymentCredential](#schema-agentpaymentcredential) · optional
`idempotencyKey` string · optional Optional; must equal the Idempotency-Key header
`redeemDividend` object · optional Use one Result Dividend grant: the total is already cut by amountMinor, and FOYU's fee is cut by the same amount. Only the shopper who signed the cart may use it.

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Replay of an earlier request with the same Idempotency-Key | [ChargeCreated](#schema-chargecreated) |
| 201 | OK | [ChargeCreated](#schema-chargecreated) |
| default | Problem | [Problem](#schema-problem) |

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

### Get a charge

GET `/pay/v1/charges/{id}`

**Scopes:** `charges:read` or `charges:write`

Parameters

`id` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Charge](#schema-charge) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/charges/pi_641dba386a62510530b6" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/charges/pi_641dba386a62510530b6`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/charges/pi_641dba386a62510530b6",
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
  "id": "pi_641dba386a62510530b6",
  "status": "captured",
  "chargeId": "pi_sim_0370a4c84f284389bd94",
  "partner": "stripe-connect",
  "mandateId": "im_83ebfadd-262",
  "proposalId": "prop_a12057ec-bd8",
  "orderId": "ord_e5da119a-633",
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
    "quotedAt": "2026-12-20T06:17:58.934Z",
    "collection": "application_fee",
    "shopperTotalMinor": 15900
  },
  "receiptId": "rcpt_641dba386a62510530b6",
  "hold": {
    "poolId": "pool_8fcbcf26fe15d23ad248",
    "expiresAt": "2026-12-22T06:17:58.917Z",
    "releaseOn": "pool_fill"
  },
  "updatedAt": "2026-12-20T06:17:58.990Z",
  "livemode": false
}
```

### After 3-D Secure: ask the partner whether the shopper finished

POST `/pay/v1/charges/{id}/confirm`

**Scopes:** `charges:write`

Parameters

`id` string · path · required
`Idempotency-Key` string · header · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Charge](#schema-charge) |
| default | Problem | [Problem](#schema-problem) |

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

## Captures

Take the money for an authorised charge

### Capture an authorised charge

POST `/pay/v1/charges/{id}/capture`

**Scopes:** `charges:write`

Parameters

`id` string · path · required
`Idempotency-Key` string · header · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Charge](#schema-charge) |
| default | Problem | [Problem](#schema-problem) |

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

## Voids

Release an authorisation without taking the money

### Void an authorisation

POST `/pay/v1/charges/{id}/void`

**Scopes:** `charges:write`

Parameters

`id` string · path · required
`Idempotency-Key` string · header · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Charge](#schema-charge) |
| default | Problem | [Problem](#schema-problem) |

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

## Refunds

Give back all or part of a captured charge

### Refund all or part of a captured charge

POST `/pay/v1/refunds`

**Scopes:** `refunds:write`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [RefundCreate](#schema-refundcreate):

`chargeId` string · required FOYU instruction id
`amountMinor` integer · optional Leave out for the whole remaining amount

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Charge](#schema-charge) |
| default | Problem | [Problem](#schema-problem) |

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

## Returns

Return or exchange order lines

### Returns and exchanges on a charge, with its order lines

GET `/pay/v1/charges/{id}/returns`

**Scopes:** `charges:read` or `charges:write` or `refunds:write`

Parameters

`id` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [ReturnList](#schema-returnlist) |
| default | Problem | [Problem](#schema-problem) |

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

### Return lines of a captured charge: refund their value less any restocking fee

POST `/pay/v1/charges/{id}/returns`

**Scopes:** `refunds:write`

Parameters

`id` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [ReturnCreate](#schema-returncreate):

`lines` array of [ReturnLine](#schema-returnline) · required
`orderLines` array of [OrderLine](#schema-orderline) · optional
`reason` [ReturnReason](#schema-returnreason) · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Replay of an earlier request with the same Idempotency-Key | [ReturnResult](#schema-returnresult) |
| 201 | OK | [ReturnResult](#schema-returnresult) |
| default | Problem | [Problem](#schema-problem) |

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

### Exchange lines: charge the replacement under the same mandate, then refund the lines (needs refunds:write and charges:write)

POST `/pay/v1/charges/{id}/exchanges`

**Scopes:** `refunds:write`

Parameters

`id` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [ExchangeCreate](#schema-exchangecreate):

`lines` array of [ReturnLine](#schema-returnline) · required
`orderLines` array of [OrderLine](#schema-orderline) · optional
`reason` [ReturnReason](#schema-returnreason) · required
`replacement` [ChargeCreate](#schema-chargecreate) · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Replay of an earlier request with the same Idempotency-Key | [ExchangeResult](#schema-exchangeresult) |
| 201 | OK | [ExchangeResult](#schema-exchangeresult) |
| default | Problem | [Problem](#schema-problem) |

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

## Disputes

Chargebacks and inquiries, with the evidence pack Pay builds

### Disputes on this tenant's charges

GET `/pay/v1/disputes`

**Scopes:** `disputes:read` or `charges:read`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [DisputeList](#schema-disputelist) |
| default | Problem | [Problem](#schema-problem) |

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

### Get a dispute by its partner id

GET `/pay/v1/disputes/{id}`

**Scopes:** `disputes:read` or `charges:read`

Parameters

`id` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Dispute](#schema-dispute) |
| default | Problem | [Problem](#schema-problem) |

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

### Preview the evidence pack FOYU would send for this dispute

GET `/pay/v1/disputes/{id}/evidence-pack`

**Scopes:** `disputes:read` or `disputes:write`

Parameters

`id` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [EvidencePack](#schema-evidencepack) |
| default | Problem | [Problem](#schema-problem) |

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

### Build the evidence pack and submit it through the partner's dispute API now

POST `/pay/v1/disputes/{id}/evidence`

**Scopes:** `disputes:write`

Parameters

`id` string · path · required
`Idempotency-Key` string · header · required

Request body

[DisputeSubmission](#schema-disputesubmission)

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [DeskAction](#schema-deskaction) |
| default | Problem | [Problem](#schema-problem) |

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

## Receipts

What was asked, decided, charged and refunded for one order, signed

### Signed receipt of a completed order: what was asked, decided, charged and refunded, with its ledger entry hashes

GET `/pay/v1/receipts/{id}/signed`

**Scopes:** `charges:read` or `receipts:read`

Parameters

`id` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [SignedReceipt](#schema-signedreceipt) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/receipts/pi_9f3e0d529e62a143b5b1/signed" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/receipts/pi_9f3e0d529e62a143b5b1/signed`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/receipts/pi_9f3e0d529e62a143b5b1/signed",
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
  "body": {
    "format": "foyu-pay-receipt/1",
    "id": "srcpt_27ad011d09af8db76fe0",
    "instructionId": "pi_9f3e0d529e62a143b5b1",
    "issuer": "foyu-pay",
    "mode": "test",
    "issuedAt": "2026-12-20T06:18:32.949Z",
    "asOf": "2026-12-20T06:18:32.945Z",
    "asked": {
      "mandateId": "im_58c8a3a0-108",
      "proposalId": "prop_bdeb221a-97e",
      "cartMandateId": "cm_e272bd96-63b",
      "principal": "did:foyu:shopper:demo",
      "agent": "did:foyu:agent:demo",
      "orderId": "ord_203007c6-429",
      "cartHash": "3d2661dedab5e3aa929157615562031a4e0a6c5d2f5116ccbd4b6380bad227dd"
    },
    "decided": {
      "policyDecisionId": "pd_de8fba8515f8d2a13648",
      "outcome": "ask",
      "decidedAt": "2026-12-20T06:18:32.863Z",
      "merchant": "demo-shoes",
      "total": {
        "currency": "SGD",
        "amountMinor": 15900
      },
      "lines": [
        {
          "label": "Merchant receives",
          "party": "merchant",
          "amountMinor": 14546
        },
        {
          "label": "Card processing (merchant's own contract)",
          "party": "card_processing",
          "amountMinor": 559
        },
        {
          "label": "FOYU platform fee",
          "party": "foyu",
          "amountMinor": 556
        }
      ],
      "reasons": [],
      "preAuthorisationReceiptHash": "92a6365151bbc946f6a47df68158c2bb1ecc97ecb858a295bbf5dcfd42a7a4a0"
    },
    "charged": {
      "status": "captured",
      "partner": "stripe-connect",
      "chargeId": "pi_sim_2b16173c9361479c955a",
      "capturedMinor": 15900,
      "currency": "SGD",
      "authorisedAt": "2026-12-20T06:18:32.891Z",
      "capturedAt": "2026-12-20T06:18:32.931Z"
    },
    "refunded": {
      "refundedMinor": 0,
      "refunds": [],
      "returns": []
    },
    "ledger": {
      "entries": [
        {
          "seq": 1,
          "id": "je_1bb7bbf5ded1ad25097e",
          "event": "authorisation",
          "hash": "cdd99d79b2bf43f9a74e8de6aa85192eb0456e6319da3b63bf4cb22fa7f1b091"
        },
        {
          "seq": 2,
          "id": "je_899f7b7c31c0da7dbdc9",
          "event": "capture_partner_originated",
          "hash": "86957644f360dea6f323de0e046b14393fd98db65da01cb5e4471f1c0d1b8984"
        }
      ]
    }
  },
  "signature": {
    "alg": "EdDSA",
    "kid": "pay-anchor-dev-1",
    "sig": "wXBQn1-LwCg6tJkCrNVEsBD40Qz35CJ_md2B0ZYvxueV1tpoueUAAfecjDMksIgh7JZvtGbB7e8BMlieXR9zAg"
  }
}
```

### FOYU Pay's own signed part of the order file: what was captured and given back for this order and cart

GET `/pay/v1/receipts/{id}/order-part`

**Scopes:** `charges:read` or `receipts:read`

Parameters

`id` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [SignedOrderPart](#schema-signedorderpart) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/receipts/pi_fbab0a3f990ae050c342/order-part" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/receipts/pi_fbab0a3f990ae050c342/order-part`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/receipts/pi_fbab0a3f990ae050c342/order-part",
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
  "body": {
    "format": "foyu-order-part/1",
    "orderId": "ord_f2418569-ac7",
    "cartHash": "382913508910c320fc0e158984e29c2ea5bfba9af2d6aa1b38b4ec83ba879ce6",
    "party": "pay",
    "by": "did:foyu:svc:pay",
    "says": "paid",
    "at": "2026-12-23T09:49:24.599Z",
    "ref": "pi_fbab0a3f990ae050c342",
    "capturedMinor": 15900,
    "refundedMinor": 0
  },
  "verificationMethod": "did:foyu:svc:pay#pay-anchor-dev-1",
  "signature": "mQRFIO/x5hXmb70vIGrzstuGqNUEOCizGmUElf2QB8iTkiKPnkHOQrSk+RCjZukRjHhx3wgQU4XiF7lLBVfRDw=="
}
```

### Get the receipt of a charge (by receipt or charge id)

GET `/pay/v1/receipts/{id}`

**Scopes:** `charges:read` or `receipts:read`

Parameters

`id` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Receipt](#schema-receipt) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/receipts/pi_bc7b732242c5d51628a8" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/receipts/pi_bc7b732242c5d51628a8`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/receipts/pi_bc7b732242c5d51628a8",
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
  "id": "rcpt_bc7b732242c5d51628a8",
  "lines": [
    {
      "label": "Merchant receives",
      "party": "merchant",
      "amountMinor": 14546
    },
    {
      "label": "Card processing (merchant's own contract)",
      "party": "card_processing",
      "amountMinor": 559
    },
    {
      "label": "FOYU platform fee",
      "party": "foyu",
      "amountMinor": 556
    }
  ],
  "total": {
    "currency": "SGD",
    "amountMinor": 15900
  },
  "reasons": [],
  "issuedAt": "2026-12-20T06:18:03.551Z",
  "merchant": "demo-shoes",
  "mandateId": "im_5a54524c-25f",
  "proposalId": "prop_246cd8c1-095",
  "partnerMode": "test",
  "cartMandateId": "cm_b27476a6-7af",
  "instructionId": "pi_bc7b732242c5d51628a8",
  "policyDecisionId": "pd_064623da7597a7f2661a",
  "hash": "cef079ebd954c9ba0933e71301a473d3dfabc5bfcc2a2c9b78cd5fd0ec862c3b"
}
```

## Ledger

Ledger entries, Merkle proofs and the daily signed anchors

### Ledger entries for this tenant's mandates

GET `/pay/v1/ledger`

**Scopes:** `ledger:read`

Parameters

`afterSeq` integer · query · optional Only entries after this sequence number
`mandateId` string · query · optional Only this mandate

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [LedgerPage](#schema-ledgerpage) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/ledger" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/ledger`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/ledger",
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
  "entries": [
    {
      "at": "2026-12-20T06:18:03.564Z",
      "id": "je_d72f77ddfc3ebdf52f0a",
      "seq": 1,
      "hash": "9eb973dae726c1a093c32752834abed8a01f86fedbcb160feac443ca8dd00136",
      "event": "authorisation",
      "currency": "SGD",
      "prevHash": "0000000000000000000000000000000000000000000000000000000000000000",
      "mandateId": "im_5a54524c-25f",
      "idempotencyKey": "foyu-shopper-app:order-1:auth"
    },
    {
      "at": "2026-12-20T06:18:03.624Z",
      "id": "je_3f3f6a9bddfdca669239",
      "seq": 2,
      "hash": "e1265fb2b6ff81c2436c4519e3b0849a063d039b4a4b7d657a16d7ed0cf99f8a",
      "event": "capture_partner_originated",
      "currency": "SGD",
      "prevHash": "9eb973dae726c1a093c32752834abed8a01f86fedbcb160feac443ca8dd00136",
      "mandateId": "im_5a54524c-25f",
      "idempotencyKey": "foyu-shopper-app:order-1:capture"
    },
    {
      "at": "2026-12-20T06:18:03.632Z",
      "id": "je_c33f3564e7f48e5cb33c",
      "seq": 3,
      "hash": "63663cf41309d7d26c12dec632b3d4f9f6f286d2937168ecfda57780099f9513",
      "event": "dividend_granted",
      "currency": "SGD",
      "prevHash": "e1265fb2b6ff81c2436c4519e3b0849a063d039b4a4b7d657a16d7ed0cf99f8a",
      "mandateId": "im_5a54524c-25f",
      "idempotencyKey": "dividend:dvd_4cbb219d3adeb6d26257:1"
    }
  ],
  "head": "2aefd98013a62519c3fb4bad6ce21c19cfa92d8d749a199e991b28f8c07df07b",
  "chainIntact": true
}
```

### Merkle inclusion proof of a ledger entry in its day's root

GET `/pay/v1/ledger/entries/{id}/proof`

**Scopes:** `ledger:read`

Parameters

`id` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [MerkleProof](#schema-merkleproof) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/ledger/entries/je_3f3f6a9bddfdca669239/proof" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/ledger/entries/je_3f3f6a9bddfdca669239/proof`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/ledger/entries/je_3f3f6a9bddfdca669239/proof",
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
  "entry": {
    "at": "2026-12-20T06:18:03.624Z",
    "id": "je_3f3f6a9bddfdca669239",
    "seq": 2,
    "hash": "e1265fb2b6ff81c2436c4519e3b0849a063d039b4a4b7d657a16d7ed0cf99f8a",
    "event": "capture_partner_originated",
    "currency": "SGD",
    "prevHash": "9eb973dae726c1a093c32752834abed8a01f86fedbcb160feac443ca8dd00136",
    "mandateId": "im_5a54524c-25f",
    "idempotencyKey": "foyu-shopper-app:order-1:capture"
  },
  "leaf": "e1265fb2b6ff81c2436c4519e3b0849a063d039b4a4b7d657a16d7ed0cf99f8a",
  "proof": [
    {
      "sibling": "9eb973dae726c1a093c32752834abed8a01f86fedbcb160feac443ca8dd00136",
      "side": "left"
    },
    {
      "sibling": "86b2e1a55d228dc07a6e02f237fdf4b39a570575080ae586024a901da400d5c9",
      "side": "right"
    },
    {
      "sibling": "2aefd98013a62519c3fb4bad6ce21c19cfa92d8d749a199e991b28f8c07df07b",
      "side": "right"
    }
  ],
  "root": "3b54b39f993316dd3e3a04ce8b2e92c729e70ab1b983bdf25a4bf0b2bad1d106",
  "day": "2026-12-20",
  "count": 5
}
```

### Daily signed Merkle anchors of the ledger, in chain order

GET `/pay/v1/ledger/anchors`

**Scopes:** `reports:read`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [LedgerAnchorList](#schema-ledgeranchorlist) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/ledger/anchors" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/ledger/anchors`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/ledger/anchors",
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
      "day": "2026-12-20",
      "kid": "anchor-dev",
      "root": "18f3beda6290f5c539b5f67f8bfa6dfcc6ee876d6a8236159c3fc8e8b5d477b5",
      "count": 3,
      "lastSeq": 3,
      "firstSeq": 1,
      "signedAt": "2026-12-21T06:18:17.312Z",
      "chainHead": "3894d6887e520ede6c74d9acdf5fc0c3c9889b25cc71b88c1cc605409870e656",
      "publicKeyPem": "-----BEGIN PUBLIC KEY-----\nMCowBQYDK2VwAyEAZlRnox8ZPcKpphyse+Y/QkEKe9Y3bIc1zbXxJR2W06k=\n-----END PUBLIC KEY-----\n",
      "signatureB64": "Y8JNyi06Dmd4ArTxr/lp1T0Xu/BA4dZA/7nUvaQhHZ6fibmiDbKwtmwolWnitbei4UktCds6K99YjkQVrte6Dg==",
      "prevAnchorHash": "0000000000000000000000000000000000000000000000000000000000000000"
    }
  ],
  "auditOk": true
}
```

## Webhooks

Signed events sent to your endpoint, and the same events as a list

### List webhook endpoints

GET `/pay/v1/webhook-endpoints`

**Scopes:** `webhooks:write` or `webhooks:read`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [WebhookEndpointList](#schema-webhookendpointlist) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/webhook-endpoints" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/webhook-endpoints`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/webhook-endpoints",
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

### Register an https endpoint for events (the secret is shown once)

POST `/pay/v1/webhook-endpoints`

**Scopes:** `webhooks:write`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [WebhookEndpointCreate](#schema-webhookendpointcreate):

`url` string (uri) · required
`events` array of string · optional Event types, or ["*"]

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Replay of an earlier request with the same Idempotency-Key | [WebhookEndpoint](#schema-webhookendpoint) |
| 201 | OK | [WebhookEndpoint](#schema-webhookendpoint) |
| default | Problem | [Problem](#schema-problem) |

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

### Disable a webhook endpoint

DELETE `/pay/v1/webhook-endpoints/{id}`

**Scopes:** `webhooks:write`

Parameters

`id` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [WebhookEndpoint](#schema-webhookendpoint) |
| default | Problem | [Problem](#schema-problem) |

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

### Events for this tenant (the same ones webhooks deliver)

GET `/pay/v1/events`

**Scopes:** `webhooks:read` or `webhooks:write` or `charges:read`

Parameters

`after` string · query · optional Event id to start after

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [EventList](#schema-eventlist) |
| default | Problem | [Problem](#schema-problem) |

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

## Pay-on-Proof

Capture on a signed delivery proof, refund when the goods do not arrive

### Apply a signed delivery proof: capture on shipment, refund on non-delivery

POST `/pay/v1/proofs`

**Scopes:** `proofs:write`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [SignedDeliveryProof](#schema-signeddeliveryproof):

`body` [DeliveryProof](#schema-deliveryproof) · required
`verificationMethod` string · required did:foyu:promise#k1 or did:foyu:magister#k1
`signature` string · required Ed25519 over the canonical JSON of body (base64)

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [ProofResult](#schema-proofresult) |
| default | Problem | [Problem](#schema-problem) |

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

### Re-authorise a held charge as a merchant-initiated transaction under its mandate

POST `/pay/v1/charges/{id}/reauthorise`

**Scopes:** `charges:write`

Parameters

`id` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [ReauthoriseRequest](#schema-reauthoriserequest):

`reason` string · optional

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Charge](#schema-charge) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/charges/pi_b4d4b2ac9a42fca6f76c/reauthorise" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"reason":"parcel delayed"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/charges/pi_b4d4b2ac9a42fca6f76c/reauthorise`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "reason": "parcel delayed"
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/charges/pi_b4d4b2ac9a42fca6f76c/reauthorise",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "reason": "parcel delayed",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "id": "pi_b4d4b2ac9a42fca6f76c",
  "status": "authorised",
  "chargeId": "pi_sim_d3c65c1342894e8293fc",
  "partner": "stripe-connect",
  "mandateId": "im_demo_standing",
  "proposalId": "prop_3b9c5fc4-98d",
  "orderId": "ord_04449b9e-9f0",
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
    "quotedAt": "2026-12-20T06:17:45.307Z",
    "collection": "application_fee",
    "shopperTotalMinor": 15900
  },
  "receiptId": "rcpt_b4d4b2ac9a42fca6f76c",
  "hold": {
    "expiresAt": "2026-12-27T06:17:45.344Z",
    "releaseOn": "shipment"
  },
  "updatedAt": "2026-12-20T06:17:45.344Z",
  "livemode": false
}
```

## Pools

Group orders that capture when the pool fills

### Pools this tenant opened

GET `/pay/v1/pools`

**Scopes:** `pools:write` or `pools:read`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [PoolList](#schema-poollist) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/pools" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/pools`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/pools",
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

### Open a pool: members authorise on join, capture on fill, void on expiry (not used by FOYU Magister pools, which hold each member's own charge)

POST `/pay/v1/pools`

**Scopes:** `pools:write`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [PoolCreate](#schema-poolcreate):

`merchant` string · required
`currency` string · required ISO 4217
`title` string · optional
`targetMembers` integer · required Fills at this many members
`expiresAt` string (date-time) · required Must fall inside a card authorisation's life

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Replay of an earlier request with the same Idempotency-Key | [Pool](#schema-pool) |
| 201 | OK | [Pool](#schema-pool) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/pools" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"merchant":"demo-shoes","currency":"SGD","targetMembers":2,"expiresAt":"2026-12-22T06:17:58.917Z","title":"Trail shoes group buy"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/pools`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "merchant": "demo-shoes",
    "currency": "SGD",
    "targetMembers": 2,
    "expiresAt": "2026-12-22T06:17:58.917Z",
    "title": "Trail shoes group buy"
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/pools",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "merchant": "demo-shoes",
        "currency": "SGD",
        "targetMembers": 2,
        "expiresAt": "2026-12-22T06:17:58.917Z",
        "title": "Trail shoes group buy",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `201`

```json
{
  "id": "pool_8fcbcf26fe15d23ad248",
  "merchant": "demo-shoes",
  "currency": "SGD",
  "title": "Trail shoes group buy",
  "targetMembers": 2,
  "createdAt": "2026-12-20T06:17:58.920Z",
  "expiresAt": "2026-12-22T06:17:58.917Z",
  "status": "open",
  "members": []
}
```

### Get a pool

GET `/pay/v1/pools/{id}`

**Scopes:** `pools:write` or `pools:read` or `charges:write`

Parameters

`id` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Pool](#schema-pool) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/pools/pool_8a3f20537ffe9aa242c9" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/pools/pool_8a3f20537ffe9aa242c9`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/pools/pool_8a3f20537ffe9aa242c9",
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
  "id": "pool_8a3f20537ffe9aa242c9",
  "title": "Group buy",
  "status": "expired",
  "members": [
    {
      "state": "voided",
      "joinedAt": "2026-12-20T06:18:00.789Z",
      "amountMinor": 15900,
      "instructionId": "pi_22dd44ce06e8d11326e0"
    }
  ],
  "closedAt": "2026-12-22T06:18:00.792Z",
  "currency": "SGD",
  "merchant": "demo-shoes",
  "createdAt": "2026-12-20T06:18:00.763Z",
  "expiresAt": "2026-12-21T06:18:00.760Z",
  "targetMembers": 3
}
```

### Join a pool with an authorised charge (not used by FOYU Magister pools)

POST `/pay/v1/pools/{id}/members`

**Scopes:** `charges:write`

Parameters

`id` string · path · required
`Idempotency-Key` string · header · required

Request body

An object of type [PoolJoin](#schema-pooljoin):

`chargeId` string · required An authorised FOYU charge at the pool's merchant

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Pool](#schema-pool) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/pools/pool_8fcbcf26fe15d23ad248/members" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"chargeId":"pi_4a5c572df62dfe693c52"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/pools/pool_8fcbcf26fe15d23ad248/members`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "chargeId": "pi_4a5c572df62dfe693c52"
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/pools/pool_8fcbcf26fe15d23ad248/members",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "chargeId": "pi_4a5c572df62dfe693c52",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `200`

```json
{
  "id": "pool_8fcbcf26fe15d23ad248",
  "title": "Trail shoes group buy",
  "status": "filled",
  "members": [
    {
      "state": "captured",
      "joinedAt": "2026-12-20T06:17:58.973Z",
      "amountMinor": 15900,
      "instructionId": "pi_641dba386a62510530b6"
    },
    {
      "state": "captured",
      "joinedAt": "2026-12-20T06:17:58.988Z",
      "amountMinor": 15900,
      "instructionId": "pi_4a5c572df62dfe693c52"
    }
  ],
  "closedAt": "2026-12-20T06:17:58.989Z",
  "currency": "SGD",
  "merchant": "demo-shoes",
  "createdAt": "2026-12-20T06:17:58.920Z",
  "expiresAt": "2026-12-22T06:17:58.917Z",
  "targetMembers": 2
}
```

## Shopper

Mandate Wallet, Result Dividend, Price-Guard, Auto-Claims and Commerce Vault for one shopper

### Mandate Wallet: mandates, orders, dividend grants and claims (no balance)

GET `/pay/v1/wallet`

**Scopes:** `wallet:read`

Parameters

`principal` string · query · optional The shopper (FOYU ID principal) whose records to show; must have ordered through this key

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Wallet](#schema-wallet) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/wallet?principal=did:foyu:shopper:demo" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/wallet?principal=did:foyu:shopper:demo`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/wallet?principal=did:foyu:shopper:demo",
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
  "principal": "did:foyu:shopper:demo",
  "mandates": [
    {
      "id": "im_wallet",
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
      "validFrom": "2026-12-19T06:17:58.068Z",
      "validTo": "2027-12-20T06:17:58.068Z",
      "revoked": false,
      "spentMinor": {
        "SGD": 20000
      },
      "orders": 2
    }
  ],
  "orders": [
    {
      "id": "pi_7c7893a1f5421fff5248",
      "merchant": "demo-grocer",
      "total": {
        "currency": "SGD",
        "amountMinor": 20000
      },
      "status": "captured",
      "refundedMinor": 0,
      "mandateId": "im_wallet",
      "receiptId": "rcpt_7c7893a1f5421fff5248",
      "orderId": "ord_52c64e58-905",
      "updatedAt": "2026-12-20T06:17:58.113Z"
    },
    {
      "id": "pi_c9884e7d433e1082b806",
      "merchant": "demo-grocer",
      "total": {
        "currency": "SGD",
        "amountMinor": 3000
      },
      "status": "authorised",
      "refundedMinor": 0,
      "mandateId": "im_wallet",
      "receiptId": "rcpt_c9884e7d433e1082b806",
      "orderId": "ord_d4c50d79-931",
      "updatedAt": "2026-12-20T06:17:58.126Z"
    }
  ],
  "dividends": [
    {
      "id": "dvd_73516c6f4455a859dbce",
      "state": "available",
      "history": [
        {
          "at": "2026-12-20T06:17:58.108Z",
          "what": "granted",
          "amountMinor": 150,
          "instructionId": "pi_7c7893a1f5421fff5248"
        }
      ],
      "currency": "SGD",
      "expiresAt": "2027-12-20T06:17:58.108Z",
      "grantedAt": "2026-12-20T06:17:58.108Z",
      "principal": "did:foyu:shopper:demo",
      "usedMinor": 0,
      "adjustments": 1,
      "amountMinor": 150,
      "sourceInstructionId": "pi_7c7893a1f5421fff5248"
    }
  ],
  "claims": [],
  "note": "FOYU holds no money for you. Your card is charged by the licensed payment partner; Result Dividends are price cuts on a later order, never cash.",
  "livemode": false
}
```

### Result Dividend grants, one by one (never a total)

GET `/pay/v1/dividends`

**Scopes:** `wallet:read`

Parameters

`principal` string · query · optional The shopper (FOYU ID principal) whose records to show; must have ordered through this key

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [DividendList](#schema-dividendlist) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/dividends?principal=did:foyu:shopper:demo" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/dividends?principal=did:foyu:shopper:demo`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/dividends?principal=did:foyu:shopper:demo",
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
      "id": "dvd_69c152fdfcb9b59a74de",
      "state": "available",
      "history": [
        {
          "at": "2026-12-20T06:17:52.754Z",
          "what": "granted",
          "amountMinor": 150,
          "instructionId": "pi_3e774dcbb4c5af2fca40"
        },
        {
          "at": "2026-12-20T06:17:52.778Z",
          "what": "reserved",
          "amountMinor": 0,
          "instructionId": "pi_1c55685d4a30f154abcd"
        },
        {
          "at": "2026-12-20T06:17:52.811Z",
          "what": "redeemed as a cut in price and fee",
          "amountMinor": -100,
          "instructionId": "pi_1c55685d4a30f154abcd"
        }
      ],
      "currency": "SGD",
      "expiresAt": "2027-12-20T06:17:52.754Z",
      "grantedAt": "2026-12-20T06:17:52.754Z",
      "principal": "did:foyu:shopper:demo",
      "usedMinor": 100,
      "adjustments": 1,
      "amountMinor": 50,
      "sourceInstructionId": "pi_3e774dcbb4c5af2fca40"
    },
    {
      "id": "dvd_1a4140beddeb58ac1e83",
      "state": "available",
      "history": [
        {
          "at": "2026-12-20T06:17:52.815Z",
          "what": "granted",
          "amountMinor": 60,
          "instructionId": "pi_1c55685d4a30f154abcd"
        }
      ],
      "currency": "SGD",
      "expiresAt": "2027-12-20T06:17:52.815Z",
      "grantedAt": "2026-12-20T06:17:52.815Z",
      "principal": "did:foyu:shopper:demo",
      "usedMinor": 0,
      "adjustments": 1,
      "amountMinor": 60,
      "sourceInstructionId": "pi_1c55685d4a30f154abcd"
    }
  ],
  "note": "Each grant is a price cut on a later order with any FOYU merchant in the same currency. Never cash."
}
```

### Price-Guard: a Magister-signed lower price refunds the difference automatically

POST `/pay/v1/price-observations`

**Scopes:** `prices:write`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [SignedPriceObservation](#schema-signedpriceobservation):

`body` [PriceObservation](#schema-priceobservation) · required
`verificationMethod` string · required did:foyu:magister#k1
`signature` string · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [ClaimList](#schema-claimlist) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/price-observations" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"body":{"id":"po_8500_s","merchant":"demo-shoes","sku":"SHOE-42","currency":"SGD","unitPriceMinor":8500,"observedAt":"2026-12-20T06:18:00.093Z"},"verificationMethod":"did:foyu:magister#k1","signature":"z6XIO81EIll7XFvG5VknR156aSiYe175IlJeW1sgfrUSjnSHXTGG5x3nzZ8yJUoA9k7Nmn5cnl3o6DN4QzIOAg=="}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/price-observations`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "body": {
      "id": "po_8500_s",
      "merchant": "demo-shoes",
      "sku": "SHOE-42",
      "currency": "SGD",
      "unitPriceMinor": 8500,
      "observedAt": "2026-12-20T06:18:00.093Z"
    },
    "verificationMethod": "did:foyu:magister#k1",
    "signature": "z6XIO81EIll7XFvG5VknR156aSiYe175IlJeW1sgfrUSjnSHXTGG5x3nzZ8yJUoA9k7Nmn5cnl3o6DN4QzIOAg=="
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/price-observations",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "body": {
            "id": "po_8500_s",
            "merchant": "demo-shoes",
            "sku": "SHOE-42",
            "currency": "SGD",
            "unitPriceMinor": 8500,
            "observedAt": "2026-12-20T06:18:00.093Z",
        },
        "verificationMethod": "did:foyu:magister#k1",
        "signature": "z6XIO81EIll7XFvG5VknR156aSiYe175IlJeW1sgfrUSjnSHXTGG5x3nzZ8yJUoA9k7Nmn5cnl3o6DN4QzIOAg==",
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
      "id": "clm_34929ba0aad5b4a9d0e2",
      "sku": "SHOE-42",
      "why": "demo-shoes sold SHOE-42 for 8500 (you paid 10000) within 14 days: the difference is refunded by the merchant",
      "kind": "price_drop",
      "state": "paid",
      "steps": [
        {
          "at": "2026-12-20T06:18:00.049Z",
          "evidence": "po_9000_s",
          "amountMinor": 2000,
          "idempotencyKey": "claim:clm_34929ba0aad5b4a9d0e2:1"
        },
        {
          "at": "2026-12-20T06:18:00.096Z",
          "amountMinor": 1000,
          "idempotencyKey": "claim:clm_34929ba0aad5b4a9d0e2:2",
          "evidence": "po_8500_s"
        }
      ],
      "currency": "SGD",
      "evidence": [
        "po_9000_s",
        "po_9500_s",
        "po_8500_s"
      ],
      "merchant": "demo-shoes",
      "openedAt": "2026-12-20T06:18:00.049Z",
      "paidMinor": 3000,
      "principal": "did:foyu:shopper:demo",
      "updatedAt": "2026-12-20T06:18:00.096Z",
      "instructionId": "pi_00080dd166b68a826ca3"
    }
  ]
}
```

### Auto-Claims paid for the shopper (price drops, non-delivery, partial delivery)

GET `/pay/v1/claims`

**Scopes:** `claims:read`

Parameters

`principal` string · query · optional The shopper (FOYU ID principal) whose records to show; must have ordered through this key

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [ClaimList](#schema-claimlist) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/claims?principal=did:foyu:shopper:demo" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/claims?principal=did:foyu:shopper:demo`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/claims?principal=did:foyu:shopper:demo",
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
      "id": "clm_5f74a0253ae9226a8c45",
      "why": "foyu-promise signed \"partially_delivered\": refunded automatically through the partner",
      "kind": "partial_delivery",
      "state": "paid",
      "steps": [],
      "currency": "SGD",
      "evidence": [
        "dp_26dcb34d-381"
      ],
      "merchant": "demo-grocer",
      "openedAt": "2026-12-20T06:18:01.865Z",
      "paidMinor": 4000,
      "principal": "did:foyu:shopper:demo",
      "updatedAt": "2026-12-20T06:18:01.865Z",
      "instructionId": "pi_2193d0014787ca0ca268"
    },
    {
      "id": "clm_755eaba83780cfafe5a5",
      "why": "foyu-promise signed \"not_delivered\" before capture: the authorisation was voided, nothing was charged",
      "kind": "not_delivered",
      "state": "nothing_charged",
      "steps": [],
      "currency": "SGD",
      "evidence": [
        "dp_b8c84dd4-026"
      ],
      "merchant": "demo-grocer",
      "openedAt": "2026-12-20T06:18:01.866Z",
      "paidMinor": 0,
      "principal": "did:foyu:shopper:demo",
      "updatedAt": "2026-12-20T06:18:01.866Z",
      "instructionId": "pi_00c2454cbc7f7568c79b"
    }
  ]
}
```

### Commerce Vault with Merkle inclusion proofs

GET `/pay/v1/vault`

**Scopes:** `vault:read`

Parameters

`principal` string · query · optional The shopper (FOYU ID principal) whose records to show; must have ordered through this key

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Vault](#schema-vault) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/vault?principal=did:foyu:shopper:demo" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/vault?principal=did:foyu:shopper:demo`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/vault?principal=did:foyu:shopper:demo",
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
  "principal": "did:foyu:shopper:demo",
  "generatedAt": "2026-12-20T06:18:03.682Z",
  "root": "61ea1487e521e99745005423ee975486f5a5d13da2f61fd50fa64003949fa1bc",
  "count": 10,
  "items": [
    {
      "kind": "claim",
      "id": "clm_d08252410d226c586a56",
      "record": {
        "id": "clm_d08252410d226c586a56",
        "why": "foyu-promise signed \"partially_delivered\": refunded automatically through the partner",
        "kind": "partial_delivery",
        "state": "paid",
        "steps": [],
        "currency": "SGD",
        "evidence": [
          "dp_01fa86a4-573"
        ],
        "merchant": "demo-grocer",
        "openedAt": "2026-12-20T06:18:03.678Z",
        "paidMinor": 1000,
        "principal": "did:foyu:shopper:demo",
        "updatedAt": "2026-12-20T06:18:03.678Z",
        "instructionId": "pi_11fa408c67d43d757fa4"
      },
      "leaf": "3e873f39471a39f0c7e298a1fdbacbea63292c48949a8804aa851312fe0d49a4",
      "proof": [
        {
          "sibling": "eae145289b477b76eea34238e387e285bdd557a8aaf0c0d5738c812f60afdf3a",
          "side": "right"
        },
        {
          "sibling": "11a5c37f576de0e72503b32c7b3af90d050f3896afc341c37956a1e436c65cf8",
          "side": "right"
        },
        {
          "sibling": "f908fb88bb15e723d756abd12153752114fbe4c2a10cca29d319bae746bbde71",
          "side": "right"
        }
      ]
    },
    {
      "kind": "delivery_proof",
      "id": "dp_01fa86a4-573",
      "record": {
        "at": "2026-12-20T06:18:03.659Z",
        "id": "dp_01fa86a4-573",
        "hash": "1b9d15cfb898e2f58f59effb15819e0751297d987875b6029e78468912eb2b60",
        "issuer": "foyu-promise",
        "outcome": "partially_delivered",
        "instructionId": "pi_11fa408c67d43d757fa4"
      },
      "leaf": "eae145289b477b76eea34238e387e285bdd557a8aaf0c0d5738c812f60afdf3a",
      "proof": [
        {
          "sibling": "3e873f39471a39f0c7e298a1fdbacbea63292c48949a8804aa851312fe0d49a4",
          "side": "left"
        },
        {
          "sibling": "11a5c37f576de0e72503b32c7b3af90d050f3896afc341c37956a1e436c65cf8",
          "side": "right"
        },
        {
          "sibling": "f908fb88bb15e723d756abd12153752114fbe4c2a10cca29d319bae746bbde71",
          "side": "right"
        }
      ]
    },
    {
      "kind": "delivery_proof",
      "id": "dp_09fda9e8-f1a",
      "record": {
        "at": "2026-12-20T06:18:03.640Z",
        "id": "dp_09fda9e8-f1a",
        "hash": "2fa0d8f813c3e505c0d0ad1ddfc54b8b79c6eb7a67f60ba338e70d74e0f72590",
        "issuer": "foyu-promise",
        "outcome": "shipped",
        "instructionId": "pi_11fa408c67d43d757fa4"
      },
      "leaf": "641599a54036b479128f1f4bff7ec4a5e598e42bc1f7941ea7caf6ebba47f1a5",
      "proof": [
        {
          "sibling": "3cb2f733b13dcfa96c6982bcffffdf83e451e9040fb8ffa6939e11adb2f08174",
          "side": "right"
        },
        {
          "sibling": "da3feeeb2f8893a3152e96b6451b7978369acbf0541352af7a2472ed9e27490e",
          "side": "left"
        },
        {
          "sibling": "f908fb88bb15e723d756abd12153752114fbe4c2a10cca29d319bae746bbde71",
          "side": "right"
        }
      ]
    }
  ],
  "howToVerify": "For each item: leaf = sha256(canonical JSON of record) (receipts: the receipt hash). Fold the proof steps (hex strings concatenated; sibling on the left: sha256(sibling+leaf), on the right: sha256(leaf+sibling)) and compare with root.",
  "livemode": false
}
```

### Download the Commerce Vault as JSON

GET `/pay/v1/vault/export`

**Scopes:** `vault:read`

Parameters

`principal` string · query · optional The shopper (FOYU ID principal) whose records to show; must have ordered through this key

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [Vault](#schema-vault) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/vault/export?principal=did:foyu:shopper:demo" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/vault/export?principal=did:foyu:shopper:demo`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/vault/export?principal=did:foyu:shopper:demo",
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
  "principal": "did:foyu:shopper:demo",
  "generatedAt": "2026-12-20T06:18:03.693Z",
  "root": "61ea1487e521e99745005423ee975486f5a5d13da2f61fd50fa64003949fa1bc",
  "count": 10,
  "items": [
    {
      "kind": "claim",
      "id": "clm_d08252410d226c586a56",
      "record": {
        "id": "clm_d08252410d226c586a56",
        "why": "foyu-promise signed \"partially_delivered\": refunded automatically through the partner",
        "kind": "partial_delivery",
        "state": "paid",
        "steps": [],
        "currency": "SGD",
        "evidence": [
          "dp_01fa86a4-573"
        ],
        "merchant": "demo-grocer",
        "openedAt": "2026-12-20T06:18:03.678Z",
        "paidMinor": 1000,
        "principal": "did:foyu:shopper:demo",
        "updatedAt": "2026-12-20T06:18:03.678Z",
        "instructionId": "pi_11fa408c67d43d757fa4"
      },
      "leaf": "3e873f39471a39f0c7e298a1fdbacbea63292c48949a8804aa851312fe0d49a4",
      "proof": [
        {
          "sibling": "eae145289b477b76eea34238e387e285bdd557a8aaf0c0d5738c812f60afdf3a",
          "side": "right"
        },
        {
          "sibling": "11a5c37f576de0e72503b32c7b3af90d050f3896afc341c37956a1e436c65cf8",
          "side": "right"
        },
        {
          "sibling": "f908fb88bb15e723d756abd12153752114fbe4c2a10cca29d319bae746bbde71",
          "side": "right"
        }
      ]
    },
    {
      "kind": "delivery_proof",
      "id": "dp_01fa86a4-573",
      "record": {
        "at": "2026-12-20T06:18:03.659Z",
        "id": "dp_01fa86a4-573",
        "hash": "1b9d15cfb898e2f58f59effb15819e0751297d987875b6029e78468912eb2b60",
        "issuer": "foyu-promise",
        "outcome": "partially_delivered",
        "instructionId": "pi_11fa408c67d43d757fa4"
      },
      "leaf": "eae145289b477b76eea34238e387e285bdd557a8aaf0c0d5738c812f60afdf3a",
      "proof": [
        {
          "sibling": "3e873f39471a39f0c7e298a1fdbacbea63292c48949a8804aa851312fe0d49a4",
          "side": "left"
        },
        {
          "sibling": "11a5c37f576de0e72503b32c7b3af90d050f3896afc341c37956a1e436c65cf8",
          "side": "right"
        },
        {
          "sibling": "f908fb88bb15e723d756abd12153752114fbe4c2a10cca29d319bae746bbde71",
          "side": "right"
        }
      ]
    },
    {
      "kind": "delivery_proof",
      "id": "dp_09fda9e8-f1a",
      "record": {
        "at": "2026-12-20T06:18:03.640Z",
        "id": "dp_09fda9e8-f1a",
        "hash": "2fa0d8f813c3e505c0d0ad1ddfc54b8b79c6eb7a67f60ba338e70d74e0f72590",
        "issuer": "foyu-promise",
        "outcome": "shipped",
        "instructionId": "pi_11fa408c67d43d757fa4"
      },
      "leaf": "641599a54036b479128f1f4bff7ec4a5e598e42bc1f7941ea7caf6ebba47f1a5",
      "proof": [
        {
          "sibling": "3cb2f733b13dcfa96c6982bcffffdf83e451e9040fb8ffa6939e11adb2f08174",
          "side": "right"
        },
        {
          "sibling": "da3feeeb2f8893a3152e96b6451b7978369acbf0541352af7a2472ed9e27490e",
          "side": "left"
        },
        {
          "sibling": "f908fb88bb15e723d756abd12153752114fbe4c2a10cca29d319bae746bbde71",
          "side": "right"
        }
      ]
    }
  ],
  "howToVerify": "For each item: leaf = sha256(canonical JSON of record) (receipts: the receipt hash). Fold the proof steps (hex strings concatenated; sibling on the left: sha256(sibling+leaf), on the right: sha256(leaf+sibling)) and compare with root.",
  "livemode": false
}
```

## Trust

Trust Scores of merchants and agents, for the licensed partner's risk team only

### Trust Scores of every merchant and agent (partner risk signal only)

GET `/pay/v1/trust`

**Scopes:** `trust:read`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [TrustScoreList](#schema-trustscorelist) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/trust" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/trust`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/trust",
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

### A merchant's Trust Score (partner risk signal only)

GET `/pay/v1/trust/merchants/{id}`

**Scopes:** `trust:read`

Parameters

`id` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [TrustScore](#schema-trustscore) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/trust/merchants/demo-grocer" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/trust/merchants/demo-grocer`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/trust/merchants/demo-grocer",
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
  "subject": {
    "kind": "merchant",
    "id": "demo-grocer"
  },
  "score": 1000,
  "band": "insufficient_history",
  "use": "partner_risk_signal_only",
  "window": {
    "days": 180,
    "from": "2026-06-23T06:18:01.187Z",
    "to": "2026-12-20T06:18:01.187Z"
  },
  "inputs": {
    "orders": 1,
    "settled": 1,
    "disputes": 0,
    "lostDisputes": 0,
    "fullRefunds": 0,
    "deliveryProofs": 1,
    "failedDeliveries": 0
  },
  "rates": {
    "disputeBps": 0,
    "lostDisputeBps": 0,
    "refundBps": 0,
    "failedDeliveryBps": 0
  },
  "penalties": {
    "disputes": 0,
    "lostDisputes": 0,
    "refunds": 0,
    "failedDeliveries": 0
  },
  "suggestedPartnerReserveBps": 300,
  "reasons": [
    "only 1 settled orders in 180 days (needs 20)"
  ],
  "computedAt": "2026-12-20T06:18:01.187Z"
}
```

### An agent's Trust Score (partner risk signal only)

GET `/pay/v1/trust/agents/{id}`

**Scopes:** `trust:read`

Parameters

`id` string · path · required

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [TrustScore](#schema-trustscore) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/trust/agents/did%3Afoyu%3Aagent%3Ademo" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/trust/agents/did%3Afoyu%3Aagent%3Ademo`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/trust/agents/did%3Afoyu%3Aagent%3Ademo",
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
  "subject": {
    "kind": "agent",
    "id": "did:foyu:agent:demo"
  },
  "score": 1000,
  "band": "insufficient_history",
  "use": "partner_risk_signal_only",
  "window": {
    "days": 180,
    "from": "2026-06-23T06:18:01.188Z",
    "to": "2026-12-20T06:18:01.188Z"
  },
  "inputs": {
    "orders": 1,
    "settled": 1,
    "disputes": 0,
    "lostDisputes": 0,
    "fullRefunds": 0,
    "deliveryProofs": 1,
    "failedDeliveries": 0
  },
  "rates": {
    "disputeBps": 0,
    "lostDisputeBps": 0,
    "refundBps": 0,
    "failedDeliveryBps": 0
  },
  "penalties": {
    "disputes": 0,
    "lostDisputes": 0,
    "refunds": 0,
    "failedDeliveries": 0
  },
  "suggestedPartnerReserveBps": 300,
  "reasons": [
    "only 1 settled orders in 180 days (needs 20)"
  ],
  "computedAt": "2026-12-20T06:18:01.188Z"
}
```

## Referrals

Refer a new merchant

### Referrals made with this key

GET `/pay/v1/referrals`

**Scopes:** `referrals:write` or `referrals:read`

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | OK | [ReferralList](#schema-referrallist) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X GET "$FOYU_PAY_URL/pay/v1/referrals" \
  -H "Authorization: Bearer $FOYU_PAY_KEY"
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/referrals`, {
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/referrals",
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
      "id": "ref_d5cf30fb60723bdbc737",
      "state": "qualified",
      "reward": "per_contract",
      "referee": "demo-books",
      "progress": {
        "byDate": "2027-03-20T06:18:09.943Z",
        "needed": 3,
        "settledOrders": 3
      },
      "referrer": {
        "id": "demo-partner",
        "kind": "partner",
        "tenant": "demo-partner"
      },
      "createdAt": "2026-12-20T06:18:09.943Z",
      "qualifiedAt": "2026-12-20T06:18:10.053Z"
    }
  ]
}
```

### Refer a new merchant (hook: referral.qualified after its first settled orders)

POST `/pay/v1/referrals`

**Scopes:** `referrals:write`

Parameters

`Idempotency-Key` string · header · required

Request body

An object of type [ReferralCreate](#schema-referralcreate):

`referee` string · required Merchant id of the merchant being referred

Responses

| Status | Meaning | Body |
|---|---|---|
| 200 | Replay of an earlier request with the same Idempotency-Key | [Referral](#schema-referral) |
| 201 | OK | [Referral](#schema-referral) |
| default | Problem | [Problem](#schema-problem) |

**curl**

```bash
curl -X POST "$FOYU_PAY_URL/pay/v1/referrals" \
  -H "Authorization: Bearer $FOYU_PAY_KEY" \
  -H "Idempotency-Key: $(date +%s)-$RANDOM" \
  -H "Content-Type: application/json" \
  -d '{"referee":"demo-books"}'
```

**Node**

```js
const res = await fetch(`${process.env.FOYU_PAY_URL}/pay/v1/referrals`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.FOYU_PAY_KEY}`,
    "Idempotency-Key": crypto.randomUUID(),
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    "referee": "demo-books"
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
    f"{os.environ['FOYU_PAY_URL']}/pay/v1/referrals",
    headers={
        "Authorization": f"Bearer {os.environ['FOYU_PAY_KEY']}",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    json={
        "referee": "demo-books",
    },
    timeout=10,
)
res.raise_for_status()
print(res.json())
```

Answer `201`

```json
{
  "id": "ref_d5cf30fb60723bdbc737",
  "referrer": {
    "kind": "partner",
    "id": "demo-partner",
    "tenant": "demo-partner"
  },
  "referee": "demo-books",
  "state": "pending",
  "createdAt": "2026-12-20T06:18:09.943Z",
  "reward": "per_contract",
  "progress": {
    "settledOrders": 0,
    "needed": 3,
    "byDate": "2027-03-20T06:18:09.943Z"
  }
}
```

## Objects

The objects that requests and answers are made of.

### AgentPaymentCredential

An agent's own payment credential for this one charge: a Stripe shared payment token (spt_) or a network agent token (ntk_, only once FOYU is enrolled through its partner). It pays instead of the saved method, is never stored and never reused. FOYU Bridge's canonical shape (tokenRef, kinds visa_tap_token and mastercard_agentic_token, limits) is read too; kind foyu_pay means the method on file. Never card data.

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `stripe_spt` · `network_agent_token` · `visa_tap_token` · `mastercard_agentic_token` · `foyu_pay` · `acp_delegated` · `ucp_token` · `mpp_card` | yes |  |
| `token` | string | no |  |
| `tokenRef` | string | no |  |
| `handlerId` | string | no |  |
| `network` | `visa` · `mastercard` · `amex` · `other` | no |  |
| `expiresAt` | string (date-time) | no |  |
| `limits` | object | no |  |

### Charge

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `status` | `in_flight` · `pending` · `needs_shopper` · `authorised` · `captured` · `voided` · `partially_refunded` · `refunded` · `rejected` · `returned` | yes |  |
| `reason` | string | no |  |
| `chargeId` | string | no | The partner's charge id |
| `partner` | string | no |  |
| `mandateId` | string | yes |  |
| `proposalId` | string | no |  |
| `orderId` | string | no |  |
| `merchant` | string | yes |  |
| `total` | [Money](#schema-money) | yes |  |
| `refundedMinor` | integer | yes | Refunded so far |
| `feeQuote` | [FeeQuote](#schema-feequote) | no |  |
| `receiptId` | string | no |  |
| `nextAction` | [NextAction](#schema-nextaction) | no |  |
| `hold` | object | no |  |
| `dispute` | [DisputeSummary](#schema-disputesummary) | no |  |
| `updatedAt` | string (date-time) | no |  |
| `livemode` | `false` | yes |  |

### ChargeCreate

A payment instruction. Refused without a signed policy decision and a valid mandate.

| Field | Type | Required | Description |
|---|---|---|---|
| `mandateId` | string | yes |  |
| `policyDecisionId` | string | yes |  |
| `proposalId` | string | yes |  |
| `merchant` | string | yes |  |
| `total` | [Money](#schema-money) | yes |  |
| `shopperApprovedAt` | string (date-time) | no |  |
| `orderId` | string | no |  |
| `cartHash` | string | no |  |
| `credential` | [AgentPaymentCredential](#schema-agentpaymentcredential) | no |  |
| `idempotencyKey` | string | no | Optional; must equal the Idempotency-Key header |
| `redeemDividend` | object | no | Use one Result Dividend grant: the total is already cut by amountMinor, and FOYU's fee is cut by the same amount. Only the shopper who signed the cart may use it. |

### ChargeCreated

| Field | Type | Required | Description |
|---|---|---|---|
| `instruction` | [Instruction](#schema-instruction) | yes |  |
| `charge` | [Charge](#schema-charge) | no |  |

### ChargeList

| Field | Type | Required | Description |
|---|---|---|---|
| `data` | array of [Charge](#schema-charge) | yes |  |
| `hasMore` | boolean | yes |  |

### Claim

Opened and paid automatically from signed evidence; the shopper never files it.

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `kind` | `price_drop` · `not_delivered` · `partial_delivery` | yes |  |
| `principal` | string | no |  |
| `instructionId` | string | yes |  |
| `merchant` | string | no |  |
| `currency` | string | no |  |
| `paidMinor` | integer | yes | Refunded to the shopper so far |
| `state` | `paid` · `nothing_charged` · `refused` | yes |  |
| `evidence` | array of string | no |  |
| `why` | string | no |  |
| `sku` | string | no |  |
| `steps` | array of object | no |  |

### ClaimList

| Field | Type | Required | Description |
|---|---|---|---|
| `data` | array of [Claim](#schema-claim) | yes |  |

### DeliveryProof

Signed by FOYU Promise or FOYU Magister's saga. A merchant self-report is refused.

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `orderId` | string | yes |  |
| `cartHash` | string | yes |  |
| `outcome` | `shipped` · `delivered` · `not_delivered` · `partially_delivered` | yes |  |
| `deliveredMinor` | integer | no | Partial delivery: the value that did arrive |
| `issuer` | `foyu-promise` · `foyu-magister` | yes |  |
| `source` | `carrier` · `courier` · `pickup` | no | Who observed the event; a merchant's own word is not a source |
| `evidence` | object | no |  |
| `issuedAt` | string (date-time) | yes |  |

### DeskAction

| Field | Type | Required | Description |
|---|---|---|---|
| `instructionId` | string | yes |  |
| `disputeId` | string | yes |  |
| `action` | `submitted` · `overdue` · `skipped` · `error` | yes |  |
| `dueBy` | string | no |  |
| `why` | string | no |  |
| `packHash` | string | no |  |
| `assemblyMs` | integer | no |  |

### Dispute

| Field | Type | Required | Description |
|---|---|---|---|
| `chargeId` | string | yes |  |
| `dispute` | [DisputeSummary](#schema-disputesummary) | yes |  |

### DisputeList

| Field | Type | Required | Description |
|---|---|---|---|
| `data` | array of [Dispute](#schema-dispute) | yes |  |

### DisputeSubmission

Type: object

### DisputeSummary

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `state` | `inquiry` · `open` · `evidence_submitted` · `won` · `lost` · `inquiry_closed` | yes |  |
| `amountMinor` | integer | yes | Disputed |
| `reason` | string | no |  |
| `openedAt` | string | no |  |
| `evidenceDueBy` | string | no |  |
| `packHash` | string | no |  |

### DividendGrant

One Result Dividend grant: 15% of FOYU's net fee on one order, usable only as an equal cut in price and fee on a later order, by the same shopper, in the same currency, within 12 months. Never cash.

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `principal` | string | no |  |
| `currency` | string | yes |  |
| `sourceInstructionId` | string | no |  |
| `amountMinor` | integer | yes | What is left to use, minor units |
| `usedMinor` | integer | no | Already used as a price cut |
| `grantedAt` | string | yes |  |
| `expiresAt` | string | yes |  |
| `state` | `available` · `reserved` · `redeemed` · `expired` · `clawed_back` | yes |  |
| `history` | array of object | no |  |

### DividendList

| Field | Type | Required | Description |
|---|---|---|---|
| `data` | array of [DividendGrant](#schema-dividendgrant) | yes |  |
| `note` | string | no |  |

### Event

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `type` | string | yes |  |
| `createdAt` | string | yes |  |
| `data` | object | yes |  |

### EventList

| Field | Type | Required | Description |
|---|---|---|---|
| `data` | array of [Event](#schema-event) | yes |  |

### EvidencePack

| Field | Type | Required | Description |
|---|---|---|---|
| `disputeId` | string | yes |  |
| `instructionId` | string | yes |  |
| `chargeId` | string | no |  |
| `summary` | array of string | yes |  |
| `documents` | array of object | yes |  |
| `packHash` | string | yes |  |
| `assembledAt` | string | no |  |

### ExchangeCreate

Return lines and charge a replacement under the same mandate (its own policy decision; replacement.idempotencyKey is required and differs from this request's key). The replacement is authorised first; then the lines are refunded with no restocking fee.

| Field | Type | Required | Description |
|---|---|---|---|
| `lines` | array of [ReturnLine](#schema-returnline) | yes |  |
| `orderLines` | array of [OrderLine](#schema-orderline) | no |  |
| `reason` | [ReturnReason](#schema-returnreason) | yes |  |
| `replacement` | [ChargeCreate](#schema-chargecreate) | yes |  |

### ExchangeResult

| Field | Type | Required | Description |
|---|---|---|---|
| `return` | [Return](#schema-return) | yes |  |
| `charge` | [Charge](#schema-charge) | yes |  |
| `replacement` | [ChargeCreated](#schema-chargecreated) | yes |  |

### FeeQuote

Every fee, shown before authorisation (Route A: application fee; Route B: monthly invoice).

| Field | Type | Required | Description |
|---|---|---|---|
| `currency` | string | yes |  |
| `lines` | array of [FeeQuoteLine](#schema-feequoteline) | yes |  |
| `collection` | `application_fee` · `invoice` | yes |  |
| `shopperTotalMinor` | integer | yes | What the shopper pays |
| `quotedAt` | string (date-time) | yes |  |

### FeeQuoteLine

| Field | Type | Required | Description |
|---|---|---|---|
| `kind` | `foyu_take_rate` · `partner_processing` · `fx_spread` · `dividend_redeemed` | yes |  |
| `label` | string | yes |  |
| `amountMinor` | integer | yes | Minor units |
| `payer` | `merchant` · `shopper` | yes |  |

### FeeQuoteRequest

| Field | Type | Required | Description |
|---|---|---|---|
| `merchant` | string | yes |  |
| `total` | [Money](#schema-money) | yes |  |
| `dividendMinor` | integer | no | Result Dividend the shopper will use: the total is after the cut, and FOYU's fee is cut by the same amount |
| `shopperCurrency` | string | no | The shopper pays in this currency; the quote shows the mid rate and the disclosed 0.8% spread |

### FeeQuoteResult

| Field | Type | Required | Description |
|---|---|---|---|
| `feeQuote` | [FeeQuote](#schema-feequote) | yes |  |
| `fx` | [FxQuote](#schema-fxquote) | no |  |
| `livemode` | `false` | no |  |

### FxQuote

Conversion done by the licensed partner, disclosed before authorisation. Integer minor units.

| Field | Type | Required | Description |
|---|---|---|---|
| `from` | string | yes |  |
| `to` | string | yes |  |
| `merchantMinor` | integer | yes | Merchant is paid this, in its own currency |
| `shopperMinor` | integer | yes | Shopper pays this, in their currency, spread included |
| `midRate` | string | yes |  |
| `spreadBps` | integer | yes |  |
| `appliedRate` | string | yes |  |
| `spreadMinor` | integer | yes | The spread in the merchant's currency |
| `rateSource` | string | yes |  |
| `rateAsOf` | string (date-time) | yes |  |
| `expiresAt` | string (date-time) | yes |  |
| `collectedBy` | `"licensed_partner"` | yes |  |

### Health

| Field | Type | Required | Description |
|---|---|---|---|
| `status` | `ok` · `degraded` | yes |  |
| `mode` | `"test"` | no |  |
| `version` | string | no |  |
| `checks` | object | no |  |

### Instruction

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `policyDecisionId` | string | yes |  |
| `status` | `sent_to_partner` · `rejected` · `needs_shopper` · `pending` | yes |  |
| `partnerMode` | `"test"` | yes |  |
| `created` | boolean | yes |  |
| `reason` | string | no |  |
| `nextAction` | [NextAction](#schema-nextaction) | no |  |
| `feeQuote` | [FeeQuote](#schema-feequote) | no |  |

### LedgerAnchor

Ed25519-signed Merkle root over one closed day's ledger entries, chained to the previous anchor.

| Field | Type | Required | Description |
|---|---|---|---|
| `day` | string | yes |  |
| `count` | integer | yes |  |
| `root` | string | yes |  |
| `firstSeq` | integer | yes |  |
| `lastSeq` | integer | yes |  |
| `chainHead` | string | yes |  |
| `prevAnchorHash` | string | yes |  |
| `kid` | string | yes |  |
| `publicKeyPem` | string | yes |  |
| `signatureB64` | string | yes |  |
| `signedAt` | string (date-time) | yes |  |

### LedgerAnchorList

| Field | Type | Required | Description |
|---|---|---|---|
| `data` | array of [LedgerAnchor](#schema-ledgeranchor) | yes |  |
| `auditOk` | boolean | yes | Every anchor re-checked against the stored ledger and the anchor chain |
| `firstBadDay` | string | no |  |

### LedgerEntry

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `seq` | integer | yes |  |
| `at` | string | yes |  |
| `event` | string | yes |  |
| `currency` | string | yes |  |
| `mandateId` | string | yes |  |
| `idempotencyKey` | string | yes |  |
| `lines` | array of [LedgerLine](#schema-ledgerline) | yes |  |
| `reverses` | string | no |  |
| `prevHash` | string | yes |  |
| `hash` | string | yes |  |

### LedgerLine

| Field | Type | Required | Description |
|---|---|---|---|
| `account` | string | yes |  |
| `debitMinor` | integer | no |  |
| `creditMinor` | integer | no |  |

### LedgerPage

| Field | Type | Required | Description |
|---|---|---|---|
| `entries` | array of [LedgerEntry](#schema-ledgerentry) | yes |  |
| `head` | string or null | yes |  |
| `chainIntact` | boolean | yes |  |

### MerkleProof

Inclusion proof of one ledger entry in its day's Merkle tree

| Field | Type | Required | Description |
|---|---|---|---|
| `entry` | [LedgerEntry](#schema-ledgerentry) | yes |  |
| `leaf` | string | yes |  |
| `proof` | array of object | yes |  |
| `root` | string | yes |  |
| `day` | string | yes |  |
| `count` | integer | yes |  |
| `anchor` | object | no |  |

### Money

| Field | Type | Required | Description |
|---|---|---|---|
| `amountMinor` | integer | yes | Integer amount in minor units (cents) |
| `currency` | string | yes | ISO 4217 code |

### NextAction

| Field | Type | Required | Description |
|---|---|---|---|
| `type` | `"authenticate"` | yes |  |
| `clientSecret` | string | no |  |
| `url` | string | no |  |

### OpenApiDocument

Type: object

### OrderLine

One line of the order as charged. All lines together add up to the charge total exactly.

| Field | Type | Required | Description |
|---|---|---|---|
| `lineId` | string | yes |  |
| `quantity` | integer | yes | Units bought |
| `unitMinor` | integer | yes | Price per unit in minor units |
| `sku` | string | no |  |

### Pool

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `merchant` | string | yes |  |
| `currency` | string | yes |  |
| `title` | string | no |  |
| `targetMembers` | integer | yes |  |
| `createdAt` | string | no |  |
| `expiresAt` | string | yes |  |
| `status` | `open` · `filled` · `expired` | yes |  |
| `members` | array of [PoolMember](#schema-poolmember) | yes |  |
| `closedAt` | string | no |  |

### PoolCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `merchant` | string | yes |  |
| `currency` | string | yes | ISO 4217 |
| `title` | string | no |  |
| `targetMembers` | integer | yes | Fills at this many members |
| `expiresAt` | string (date-time) | yes | Must fall inside a card authorisation's life |

### PoolJoin

| Field | Type | Required | Description |
|---|---|---|---|
| `chargeId` | string | yes | An authorised FOYU charge at the pool's merchant |

### PoolList

| Field | Type | Required | Description |
|---|---|---|---|
| `data` | array of [Pool](#schema-pool) | yes |  |

### PoolMember

| Field | Type | Required | Description |
|---|---|---|---|
| `instructionId` | string | no | Only shown to the pool's owner and the member |
| `joinedAt` | string | no |  |
| `amountMinor` | integer | yes |  |
| `state` | `held` · `captured` · `voided` · `error` | yes |  |
| `error` | string | no |  |

### PriceObservation

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `merchant` | string | yes |  |
| `sku` | string | yes |  |
| `currency` | string | yes |  |
| `unitPriceMinor` | integer | yes | Observed unit price |
| `observedAt` | string (date-time) | yes |  |
| `source` | string | no |  |

### Problem

RFC 9457 problem details

| Field | Type | Required | Description |
|---|---|---|---|
| `type` | string (uri) | yes | URI of the problem type |
| `title` | string | yes | Short summary |
| `status` | integer | yes |  |
| `detail` | string | no | Explanation for this occurrence |
| `instance` | string | no | Request path |

### ProofResult

| Field | Type | Required | Description |
|---|---|---|---|
| `proofId` | string | yes |  |
| `instructionId` | string | yes |  |
| `outcome` | string | yes |  |
| `action` | `captured` · `refunded` · `partially_refunded` · `recorded` · `already_done` | yes |  |
| `charge` | [Charge](#schema-charge) | yes |  |

### ReauthoriseRequest

| Field | Type | Required | Description |
|---|---|---|---|
| `reason` | string | no |  |

### Receipt

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `instructionId` | string | yes |  |
| `mandateId` | string | yes |  |
| `cartMandateId` | string | no |  |
| `policyDecisionId` | string | yes |  |
| `proposalId` | string | no |  |
| `merchant` | string | yes |  |
| `total` | [Money](#schema-money) | yes |  |
| `lines` | array of object | yes |  |
| `reasons` | array of string | no |  |
| `partnerMode` | `"test"` | yes |  |
| `issuedAt` | string | yes |  |
| `demo` | `true` | no |  |
| `hash` | string | no |  |

### Referral

A hook: qualification sends referral.qualified; any reward is set by contract and paid from FOYU's own fee.

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `referrer` | object | yes |  |
| `referee` | string | yes |  |
| `state` | `pending` · `qualified` · `expired` | yes |  |
| `createdAt` | string | no |  |
| `qualifiedAt` | string | no |  |
| `progress` | object | no |  |
| `reward` | `"per_contract"` | no |  |

### ReferralCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `referee` | string | yes | Merchant id of the merchant being referred |

### ReferralList

| Field | Type | Required | Description |
|---|---|---|---|
| `data` | array of [Referral](#schema-referral) | yes |  |

### RefundCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `chargeId` | string | yes | FOYU instruction id |
| `amountMinor` | integer | no | Leave out for the whole remaining amount |

### Return

| Field | Type | Required | Description |
|---|---|---|---|
| `key` | string | yes |  |
| `kind` | `return` · `exchange` | yes |  |
| `reason` | [ReturnReason](#schema-returnreason) | yes |  |
| `lines` | array of [ReturnLine](#schema-returnline) | yes |  |
| `valueMinor` | integer | yes | Value of the returned lines |
| `restockingFeeBps` | integer | yes | Basis points applied |
| `restockingFeeMinor` | integer | yes | Kept by the merchant |
| `refundMinor` | integer | yes | Refunded to the shopper |
| `at` | string (date-time) | yes |  |
| `replacementChargeId` | string | no | Exchanges: the replacement charge |

### ReturnCreate

Return lines of a captured charge. The refund is their value less the merchant's restocking fee (floor, at most 50%), never more than is still refundable. The first return declares orderLines.

| Field | Type | Required | Description |
|---|---|---|---|
| `lines` | array of [ReturnLine](#schema-returnline) | yes |  |
| `orderLines` | array of [OrderLine](#schema-orderline) | no |  |
| `reason` | [ReturnReason](#schema-returnreason) | yes |  |

### ReturnLine

| Field | Type | Required | Description |
|---|---|---|---|
| `lineId` | string | yes |  |
| `quantity` | integer | yes | Units coming back |

### ReturnList

| Field | Type | Required | Description |
|---|---|---|---|
| `orderLines` | array of [OrderLine](#schema-orderline) | no |  |
| `data` | array of [Return](#schema-return) | yes |  |

### ReturnReason

defective, not_as_described, wrong_item and damaged_in_transit waive the restocking fee

Type: `changed_mind` · `wrong_size` · `no_longer_needed` · `defective` · `not_as_described` · `wrong_item` · `damaged_in_transit`

### ReturnResult

| Field | Type | Required | Description |
|---|---|---|---|
| `return` | [Return](#schema-return) | yes |  |
| `charge` | [Charge](#schema-charge) | yes |  |

### SignedDeliveryProof

| Field | Type | Required | Description |
|---|---|---|---|
| `body` | [DeliveryProof](#schema-deliveryproof) | yes |  |
| `verificationMethod` | string | yes | did:foyu:promise#k1 or did:foyu:magister#k1 |
| `signature` | string | yes | Ed25519 over the canonical JSON of body (base64) |

### SignedOrderPart

One party's part of an order file (foyu-order-part/1), signed with Ed25519 over the canonical JSON of body. Verify it with the public key from GET /pay/v1/keys whose kid follows did:foyu:svc:pay#.

| Field | Type | Required | Description |
|---|---|---|---|
| `body` | object | yes |  |
| `verificationMethod` | string | yes |  |
| `signature` | string | yes | Base64 |

### SignedPriceObservation

Signed by FOYU Magister.

| Field | Type | Required | Description |
|---|---|---|---|
| `body` | [PriceObservation](#schema-priceobservation) | yes |  |
| `verificationMethod` | string | yes | did:foyu:magister#k1 |
| `signature` | string | yes |  |

### SignedReceipt

A completed order's receipt, signed with Ed25519 over the canonical JSON of body (keys sorted at every level). Verify with the public key of signature.kid from GET /pay/v1/keys, or offline with `pnpm receipt:verify` (ADR 0006).

| Field | Type | Required | Description |
|---|---|---|---|
| `body` | object | yes |  |
| `signature` | object | yes |  |

### SigningKeyList

| Field | Type | Required | Description |
|---|---|---|---|
| `keys` | array of object | yes |  |

### TrustScore

A risk signal for the licensed payment partner only. Never used for consumer credit or to rank offers; no shopper has a score.

| Field | Type | Required | Description |
|---|---|---|---|
| `subject` | object | yes |  |
| `score` | integer | yes |  |
| `band` | `insufficient_history` · `good` · `watch` · `high_risk` | yes |  |
| `use` | `"partner_risk_signal_only"` | yes |  |
| `window` | object | no |  |
| `inputs` | object | no |  |
| `rates` | object | no |  |
| `penalties` | object | no |  |
| `suggestedPartnerReserveBps` | integer | no |  |
| `reasons` | array of string | no |  |
| `computedAt` | string | no |  |

### TrustScoreList

| Field | Type | Required | Description |
|---|---|---|---|
| `data` | array of [TrustScore](#schema-trustscore) | yes |  |

### Vault

Commerce Vault: every record as a sha256 Merkle leaf, each with its inclusion proof.

| Field | Type | Required | Description |
|---|---|---|---|
| `principal` | string | yes |  |
| `generatedAt` | string | no |  |
| `root` | string | yes |  |
| `count` | integer | yes |  |
| `items` | array of object | yes |  |
| `howToVerify` | string | no |  |
| `livemode` | `false` | no |  |

### Version

Which build is running. No secrets.

| Field | Type | Required | Description |
|---|---|---|---|
| `gitSha` | string | yes | RENDER_GIT_COMMIT on Render, GIT_SHA elsewhere, "dev" when neither is set |
| `buildTime` | string or null | yes | BUILD_TIME if set, else when the running code was compiled |
| `packageVersion` | string | yes |  |
| `apiVersion` | string | yes |  |
| `contract` | object | yes | The pinned @foyu/schemas contract (contracts.sync.json) |
| `mode` | `"test"` | yes | PAY_MODE=live is refused at start-up |

### Wallet

Mandate Wallet: mandates, orders, dividend grants and claims. No stored value, no total.

| Field | Type | Required | Description |
|---|---|---|---|
| `principal` | string | yes |  |
| `mandates` | array of object | yes |  |
| `orders` | array of object | yes |  |
| `dividends` | array of [DividendGrant](#schema-dividendgrant) | yes |  |
| `claims` | array of [Claim](#schema-claim) | yes |  |
| `note` | string | no |  |
| `livemode` | `false` | yes |  |

### WebhookEndpoint

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes |  |
| `url` | string | yes |  |
| `events` | array of string | yes |  |
| `active` | boolean | yes |  |
| `secret` | string | no | Shown once, at creation |
| `createdAt` | string | no |  |

### WebhookEndpointCreate

| Field | Type | Required | Description |
|---|---|---|---|
| `url` | string (uri) | yes |  |
| `events` | array of string | no | Event types, or ["*"] |

### WebhookEndpointList

| Field | Type | Required | Description |
|---|---|---|---|
| `data` | array of [WebhookEndpoint](#schema-webhookendpoint) | yes |  |

---
Source: https://foyu.ai/docs/pay/reference/rest/
