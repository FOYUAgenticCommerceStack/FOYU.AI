# Check a decision

Every order carries its evidence: the signed decision, the shopper's approval when there was one, every event in
order, and a Merkle root over those events. You can check it with Magister's public keys alone.

## Run the whole guide

One script does every step below, with its own key, mandate and ids. Start Magister, then run it:

```bash
pnpm build && pnpm serve        # http://localhost:8080, three fictional demo stores, kept in memory
node examples/guides/check-a-decision.mjs   # in a second terminal
```

**The whole script: examples/guides/check-a-decision.mjs**

```js
// Check a decision: place an order, then prove what was decided with public keys alone.
//   node examples/guides/check-a-decision.mjs
// Needs Node 22 and a running Magister. FOYU_MAGISTER_URL and FOYU_MAGISTER_KEY default to the local sandbox.
import { createPublicKey, generateKeyPairSync, randomUUID, sign, verify } from "node:crypto";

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

// Running shoes for S$159.00: under the auto-approve limit, so the order needs no tap.
const { proposals } = await call("POST", "/magister/v1/intents", { mandateId, intent: "running shoes size 43" });
const order = await call("POST", "/magister/v1/orders", { proposalId: proposals[0].id });
console.log(`order ${order.id}: ${order.decision.outcome}, ${order.state}`);

// 1. The evidence, and whether the order's events still hash into an unbroken chain.
const evidence = await call("GET", `/magister/v1/orders/${order.id}/evidence`);
console.log(`${evidence.events.length} events, chain intact: ${evidence.chainIntact}`);

// 2. Check the decision's signature yourself, with Magister's public key.
const { keys } = await call("GET", "/.well-known/jwks.json");
const checkSigned = ({ body, verificationMethod: signer, signature }) => {
  const jwk = keys.find((k) => k.kid === signer);
  return !!jwk && verify(null, Buffer.from(canonical(body)), createPublicKey({ key: jwk, format: "jwk" }),
    Buffer.from(signature, "base64"));
};
const token = evidence.decisionToken;
const changed = { ...token, body: { ...token.body, outcome: "deny" } };
console.log(`decision signature valid: ${checkSigned(token)}; after changing one field: ${checkSigned(changed)}`);
if (!evidence.chainIntact || !checkSigned(token) || checkSigned(changed)) throw new Error("the evidence does not check out");

// 3. Add the shopper's own signed part to the order's file, then read who said what.
await call("POST", `/magister/v1/orders/${order.id}/parts`, signBody({
  format: "foyu-order-part/1", orderId: order.id, cartHash: token.body.cartHash,
  party: "shopper", by: shopper, says: "approved", at: new Date().toISOString(),
}));
const { file } = await call("GET", `/magister/v1/orders/${order.id}/file`);
for (const { part } of file.entries) console.log(`${part.body.party} ${part.body.says} (${part.verificationMethod})`);
```

The requests below are for one order from the API's test suite. Put your own order's `id` in the address: the scripts in
[Place an order](https://foyu.ai/docs/magister/guides/place-an-order/) print it, and `GET /magister/v1/orders` lists it.

## The evidence for one order

GET `/magister/v1/orders/{orderId}/evidence` · [reference](https://foyu.ai/docs/magister/reference/rest/#getevidence)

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

`chainIntact` says whether the order's events still hash into an unbroken chain up to `chainHead`. Change or remove
one event and it turns false. `merkleRoot` is the root over the order's events, and `signedBy` names the key that
signed the decision.

## Magister's public keys

The decision token and the signed agent card are signed with these keys. The call needs no API key.

GET `/.well-known/jwks.json` · [reference](https://foyu.ai/docs/magister/reference/rest/#getjwks)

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

## The order's receipt from FOYU Pay

Once the order is complete, FOYU Pay signs a receipt of what was asked, decided, charged and refunded. Magister
serves it with the keys that verify it. FOYU Pay's stand-in in the local sandbox gives none: there `receipt` is `null` and
`pending` says why. [Verify a receipt](https://foyu.ai/docs/pay/guides/verify-a-receipt/) shows the check.

GET `/magister/v1/orders/{orderId}/receipt` · [reference](https://foyu.ai/docs/magister/reference/rest/#getorderreceipt)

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

## Check who said what

The order's file holds one signed part for each party: the assistant that asked, the shopper who said yes, the store
that accepted, the partner that brought the order, Magister's decision and what FOYU Pay took and gave back. Each party
signs only its own part. Magister seals the list, so a missing or changed part shows. `check` says what the file proves,
and `keys` lets you run the same check yourself, with `verifyOrderFile` in the Magister repository's own package
(`src/order-file.ts`; the client libraries do not include it).

GET `/magister/v1/orders/{orderId}/file` · [reference](https://foyu.ai/docs/magister/reference/rest/#getorderfile)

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

To add your own part, sign the canonical JSON of the body with your Ed25519 key and send it.

POST `/magister/v1/orders/{orderId}/parts` · [reference](https://foyu.ai/docs/magister/reference/rest/#addorderpart)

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

---
Source: https://foyu.ai/docs/magister/guides/check-a-decision/
