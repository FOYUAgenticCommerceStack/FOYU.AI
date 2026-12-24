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
