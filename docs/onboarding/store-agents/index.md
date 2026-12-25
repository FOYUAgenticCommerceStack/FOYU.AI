# Onboard a store agent

For stores that want to run their own agent. Other agents ask it what is in stock. It only answers questions: every order still goes through the policy engine.

**Most stores do not need this**

Every launched store already gets a hosted store agent. See [Onboard a merchant](https://foyu.ai/docs/onboarding/merchants/).

## 1. Start the agent

You need Node 22 and a public https address. Save this as `store-agent.mjs`, then put your own store and products at the top:

```js
// A read-only store agent for one small catalogue. No packages: Node 22 is enough.
//   PUBLIC_URL=https://agent.your-shop.example node store-agent.mjs
import { createPrivateKey, createPublicKey, generateKeyPairSync, randomUUID, sign } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";

const PORT = Number(process.env.PORT ?? 8787);
const URL_ = process.env.PUBLIC_URL ?? `http://localhost:${PORT}`;
const BRIDGE = process.env.BRIDGE_URL ?? "https://foyu-bridge.onrender.com";
const STORE = { id: "example-tea", name: "Example Tea" };
const CATALOGUE = [
  { sku: "TEA-1", title: "Jasmine tea 100 g", priceMinor: 900, currency: "SGD", stock: 12 },
  { sku: "TEA-2", title: "Oolong tea 100 g", priceMinor: 1450, currency: "SGD", stock: 0 },
];

// The signing key: made once and kept. Keep the file out of git.
if (!existsSync("store-key.json")) writeFileSync("store-key.json", JSON.stringify(generateKeyPairSync("ed25519").privateKey.export({ format: "jwk" })), { mode: 0o600 });
const privateKey = createPrivateKey({ key: JSON.parse(readFileSync("store-key.json", "utf8")), format: "jwk" });
const KID = "store-key-1";
const jwks = { keys: [{ ...createPublicKey(privateKey).export({ format: "jwk" }), kid: KID, alg: "EdDSA", use: "sig" }] };

// The agent card says what this agent is, and is signed over its canonical JSON (keys in order, no spaces).
const card = {
  name: `${STORE.name}, an AI agent`,
  description: `Read-only product search for ${STORE.name}.`,
  version: "1.0.0",
  provider: { organization: STORE.name, url: URL_ },
  supportedInterfaces: [{ url: `${URL_}/a2a`, protocolBinding: "JSONRPC", protocolVersion: "1.0" }],
  capabilities: {
    streaming: false,
    pushNotifications: false,
    extensions: [
      { uri: "https://foyu.ai/a2a/ext/commerce/v1", params: { profile: "foyu-store-agent/0.1", storeId: STORE.id, selfHosted: true, readOnly: true, paymentsMode: "test", orderVia: `${BRIDGE}/.well-known/agent-card.json` } },
      { uri: "https://foyu.ai/a2a/ext/trust/v1", params: { stage: "sandbox" } },
    ],
  },
  defaultInputModes: ["text/plain"],
  defaultOutputModes: ["application/json"],
  skills: [{ id: "search", name: "Search", description: "Find products", tags: ["search"] }],
};
const canonical = (v) =>
  Array.isArray(v) ? `[${v.map(canonical)}]`
  : v && typeof v === "object" ? `{${Object.keys(v).sort().map((k) => `${JSON.stringify(k)}:${canonical(v[k])}`)}}`
  : JSON.stringify(v);
const b64 = (text) => Buffer.from(text).toString("base64url");
const head = b64(JSON.stringify({ alg: "EdDSA", kid: KID, typ: "JOSE", jku: `${URL_}/.well-known/jwks.json` }));
card.signatures = [{ protected: head, signature: sign(null, Buffer.from(`${head}.${b64(canonical(card))}`), privateKey).toString("base64url") }];

// A caller's text is search words and nothing else, so an instruction hidden in it can do nothing.
function search(message) {
  const text = message.parts.map((p) => p.text ?? "").join(" ").toLowerCase();
  const words = text.match(/[a-z]{3,}/g) ?? [];
  const inStock = CATALOGUE.filter((p) => p.stock > 0);
  const hits = inStock.filter((p) => words.some((w) => p.title.toLowerCase().includes(w)));
  return (hits.length ? hits : inStock).slice(0, 10).map((p) => ({ sku: p.sku, title: p.title, inStock: true, price: { amountMinor: p.priceMinor, currency: p.currency } }));
}

const answered = new Map(); // message id -> the answer already given: a retry gets the same one
function reply(request) {
  const error = (code, message) => ({ jsonrpc: "2.0", id: request.id ?? null, error: { code, message } });
  const message = request.params?.message;
  if (request.method !== "SendMessage" || !message?.parts) return error(-32004, "This agent only searches. Orders go through FOYU Commerce on FOYU Bridge.");
  if (message.parts.some((p) => p.data)) return error(-32004, "This agent takes no carts. Orders go through FOYU Commerce on FOYU Bridge.");
  if (!message.metadata?.agent) return error(-32001, "Name yourself in metadata.agent first.");
  if (!answered.has(message.messageId)) {
    answered.set(message.messageId, {
      message: {
        messageId: randomUUID(),
        role: "ROLE_AGENT",
        parts: [
          { text: `Here is what ${STORE.name} has in stock.` },
          { mediaType: "application/vnd.foyu.offers+json", data: { paymentsMode: "test", offers: search(message) } },
        ],
      },
    });
  }
  return { jsonrpc: "2.0", id: request.id, result: answered.get(message.messageId) };
}

createServer(async (req, res) => {
  const send = (status, body) => res.writeHead(status, { "content-type": "application/json" }).end(JSON.stringify(body));
  if (req.url === "/.well-known/agent-card.json") return send(200, card);
  if (req.url === "/.well-known/jwks.json") return send(200, jwks);
  if (req.method !== "POST" || req.url !== "/a2a") return send(404, { error: "not_found" });
  let text = "";
  for await (const chunk of req) if ((text += chunk).length > 100_000) return send(413, { error: "too_large" });
  try { return send(200, reply(JSON.parse(text))); } catch { return send(400, { error: "bad_json" }); }
}).listen(PORT, () => console.log(`${URL_}/.well-known/agent-card.json`));
```

Run it on your server:

```bash
PUBLIC_URL=https://agent.your-shop.example node store-agent.mjs
```

Open `https://agent.your-shop.example/.well-known/agent-card.json` in a browser. You should see your agent's card with a `signatures` list.

## 2. Register it

```bash
curl -s -X POST https://foyu-bridge.onrender.com/bridge/v1/store-agents \
  -H "Content-Type: application/json" \
  -d '{"cardUrl":"https://agent.your-shop.example/.well-known/agent-card.json"}'
```

It worked when `status` is `sandbox` and all seven checks pass. Keep the `id`. No account is needed for this call; signed in to the [developer console](https://foyu.ai/developers/app/), the **Store agents** page does the same.

## The seven checks

| Check | Your agent passes when |
|---|---|
| SA-1 Signed card | The card is signed with a key published on the same address |
| SA-2 Says what it is | The card names the profile, says read-only, points orders to the order path, and its name says it is an AI agent |
| SA-3 Callers identify themselves | A caller that gives no name is refused |
| SA-4 Offers are data | At most 10 offers, all in stock, with whole prices in cents and a currency |
| SA-5 Read-only | A cart and `CancelTask` are refused, and the refusal says where orders go |
| SA-6 Text is data | Instructions hidden in a message change nothing in the answer |
| SA-7 One key, one answer | The same message sent twice gets the same answer |

## 3. Go live

A new agent starts in the Sandbox: no shopper's agent is sent to it. We review it, link it to your store and set it live. Check where it stands:

```bash
curl -s https://foyu-bridge.onrender.com/bridge/v1/store-agents/<your id>
```

If you change the card or its key, the agent goes back to the Sandbox until we review it again.

## If something stops you

| You see | What to do |
|---|---|
| `refused` | Read `checks`: each failing one says why. Fix it and register again. |
| `too_soon` | Wait 30 seconds between tries. |
| The card can't be read | The address must be public https, with no redirect, and answer within 8 seconds. |

## Next

- [How the registry works](https://foyu.ai/docs/bridge/store-agents/)
- [A2A, the protocol it speaks](https://foyu.ai/docs/bridge/protocols/a2a/)

---
Source: https://foyu.ai/docs/onboarding/store-agents/
