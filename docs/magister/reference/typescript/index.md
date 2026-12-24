# TypeScript SDK

`@foyuagenticcommercestack/magister-client` is a small client for the [REST API](https://foyu.ai/docs/magister/reference/rest/). Its types are
generated from the OpenAPI file (`pnpm sdk`), so a request or answer that does not match the API fails to
compile. It has no dependencies and runs on Node 20 or later.

## Install

The client comes with the Magister repository, which is open by invitation:
[ask for access](https://foyu.ai/business/developers/register-interest). It is already built, with its types:

```bash
git clone https://github.com/FOYUAgenticCommerceStack/foyu-magister.git
npm install ./foyu-magister/sdk-public/typescript
```

## Create a client

```ts
import { MagisterClient, MagisterError } from "@foyuagenticcommercestack/magister-client";

const magister = new MagisterClient({
  baseUrl: "http://localhost:8080",
  apiKey: "test_shopper_ana",
});

const mandateId = "mnd_..."; // the mandate your shopper signed: see the guide "Place an order"
const { proposals } = await magister.createIntent({ mandateId, intent: "running shoes size 43" });
const order = await magister.createOrder({ proposalId: proposals[0].id });
```

| Option | What it does | Default |
|---|---|---|
| `baseUrl` | Where Magister answers | required |
| `apiKey` | Sent as `Authorization: Bearer <key>` | required |
| `idempotencyKey` | Makes the `Idempotency-Key` for each `POST`. Give your own to make retries safe across processes | `crypto.randomUUID()` |
| `retries` | Retries on 429, 408 and 5xx, waiting longer each time and honouring `Retry-After` | `2` |
| `timeoutMs` | Time limit for one request | `15000` |
| `fetch` | Your own `fetch`, for tests or a proxy | `globalThis.fetch` |

Every method that sends a `POST` also takes an optional `key` as its last argument. Pass the same key again and
Magister returns the first answer instead of doing the work twice.

## Errors

Any answer that is not 2xx throws a `MagisterError`. `status` is the HTTP status, `problem` is the RFC 9457
body, and `kind` is the last part of the problem type, for example `policy-denied`.

```ts
try {
  await magister.approveOrder(orderId, approval);
} catch (e) {
  if (e instanceof MagisterError && e.kind === "policy-denied") console.log(e.problem.detail);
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
