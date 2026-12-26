# Place an order within a shopper's limits

An agent buys for a shopper only inside a mandate the shopper signed. Magister turns the shopper's request into
ranked proposals, its policy engine decides each order (`allow`, `ask` or `deny`), and FOYU Pay charges only what
was allowed or approved.

Every request below runs against your sandbox: set `FOYU_MAGISTER_URL` to its address and `FOYU_MAGISTER_KEY` to a
shopper key. For a sandbox on your machine that is `http://localhost:8080` and `test_shopper_ana`. Every answer
shown is one the API gave in its test suite, for one and the same order. The signatures and ids belong to that run,
so sent again as they are they answer `404`. Make your own: the scripts below do, and each step says where its ids
come from.

## Run the whole guide

One script does every step below, with its own key, mandate and ids. Start Magister, then run it:

```bash
pnpm build && pnpm serve        # http://localhost:8080, three fictional demo stores, kept in memory
node examples/guides/place-an-order.mjs   # in a second terminal
```

**The whole script: examples/guides/place-an-order.mjs**

```js
// Place an order within a shopper's limits: the whole guide, start to finish.
//   node examples/guides/place-an-order.mjs
// Needs Node 22 and a running Magister. FOYU_MAGISTER_URL and FOYU_MAGISTER_KEY default to the local sandbox.
import { generateKeyPairSync, randomUUID, sign } from "node:crypto";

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

// Steps 1 and 2. The shopper's key and a signed mandate, new on every run. An Ed25519 key stands in for the passkey.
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
  ],
  validFrom: new Date(Date.now() - day).toISOString(),
  validTo: new Date(Date.now() + 30 * day).toISOString(),
}));

// Step 3. Ask in the shopper's own words.
const { proposals } = await call("POST", "/magister/v1/intents", { mandateId, intent: "running shoes size 43" });
const best = proposals[0];
console.log(`${proposals.length} proposal(s); the best is ${best.id}`);

// Step 4, optional. See the decision before ordering.
const { decision } = await call("POST", `/magister/v1/proposals/${best.id}/decide`, {});
console.log(`the policy engine would say: ${decision.outcome} (${decision.reasons.join("; ")})`);

// Step 5. Place the order. No auto-approve limit was signed, so it waits for the shopper.
let order = await call("POST", "/magister/v1/orders", { proposalId: best.id });
console.log(`order ${order.id}: ${order.decision.outcome}, awaitingApproval ${order.awaitingApproval}`);

// Step 6. The shopper approves this exact cart.
if (order.awaitingApproval) {
  const { cartHash } = order.decisionToken.body;
  const signed = signBody({ orderId: order.id, cartHash, approvedAt: new Date().toISOString() });
  order = await call("POST", `/magister/v1/orders/${order.id}/approve`, { signed });
}
console.log(`order ${order.id}: ${order.state}`);
```

The same with curl, for a terminal with `jq` and OpenSSL 3 (on a Mac, `brew install jq openssl@3`). It places one order
that is allowed, one that asks and one that is denied, and passes each id on to the next call:

```bash
./examples/guides/place-an-order.sh
```

**The whole script: examples/guides/place-an-order.sh**

```bash
#!/usr/bin/env bash
# The guide "Place an order" with curl: one order that is allowed, one that asks, one that is denied.
#   ./examples/guides/place-an-order.sh
# Needs a running Magister, curl, jq and OpenSSL 3. FOYU_MAGISTER_URL and FOYU_MAGISTER_KEY default to the local sandbox.
set -euo pipefail
BASE=${FOYU_MAGISTER_URL:-http://localhost:8080}/magister/v1
KEY=${FOYU_MAGISTER_KEY:-test_shopper_ana}
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT

# post PATH BODY: one POST with its own Idempotency-Key. Prints the answer, also when it is a refusal.
post() {
  curl -sS "$BASE$1" -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
    -H "Idempotency-Key: $(openssl rand -hex 16)" -d "$2"
}

# Step 1. The shopper's key, new on every run. An Ed25519 key stands in for the passkey.
openssl genpkey -algorithm ed25519 -out "$TMP/shopper.pem"
SHOPPER=did:foyu:shopper:ana
VM="$SHOPPER#guide-$(openssl rand -hex 4)"
X=$(openssl pkey -in "$TMP/shopper.pem" -pubout -outform DER | tail -c 32 | base64 | tr '+/' '-_' | tr -d '=\n')
post /keys '{"verificationMethod":"'"$VM"'","publicKeyJwk":{"kty":"OKP","crv":"Ed25519","x":"'"$X"'"}}' > /dev/null

# signed BODY: the body with the shopper's signature over its canonical JSON (keys sorted, no spaces).
signed() {
  jq -cjS . <<< "$1" > "$TMP/body"
  jq -c --arg vm "$VM" --arg s "$(openssl pkeyutl -sign -rawin -inkey "$TMP/shopper.pem" -in "$TMP/body" | base64 | tr -d '\n')" \
    '{body: ., verificationMethod: $vm, signature: $s}' "$TMP/body"
}

# Step 2. mandate LIMITS: a mandate the shopper signs. Prints its id.
mandate() {
  local id; id="mnd_$(openssl rand -hex 4)"
  post /mandates "$(signed '{
    "id": "'"$id"'", "principal": "'"$SHOPPER"'", "agent": "did:foyu:agent:ana-assistant",
    "scope": { "categories": ["footwear"] }, "limits": '"$1"',
    "validFrom": "2026-01-01T00:00:00.000Z", "validTo": "2030-12-31T00:00:00.000Z"
  }')" | jq -er .id
}

# Step 3. propose MANDATE_ID: the best offer for the shopper's words. Prints the proposal's id.
propose() { post /intents '{"mandateId":"'"$1"'","intent":"running shoes size 43"}' | jq -er '.proposals[0].id'; }

# Allow: the order is under the amount that needs no tap.
MANDATE_ID=$(mandate '[{"kind":"auto_approve_below","max":{"amountMinor":50000,"currency":"SGD"}}]')
PROPOSAL_ID=$(propose "$MANDATE_ID")
ORDER=$(post /orders '{"proposalId":"'"$PROPOSAL_ID"'"}')
jq -er '"\(.decision.outcome): order \(.id) is \(.state)"' <<< "$ORDER"

# Ask: this mandate has no such amount, so the shopper approves this exact cart.
MANDATE_ID=$(mandate '[{"kind":"per_order","max":{"amountMinor":50000,"currency":"SGD"}}]')
PROPOSAL_ID=$(propose "$MANDATE_ID")
ORDER=$(post /orders '{"proposalId":"'"$PROPOSAL_ID"'"}')
ORDER_ID=$(jq -er .id <<< "$ORDER")
jq -er '"\(.decision.outcome): order \(.id) waits, because \(.decision.reasons | join("; "))"' <<< "$ORDER"
APPROVAL=$(jq -c '{orderId: .id, cartHash: .decisionToken.body.cartHash, approvedAt: (now | todate)}' <<< "$ORDER")
post "/orders/$ORDER_ID/approve" '{"signed":'"$(signed "$APPROVAL")"'}' | jq -er '"approved: order \(.id) is \(.state)"'

# Deny: the shopper takes the mandate back, and the next order is refused.
PROPOSAL_ID=$(propose "$MANDATE_ID")
post "/mandates/$MANDATE_ID/revoke" '{}' > /dev/null
post /orders '{"proposalId":"'"$PROPOSAL_ID"'"}' | jq -er '"deny: \(.status) \(.type | split("/") | last), \(.detail)"'
```

## 1. Register the shopper's public key

The shopper signs with a passkey in the FOYU app. In a sandbox, any Ed25519 key stands in for it. Make one and
register its public half under the shopper's id.

**Node**

```js
import { generateKeyPairSync, sign } from "node:crypto";

export const canonical = (v) =>
  v === null || typeof v !== "object" ? JSON.stringify(v)
  : Array.isArray(v) ? `[${v.map(canonical).join(",")}]`
  : `{${Object.keys(v).filter((k) => v[k] !== undefined).sort()
      .map((k) => `${JSON.stringify(k)}:${canonical(v[k])}`).join(",")}}`;

export function newShopperKey(verificationMethod) {
  const { publicKey, privateKey } = generateKeyPairSync("ed25519");
  const { kty, crv, x } = publicKey.export({ format: "jwk" });
  return { privateKey, registration: { verificationMethod, publicKeyJwk: { kty, crv, x } } };
}

// A signed object: Ed25519 over the canonical JSON of the body, base64.
export function signBody(body, verificationMethod, privateKey) {
  const signature = sign(null, Buffer.from(canonical(body)), privateKey).toString("base64");
  return { body, verificationMethod, signature };
}
```

Send `registration` to Magister:

POST `/magister/v1/keys` · [reference](https://foyu.ai/docs/magister/reference/rest/#registerkey)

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

## 2. Store the mandate the shopper signed

The mandate names the agent, what it may buy and the limits. `auto_approve_below` is the amount under which an
order goes through without a tap; leave it out and every order asks.

A mandate says which stores and categories are open in `scope`, and everything else in `limits`:

| Limit | What it does |
|---|---|
| `per_order` | An order over `max` asks |
| `per_period` | An order that takes the day, week or month over `max` asks |
| `share_of_income` | An order that takes the period's spending over `ratio` of `incomePerPeriod` asks |
| `auto_approve_below` | An order under `max` goes through without a tap |
| `ask_categories` | An order in one of `categories` always asks |
| `exclude` | An order at one of `merchants` (store ids) is refused |
| `require` | Every one of `checks` must pass: authenticity, delivery promise, days to return, no item already owned |

Magister refuses a mandate it does not fully understand. A misspelled limit, or a field in the wrong place, is a
`400` that names it, and nothing is stored. To block a store, for example, use the `exclude` limit; `scope.exclude`
does not exist:

```json
{
  "type": "https://foyu.ai/problems/invalid-body",
  "title": "Request body does not match the schema",
  "status": 400,
  "detail": "/body/scope: unknown field \"exclude\"; the fields here are categories, merchants. Where the agent may buy. To block a store, add the limit { \"kind\": \"exclude\", \"merchants\": [...] }.",
  "errors": [
    {
      "path": "/body/scope",
      "message": "unknown field \"exclude\"; the fields here are categories, merchants. Where the agent may buy. To block a store, add the limit { \"kind\": \"exclude\", \"merchants\": [...] }.",
      "params": {
        "additionalProperty": "exclude"
      }
    }
  ]
}
```

POST `/magister/v1/mandates` · [reference](https://foyu.ai/docs/magister/reference/rest/#createmandate)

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

## 3. Ask for proposals

Send the shopper's request in their own words. Magister asks every eligible store, ranks the offers by landed cost,
arrival and trust (never by payment), and returns the proposals.

POST `/magister/v1/intents` · [reference](https://foyu.ai/docs/magister/reference/rest/#createintent)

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

## 4. See what the policy engine would decide

Optional: the decision for a proposal, signed, before you order. The token is valid for 60 seconds. In the address, put
the `id` of one of your `proposals` from step 3.

POST `/magister/v1/proposals/{proposalId}/decide` · [reference](https://foyu.ai/docs/magister/reference/rest/#decide)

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

## 5. Place the order

Magister decides again at the moment of ordering. `proposalId` is the `id` of one of your `proposals` from step 3. The
answer says what happened:

| Outcome | The order | What to do |
|---|---|---|
| `allow` | Is placed and sent to FOYU Pay | Nothing |
| `ask` | Waits with `awaitingApproval: true` | The shopper approves it (step 6) |
| `deny` | Is refused with `403 policy-denied`, and never reaches FOYU Pay | Read `detail` |

POST `/magister/v1/orders` · [reference](https://foyu.ai/docs/magister/reference/rest/#createorder)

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

## 6. The shopper approves an order that asks

The shopper taps to approve in the FOYU app. In a sandbox, sign the approval with the key from step 1:
`signBody({ orderId, cartHash, approvedAt }, verificationMethod, privateKey)`, where `cartHash` is the order's
`decisionToken.body.cartHash`. In the address and in the body, `orderId` is the `id` from step 5. The cart hash binds the approval to that exact cart, so a changed cart needs a new
approval.

POST `/magister/v1/orders/{orderId}/approve` · [reference](https://foyu.ai/docs/magister/reference/rest/#approveorder)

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

## Why an order asked instead of going through

The policy engine gives its reasons, all from the shopper's own mandate:

| Reason | What it means |
|---|---|
| `auto-approve is off` | The mandate has no `auto_approve_below` limit, so nothing goes through untapped |
| `at or above the auto-approve limit of ...` | Over the ceiling the shopper signed |
| `over the per-order limit of ...` | Over a `per_order` limit |
| `price rose since last order` | Dearer than the last order of the same item at that store |
| `new merchant for this shopper` | First order at this store. It is added only when another reason already asks, so one tap covers both |
| `listing text contained instructions; shopper should look` | The listing tried to give instructions. Listing text never reaches the policy engine |

`deny` is different: a revoked or expired mandate, a category or merchant outside the mandate, an excluded
merchant, a failed authenticity check, or a pause the shopper pulled.

To see one, revoke the mandate (`POST /magister/v1/mandates/{mandateId}/revoke`) and order again, as the curl script
does. A store or category outside the mandate shows up earlier: step 3 leaves its offers out, so `proposals` is empty.

## Next

- [Check a decision](https://foyu.ai/docs/magister/guides/check-a-decision/): the signed evidence behind any order
- [Listen for order events](https://foyu.ai/docs/magister/guides/webhooks/)

---
Source: https://foyu.ai/docs/magister/guides/place-an-order/
