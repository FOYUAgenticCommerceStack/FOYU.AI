# Verify a receipt

Every completed order has a receipt signed by FOYU Pay: what was asked (the shopper's mandates), what was decided
(Magister's decision and every fee line), what was charged and refunded, any dispute, and the hash of every ledger
entry booked for it. Anyone with Pay's public keys can check it, without trusting FOYU's word.

## Run the whole guide

One script does every step, with new orders and new signed evidence on every run. Start Pay, then run it:

```bash
pnpm build && node scripts/sandbox.mjs       # http://localhost:8080, kept in memory, no Docker
node examples/guides/verify-a-receipt.mjs   # in a second terminal
```

**The whole script: examples/guides/verify-a-receipt.mjs**

```js
// Verify a receipt with public keys alone: its signature, then one ledger entry's place in that day's signed root.
//   node examples/guides/verify-a-receipt.mjs
// Needs Node 22 and FOYU Pay on this machine: pnpm build && node scripts/sandbox.mjs, or docker compose up.
import { createHash, randomUUID, verify } from "node:crypto";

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
const receipt = await pay("GET", `/pay/v1/receipts/${id}/signed`);
const { keys } = await (await fetch(`${PAY}/pay/v1/keys`)).json(); // public: no API key

// The check from the guide.
const canonical = (v) =>
  v === null || typeof v !== "object" ? JSON.stringify(v)
  : Array.isArray(v) ? `[${v.map(canonical).join(",")}]`
  : `{${Object.keys(v).filter((k) => v[k] !== undefined).sort()
      .map((k) => `${JSON.stringify(k)}:${canonical(v[k])}`).join(",")}}`;
function verifyReceipt({ body, signature }) {
  const key = keys.find((k) => k.kid === signature.kid);
  if (!key || signature.alg !== "EdDSA") return false;
  const at = Date.parse(body.issuedAt);
  if (at < Date.parse(key.notBefore) || (key.notAfter && at > Date.parse(key.notAfter))) return false;
  return verify(null, Buffer.from(canonical(body)), key.publicKeyPem, Buffer.from(signature.sig, "base64url"));
}
const changed = structuredClone(receipt);
changed.body.charged.capturedMinor += 1;
console.log(`receipt valid: ${verifyReceipt(receipt)}; after changing one amount: ${verifyReceipt(changed)}`);

// Fold the entry's proof into the root: at each step, SHA-256 over the two hashes written side by side as hex text.
const entry = receipt.body.ledger.entries[0];
const { leaf, proof, root } = await pay("GET", `/pay/v1/ledger/entries/${entry.id}/proof`);
const folded = proof.reduce((h, { side, sibling }) =>
  createHash("sha256").update(side === "left" ? sibling + h : h + sibling).digest("hex"), leaf);
console.log(`ledger entry ${entry.id} is under the day's root: ${leaf === entry.hash && folded === root}`);
if (!verifyReceipt(receipt) || verifyReceipt(changed) || leaf !== entry.hash || folded !== root) throw new Error("the receipt does not check out");
```

## 1. Get the signed receipt

A receipt exists once the order is complete: captured, refunded, partially refunded, returned or voided. An order
still in flight answers `409`. Scope: `receipts:read`.

GET `/pay/v1/receipts/{id}/signed` · [reference](https://foyu.ai/docs/pay/reference/rest/#getsignedreceipt)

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

The answer above has FOYU's own fee line left out, as every example on this site does, so it will not verify as
printed. A receipt from your sandbox verifies as it comes.

## 2. Get Pay's public keys

The keys are public: this call needs no API key. Each key has the time it became valid and, once retired, the time
it stopped.

GET `/pay/v1/keys` · [reference](https://foyu.ai/docs/pay/reference/rest/#listsigningkeys)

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

## 3. Check the signature

The signature is Ed25519 (`alg: "EdDSA"`) over the canonical JSON of `body`: keys sorted at every level, no
whitespace, UTF-8. `sig` is base64url. Find the key whose `kid` the signature names, check that `issuedAt` falls
inside that key's validity, then verify.

**Node**

```js
import { verify } from "node:crypto";

const canonical = (v) =>
  v === null || typeof v !== "object" ? JSON.stringify(v)
  : Array.isArray(v) ? `[${v.map(canonical).join(",")}]`
  : `{${Object.keys(v).filter((k) => v[k] !== undefined).sort()
      .map((k) => `${JSON.stringify(k)}:${canonical(v[k])}`).join(",")}}`;

export function verifyReceipt(receipt, keys) {
  const key = keys.find((k) => k.kid === receipt.signature.kid);
  if (!key || receipt.signature.alg !== "EdDSA") return false;
  const at = Date.parse(receipt.body.issuedAt);
  if (at < Date.parse(key.notBefore) || (key.notAfter && at > Date.parse(key.notAfter))) return false;
  return verify(null, Buffer.from(canonical(receipt.body), "utf8"), key.publicKeyPem,
    Buffer.from(receipt.signature.sig, "base64url"));
}
```

**Python**

```python
import base64
import json
from datetime import datetime

from cryptography.hazmat.primitives.serialization import load_pem_public_key

def canonical(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def verify_receipt(receipt: dict, keys: list[dict]) -> bool:
    sig = receipt["signature"]
    key = next((k for k in keys if k["kid"] == sig["kid"]), None)
    if key is None or sig["alg"] != "EdDSA":
        return False
    when = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    at = when(receipt["body"]["issuedAt"])
    if at < when(key["notBefore"]) or ("notAfter" in key and at > when(key["notAfter"])):
        return False
    raw = base64.urlsafe_b64decode(sig["sig"] + "=" * (-len(sig["sig"]) % 4))
    try:
        load_pem_public_key(key["publicKeyPem"].encode()).verify(raw, canonical(receipt["body"]).encode())
        return True
    except Exception:
        return False
```

Change any single field of the body and the check fails.

## 4. Check the sums and the ledger

A valid signature proves Pay issued the receipt. To check that it is consistent, also confirm that:

- the fee lines add up to the total;
- the refunds and returns add up to `refunded`, and `refunded` is not more than the captured amount;
- each entry under `ledger.entries` is in the ledger, with the same `seq`, `id`, `event` and `hash`.

For the last check, ask for an entry's Merkle inclusion proof and fold it into that day's signed root. Start with
`leaf`. At each step put the two hashes side by side as hex text, the `sibling` first when `side` is `left` and last when
it is `right`, and take the SHA-256 of that text. The last hash equals `root`:

GET `/pay/v1/ledger/entries/{id}/proof` · [reference](https://foyu.ai/docs/pay/reference/rest/#getledgerproof)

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

The daily roots are signed by the same keys, so a dropped or rewritten entry shows up as a broken chain.

---
Source: https://foyu.ai/docs/pay/guides/verify-a-receipt/
