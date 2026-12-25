# TypeScript SDK

`@foyuagenticcommercestack/magister-client` is a small client for the [REST API](https://foyu.ai/docs/magister/reference/rest/). Its types are
generated from the OpenAPI file (`pnpm sdk`), so a request or answer that does not match the API fails to
compile. It has no dependencies and runs on Node 20 or later.

## Install

The client comes with the Magister repository, which is open by invitation:
[join the waiting list](https://foyu.ai/business/developers/register-interest). It is already built, with its types:

```bash
git clone https://github.com/FOYUAgenticCommerceStack/foyu-magister.git
npm install ./foyu-magister/sdk-public/typescript
```

## A first order

This runs as it is against a sandbox on your machine (`pnpm serve` in the Magister repository). An Ed25519 key made
on the spot stands in for the shopper's passkey.

```ts
import { generateKeyPairSync, randomUUID, sign } from "node:crypto";
import { MagisterClient, MagisterError } from "@foyuagenticcommercestack/magister-client";

const magister = new MagisterClient({
  baseUrl: process.env.FOYU_MAGISTER_URL ?? "http://localhost:8080",
  apiKey: process.env.FOYU_MAGISTER_KEY ?? "test_shopper_ana",
});

// The shopper's key, and a signature over the canonical JSON of a body (keys sorted at every level, no spaces).
const shopper = "did:foyu:shopper:ana";
const verificationMethod = `${shopper}#sdk-${randomUUID().slice(0, 8)}`;
const { publicKey, privateKey } = generateKeyPairSync("ed25519");
const sorted = (v: unknown): unknown =>
  Array.isArray(v) ? v.map(sorted)
  : v && typeof v === "object" ? Object.fromEntries(Object.entries(v).sort(([a], [b]) => (a < b ? -1 : 1)).map(([k, x]) => [k, sorted(x)]))
  : v;
const signBody = <T>(body: T) => ({
  body, verificationMethod, signature: sign(null, Buffer.from(JSON.stringify(sorted(body))), privateKey).toString("base64"),
});
await magister.registerKey({ verificationMethod, publicKeyJwk: { kty: "OKP", crv: "Ed25519", x: publicKey.export({ format: "jwk" }).x! } });

// What the shopper's agent may do: running shoes, SGD 500 an order at most, no tap under SGD 200.
const mandateId = `mnd_${randomUUID().slice(0, 8)}`;
await magister.createMandate(signBody({
  id: mandateId,
  principal: shopper,
  agent: "did:foyu:agent:ana-assistant",
  scope: { categories: ["footwear"] },
  limits: [
    { kind: "per_order", max: { amountMinor: 50_000, currency: "SGD" } },
    { kind: "auto_approve_below", max: { amountMinor: 20_000, currency: "SGD" } },
  ],
  validFrom: "2026-01-01T00:00:00.000Z",
  validTo: "2030-12-31T00:00:00.000Z",
}));

const { proposals } = await magister.createIntent({ mandateId, intent: "running shoes size 43" });
let order = await magister.createOrder({ proposalId: proposals[0]!.id });
console.log(order.id, order.decision.outcome, order.state);
```

An order that asks waits for the shopper. Their approval is a signature over that exact cart:

```ts
if (order.awaitingApproval) {
  const { cartHash } = order.decisionToken!.body;
  order = await magister.approveOrder(order.id, {
    signed: signBody({ orderId: order.id, cartHash, approvedAt: new Date().toISOString() }),
  });
}
```

## Client options

| Option | What it does | Default |
|---|---|---|
| `baseUrl` | Where Magister answers | required |
| `apiKey` | Sent as `Authorization: Bearer <key>` | required |
| `idempotencyKey` | Makes the `Idempotency-Key` for each `POST`. Give your own to make retries safe across processes | `crypto.randomUUID()` |
| `retries` | Retries on 429, 408 and 5xx, waiting longer each time and honouring `Retry-After` | `2` |
| `timeoutMs` | Time limit for one request | `15000` |
| `fetch` | Your own `fetch`, for tests or a proxy | `globalThis.fetch` |

Every method that sends a `POST` also takes an optional `key`. Pass the same key again and Magister returns the first
answer instead of doing the work twice. `key` is the last argument, except in two methods that have one more after it:
`revokeMandate(mandateId, key, body)` and `refundOrder(orderId, amount, key, refundRequestId)`. Pass `undefined` for an
argument you don't need.

## Errors

Any answer that is not 2xx throws a `MagisterError`. `status` is the HTTP status, `problem` is the RFC 9457
body, and `kind` is the last part of the problem type, for example `policy-denied`.

```ts
const later = await magister.createIntent({ mandateId, intent: "running shoes size 43" });
await magister.revokeMandate(mandateId); // the shopper takes the mandate back
try {
  await magister.createOrder({ proposalId: later.proposals[0]!.id });
} catch (e) {
  if (e instanceof MagisterError && e.kind === "policy-denied") console.log(e.problem.detail); // mandate revoked
  else throw e;
}
```

## Methods

| Area | Methods |
|---|---|
| Keys and mandates | `registerKey`, `createMandate`, `getMandate`, `revokeMandate` |
| Intents and proposals | `createIntent`, `createBasket`, `getIntent`, `getProposal`, `decide`, `approveProposal` |
| Orders | `createOrder`, `listOrders`, `getOrder`, `approveOrder`, `advanceOrder`, `recordDeliveryEvent`, `cancelOrder`, `refundOrder`, `createOrderReturn`, `getEvidence`, `getOrderPayment`, `getOrderReceipt`, `getOrderFile`, `addOrderPart`, `getShopperRewards`, `sendDisputeEvidence` |
| Pools | `createPool`, `getPool`, `joinPool`, `closePool`, `submitPoolBid`, `getPoolAward` |
| Procurement | `createRfq`, `getRfq`, `counterRfq`, `acceptRfq`, `declineRfq`, `replayRfq` |
| Agents | `registerAgent`, `getAgent`, `certifyAgent`, `revokeAgent` |
| Webhooks and safety | `createWebhook`, `listWebhooks`, `deleteWebhook`, `pauseAll` |
| Stores | `registerStore`, `listStores`, `getStore`, `updateStore`, `getStoreMetrics` |
| Standing orders | `createStandingOrder`, `listStandingOrders`, `getStandingOrder`, `setStandingOrderStatus`, `runStandingOrder`, `getLimits` |
| Sandbox | `getSandboxCases`, `runSandbox`, `getSandboxRun` |
| Protocols | `decideCart`, `decideToolWrite`, `cartPaid`, `mcp`, `getProtocols` |
| Discovery | `agentCard`, `jwks`, `revocations`, `health`, `version`, `readiness` |

Each method maps to one route in the [REST API](https://foyu.ai/docs/magister/reference/rest/). The types for every request and answer are exported
as `Schemas`, for example `Schemas["Order"]`.

---
Source: https://foyu.ai/docs/magister/reference/typescript/
