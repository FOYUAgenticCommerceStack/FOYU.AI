# Onboard an outside assistant

For teams whose assistant or agent shops for its own users. It signs in as itself, never as a person, and can order only after that person links it and sets limits.

**Using Claude, Claude Code or another MCP client yourself?**

You do not need this page. [Connect your assistant](https://foyu.ai/docs/mcp/) takes one address.

## How it works

1. Your assistant signs in with its own key.
2. It finds products and prices a cart. No person is needed for this.
3. The first time it asks to order for someone, the answer holds a link. That person opens it, sees who is asking, sets limits and confirms with their passkey.
4. After that, the policy engine decides each order against those limits: placed, waiting for the person's yes, or refused.

## 1. Make your key

You need Node 22. Save this as `first-call.mjs`:

```js
// An outside assistant's first call: sign in with your own key, search, price a cart, ask to order.
//   node first-call.mjs                          makes your key and prints the public half to send us
//   ASSISTANT_ID=<your id> node first-call.mjs   runs the calls. No packages: Node 22 is enough.
import { createPrivateKey, generateKeyPairSync, randomUUID, sign } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";

const BRIDGE = process.env.BRIDGE_URL ?? "https://foyu-bridge.onrender.com";
const FILE = "assistant-key.json"; // your private key: keep it out of git
if (!existsSync(FILE)) writeFileSync(FILE, JSON.stringify(generateKeyPairSync("ed25519").privateKey.export({ format: "jwk" })), { mode: 0o600 });
const jwk = JSON.parse(readFileSync(FILE, "utf8"));
const id = process.env.ASSISTANT_ID;
if (!id) {
  console.log("Send us this public key:", JSON.stringify({ kty: jwk.kty, crv: jwk.crv, x: jwk.x }));
  process.exit(0);
}

// 1. A five-minute token, for a statement signed with your key (RFC 7523).
const part = (o) => Buffer.from(JSON.stringify(o)).toString("base64url");
const now = Math.floor(Date.now() / 1000);
const body = `${part({ alg: "EdDSA", typ: "JWT" })}.${part({ iss: id, sub: id, aud: `${BRIDGE}/oauth/token`, iat: now, exp: now + 60, jti: randomUUID() })}`;
const signature = sign(null, Buffer.from(body), createPrivateKey({ key: jwk, format: "jwk" })).toString("base64url");
const signIn = await fetch(`${BRIDGE}/oauth/token`, {
  method: "POST",
  body: new URLSearchParams({
    grant_type: "client_credentials",
    client_assertion_type: "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
    client_assertion: `${body}.${signature}`,
  }),
});
const { access_token: token, ...refused } = await signIn.json();
if (!token) throw new Error(`Sign-in refused: ${JSON.stringify(refused)}`);

// 2. The tools, over MCP. FOYU-End-User is your own name for the person you act for: never their email.
const VERSION = "2026-07-28";
async function call(name, args) {
  const res = await fetch(`${BRIDGE}/mcp`, {
    method: "POST",
    headers: {
      authorization: `Bearer ${token}`,
      "content-type": "application/json",
      accept: "application/json, text/event-stream",
      "mcp-protocol-version": VERSION,
      "foyu-end-user": "person-1",
    },
    body: JSON.stringify({
      jsonrpc: "2.0",
      id: randomUUID(),
      method: "tools/call",
      params: {
        name,
        arguments: args,
        _meta: {
          "io.modelcontextprotocol/protocolVersion": VERSION,
          "io.modelcontextprotocol/clientCapabilities": {},
          "io.modelcontextprotocol/clientInfo": { name: id, version: "1" },
        },
      },
    }),
  });
  const answer = await res.json();
  return answer.result?.structuredContent ?? answer.result ?? answer.error;
}

const found = await call("find_products", { query: process.argv[2] ?? "oat milk" });
const pick = found.products?.[0]?.offers?.[0];
if (!pick) throw new Error(`Nothing found: ${JSON.stringify(found)}`);
console.log(`Found: ${pick.title}, ${pick.price.amountMinor / 100} ${pick.price.currency}, sku ${pick.sku}`);

const { cart } = await call("create_cart", { merchant_id: pick.merchantId, lines: [{ sku: pick.sku, quantity: 1 }] });
console.log(`Cart: ${cart.id}, total ${cart.totals.find((t) => t.type === "total").amountMinor / 100} ${cart.currency}`);

// 3. Ask to order. The first time, the answer holds the link your person opens to connect you and set their limits.
const order = await call("place_order", { cart_id: cart.id, idempotency_key: `first-order-${cart.id}` });
console.log("Order:", order.message ?? JSON.stringify(order, null, 2));
```

Run it once with no settings. It makes your private key in `assistant-key.json` and prints the public half:

```bash
node first-call.mjs
```

## 2. Get your id

[Register your interest](https://foyu.ai/business/developers/register-interest) and include your assistant's name and the public key it printed. We answer with your assistant's id. Never send the private key.

## 3. Make your first call

```bash
ASSISTANT_ID=<your id> node first-call.mjs "oat milk"
```

It worked when you see a product, a cart with a total, and an answer that asks for a link:

```text
Found: Oat milk 1 litre, 5.2 SGD, sku MILK-OAT-1L
Cart: cart_8b9ec79d1bb444d2e9d9, total 5.2 SGD
Order: this assistant is not linked to a FOYU shopper yet: ask the shopper to open https://foyu.ai/app/connect?code=KZ3Q9ADH in the FOYU app and confirm (code KZ3Q9ADH, valid until 2026-12-24T02:26:30.165Z)
```

## 4. Link a person

Show the link from the answer to your user. The code works once and lasts 15 minutes. When they have confirmed, ask to order again with the same `foyu-end-user` value: your own name for that person, such as an internal id. Do not put an email or a real name in it.

| The order's answer | What to do |
|---|---|
| Placed | Tell the person. Use `get_order` for its status. |
| Waiting for the person | Show them the approval link in the answer. You can never approve for them. |
| Refused | Show the reason. Do not try to work around it. |

## 5. Send the same key when you retry

`idempotency_key` names one order. If a call fails on the network, send it again with the same key and the order is placed once.

## Other ways in

| Your agent speaks | Read |
|---|---|
| MCP, as above | [MCP](https://foyu.ai/docs/bridge/protocols/mcp/) |
| A2A | [A2A](https://foyu.ai/docs/bridge/protocols/a2a/) |
| UCP or ACP | [UCP](https://foyu.ai/docs/bridge/protocols/ucp/), [ACP](https://foyu.ai/docs/bridge/protocols/acp/) |
| Signed web requests | [Prove who your agent is](https://foyu.ai/docs/bridge/outside-agents/): publish your keys on your own domain, with nothing to send us |

## If something stops you

| You see | What to do |
|---|---|
| `invalid_client` | The id is wrong, or the public key we hold is not the one in `assistant-key.json`. |
| `invalid_token` | The token lasts five minutes. Sign in again. |
| `not_allowed` with a link | Expected the first time. See [step 4](#link). |

---
Source: https://foyu.ai/docs/onboarding/assistants/
