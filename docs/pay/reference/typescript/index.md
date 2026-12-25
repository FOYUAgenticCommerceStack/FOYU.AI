# TypeScript SDK

`@foyuagenticcommercestack/pay-sdk` is a small client for the [REST API](https://foyu.ai/docs/pay/reference/rest/), with no dependencies. It is
generated from the OpenAPI file (`pnpm gen`), and CI fails if it is out of date, so a request or answer that does not
match the API fails to compile. It runs on Node 20 or later.

## Install

The client comes with the Pay repository, which is open by invitation:
[ask for access](https://foyu.ai/business/developers/register-interest). It is already built, with its types:

```bash
git clone https://github.com/FOYUAgenticCommerceStack/foyu-pay.git
npm install ./foyu-pay/sdk-public/typescript
```

## Create a client

```ts
import { FoyuPayClient, FoyuPayError } from "@foyuagenticcommercestack/pay-sdk";

const pay = new FoyuPayClient({
  baseUrl: "http://localhost:8080",
  apiKey: process.env.FOYU_PAY_KEY,
});

const { feeQuote } = await pay.createFeeQuote({
  merchant: "demo-shoes",
  total: { amountMinor: 15900, currency: "SGD" },
});
```

| Option | What it does | Default |
|---|---|---|
| `baseUrl` | Where FOYU Pay answers | required |
| `apiKey` | Sent as `Authorization: Bearer <key>` | none |
| `idempotencyKey` | Makes the `Idempotency-Key` for each `POST`. Give your own to make retries safe across processes | `crypto.randomUUID()` |
| `fetch` | Your own `fetch`, for tests or a proxy | `globalThis.fetch` |

Every method that sends a `POST` also takes an optional `idempotencyKey` as its last argument. Send the same key
again and Pay returns the first answer instead of doing the work twice.

## Errors

Any answer that is not 2xx or 202 throws a `FoyuPayError`. `status` is the HTTP status and `problem` is the
RFC 9457 body, with `type`, `title`, `status` and `detail`.

```ts
try {
  await pay.captureCharge(chargeId);
} catch (e) {
  if (e instanceof FoyuPayError && e.status === 409) {
    // Held for shipment: Pay captures when a signed delivery proof arrives.
  } else {
    throw e;
  }
}
```

## Check a webhook

Pay signs every webhook with the endpoint's secret. Check the raw body before you trust it; anything older than
five minutes is refused.

```ts
import { verifyFoyuWebhook } from "@foyuagenticcommercestack/pay-sdk";

const ok = await verifyFoyuWebhook(secret, rawBody, request.headers.get("FOYU-Signature") ?? "");
```

## Methods

| Method | Route | What it does |
|---|---|---|
| `health` | `GET /healthz` | Liveness and readiness |
| `ready` | `GET /readyz` | Readiness: the database answers and the key directory is loaded (same checks as /healthz) |
| `getVersion` | `GET /v1/version` | Git commit, build time, package and API version, pinned contract hash and mode |
| `getOpenApi` | `GET /pay/v1/openapi.json` | This document |
| `listSigningKeys` | `GET /pay/v1/keys` | Public keys that verify FOYU Pay's signed records (active and retired) |
| `createFeeQuote` | `POST /pay/v1/fee-quotes` | Preview every fee before authorisation |
| `listCharges` | `GET /pay/v1/charges` | List this tenant's charges |
| `createCharge` | `POST /pay/v1/charges` | Instruct the partner to authorise a charge |
| `getCharge` | `GET /pay/v1/charges/{id}` | Get a charge |
| `confirmCharge` | `POST /pay/v1/charges/{id}/confirm` | After 3-D Secure: ask the partner whether the shopper finished |
| `captureCharge` | `POST /pay/v1/charges/{id}/capture` | Capture an authorised charge |
| `voidCharge` | `POST /pay/v1/charges/{id}/void` | Void an authorisation |
| `createRefund` | `POST /pay/v1/refunds` | Refund all or part of a captured charge |
| `listReturns` | `GET /pay/v1/charges/{id}/returns` | Returns and exchanges on a charge, with its order lines |
| `createReturn` | `POST /pay/v1/charges/{id}/returns` | Return lines of a captured charge: refund their value less any restocking fee |
| `createExchange` | `POST /pay/v1/charges/{id}/exchanges` | Exchange lines: charge the replacement under the same mandate, then refund the lines (needs refunds:write and charges:write) |
| `listDisputes` | `GET /pay/v1/disputes` | Disputes on this tenant's charges |
| `getDispute` | `GET /pay/v1/disputes/{id}` | Get a dispute by its partner id |
| `getEvidencePack` | `GET /pay/v1/disputes/{id}/evidence-pack` | Preview the evidence pack FOYU would send for this dispute |
| `submitDisputeEvidence` | `POST /pay/v1/disputes/{id}/evidence` | Build the evidence pack and submit it through the partner's dispute API now |
| `getSignedReceipt` | `GET /pay/v1/receipts/{id}/signed` | Signed receipt of a completed order: what was asked, decided, charged and refunded, with its ledger entry hashes |
| `getOrderPart` | `GET /pay/v1/receipts/{id}/order-part` | FOYU Pay's own signed part of the order file: what was captured and given back for this order and cart |
| `getReceipt` | `GET /pay/v1/receipts/{id}` | Get the receipt of a charge (by receipt or charge id) |
| `listLedger` | `GET /pay/v1/ledger` | Ledger entries for this tenant's mandates |
| `getLedgerProof` | `GET /pay/v1/ledger/entries/{id}/proof` | Merkle inclusion proof of a ledger entry in its day's root |
| `listLedgerAnchors` | `GET /pay/v1/ledger/anchors` | Daily signed Merkle anchors of the ledger, in chain order |
| `listWebhookEndpoints` | `GET /pay/v1/webhook-endpoints` | List webhook endpoints |
| `createWebhookEndpoint` | `POST /pay/v1/webhook-endpoints` | Register an https endpoint for events (the secret is shown once) |
| `deleteWebhookEndpoint` | `DELETE /pay/v1/webhook-endpoints/{id}` | Disable a webhook endpoint |
| `listEvents` | `GET /pay/v1/events` | Events for this tenant (the same ones webhooks deliver) |
| `submitProof` | `POST /pay/v1/proofs` | Apply a signed delivery proof: capture on shipment, refund on non-delivery |
| `reauthoriseCharge` | `POST /pay/v1/charges/{id}/reauthorise` | Re-authorise a held charge as a merchant-initiated transaction under its mandate |
| `listPools` | `GET /pay/v1/pools` | Pools this tenant opened |
| `createPool` | `POST /pay/v1/pools` | Open a pool: members authorise on join, capture on fill, void on expiry (not used by FOYU Magister pools, which hold each member's own charge) |
| `getPool` | `GET /pay/v1/pools/{id}` | Get a pool |
| `joinPool` | `POST /pay/v1/pools/{id}/members` | Join a pool with an authorised charge (not used by FOYU Magister pools) |
| `getWallet` | `GET /pay/v1/wallet` | Mandate Wallet: mandates, orders, dividend grants and claims (no balance) |
| `listDividends` | `GET /pay/v1/dividends` | Result Dividend grants, one by one (never a total) |
| `submitPriceObservation` | `POST /pay/v1/price-observations` | Price-Guard: a Magister-signed lower price refunds the difference automatically |
| `listClaims` | `GET /pay/v1/claims` | Auto-Claims paid for the shopper (price drops, non-delivery, partial delivery) |
| `getVault` | `GET /pay/v1/vault` | Commerce Vault with Merkle inclusion proofs |
| `exportVault` | `GET /pay/v1/vault/export` | Download the Commerce Vault as JSON |
| `listTrustScores` | `GET /pay/v1/trust` | Trust Scores of every merchant and agent (partner risk signal only) |
| `getMerchantTrust` | `GET /pay/v1/trust/merchants/{id}` | A merchant's Trust Score (partner risk signal only) |
| `getAgentTrust` | `GET /pay/v1/trust/agents/{id}` | An agent's Trust Score (partner risk signal only) |
| `listReferrals` | `GET /pay/v1/referrals` | Referrals made with this key |
| `createReferral` | `POST /pay/v1/referrals` | Refer a new merchant (hook: referral.qualified after its first settled orders) |

---
Source: https://foyu.ai/docs/pay/reference/typescript/
