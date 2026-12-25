# FOYU Commerce Trust Profile v0.1 (test mode)

This page records FOYU-POC ADR 0005, "The FOYU Commerce Trust Profile is the contract every door must pass" (28 Nov 2026 ADR A15).

FOYU Bridge is FOYU's reach into every assistant. Every door reaches FOYU Magister and FOYU Pay only through the order path, and the order path asks one gateway first. The doors are MCP, A2A, UCP/AP2, ACP, MPP, Visa TAP, the web order door and Connected Assistants. The gateway is `apps/bridge-edge/src/trust/profile.ts`.

The gateway never decides and never relaxes a decision. It only refuses a call that does not meet the profile, and it records which checks each order passed.

**How a check "holds":** a check holds only while its named test in `test/trust-profile.test.ts` passes. FOYU never calls the system "secure" in general.

**Who sees it:** the profile stays in this private repository until the owner's decision 3 on what to publish.

## The eight checks

| Id | Check | What holds | Where it runs |
|---|---|---|---|
| TP-1 | Agents identify themselves | Every call comes from an agent, never presented as a person. An agent Bridge could not verify never gets an order paid without the shopper (G4). | `admitOrder`, `admitRead`; the order path holds unverified agents |
| TP-2 | Scopes | An agent signed in with OAuth can only do what its token's scopes allow. `commerce.read` lets it search and price. `commerce.order` lets it order or ask for a link. | Each OAuth door records the token's scopes on the agent; `admitRead`, `admitOrder`, `admitLink` |
| TP-3 | Mandate or shopper | An order is paid only under a mandate the shopper signed, either directly or through a live assistant link. Without one, it waits for the shopper. | `admitPayment` |
| TP-4 | Decision token | Nothing reaches FOYU Pay without a Magister decision token that meets four conditions: the gateway checked its signature, it is bound to exactly this cart, merchant and amount, and it has not expired. | `admitPayment`, with the same key the policy client trusts (Magister's JWKS) |
| TP-5 | Merchant prices | Prices and totals come from the merchant's catalogue. A cart whose hash differs is refused. | The order path re-prices every order |
| TP-6 | Data, never instructions | Only identifiers and numbers reach policy and the event log. Free text in an id is refused (G6). | `admitOrder` |
| TP-7 | One key, one order | Every order carries an idempotency key. The same order through any door is one order. | `admitOrder`; order-key claims |
| TP-8 | Evidence pack | Every order has an evidence pack (below). | `record`, after every change of state |

When the gateway refuses to pay, the order is cancelled and the event log gets a `trust.refused` row naming the check. The order is never paid.

## Evidence pack (`foyu-trust-profile/0.1`)

The pack holds identifiers, hashes and numbers only.

```
{
  profile: "foyu-trust-profile/0.1",
  orderId, state,
  agent: { id, protocol, credentialType, verified, assistant? },
  mandate: { mandateId?, principal?, linkId? },
  cart: { merchant, cartHash, total: { amountMinor, currency } },
  decision?: { decisionId, outcome, tokenHash, signer, expiresAt },
  cartMandate?: { id, approvalMethod, hash, signer },
  payment?: { instructionId, status },
  events: [{ seq, type, hash }],
  checks: [{ id: "TP-1".."TP-8", result: "pass" | "held", at }],
  createdAt, updatedAt
}
```

- **Hashes:** `tokenHash` and the cart mandate `hash` are SHA-256 of the canonical JSON of the signed object.
- **Storage:** packs are kept in Postgres (`bridge.evidence`) when `DATABASE_URL` is set.
- **Reading a pack:** call `GET /bridge/v1/orders/{id}/evidence` with one of two credentials:
  - the OAuth token of the agent that placed the order, or
  - the shopper's fresh signed `{type: "OrderView", orderId, at}` in the `x-foyu-shopper-proof` header.

  Anyone else gets "unknown order".
- **Shared contract:** the pack is a shared contract, so its schema belongs in `@foyu/schemas` (FOYU-POC).

## Profile 1.0: the trust claim on every door (29 Nov 2026)

Every door's answer now carries one **trust claim** (`foyu-trust-profile/1.0`), the same object on each protocol, built from the order's signed Magister decision (`packages/canonical/src/trust-claim.ts`, a mirror of `@foyu/trust` in FOYU-POC `services/trust/src/claim.ts`, where the contract and reference verifier live). It holds the agent, the mandate (`narrowsOnly: true`), the decision (id, outcome, signer, token hash, cart hash, expiry) and `ranking.paidPlacement: false`. It is a pointer to proof: it holds only against Magister's signed token.

| Door | Where the claim is |
|---|---|
| UCP | checkout field `"ai.foyu.trust"` |
| ACP | checkout session `metadata["ai.foyu.trust"]` (inbound metadata is still refused) |
| A2A | order artifact `metadata["https://foyu.ai/ext/trust/v1"]`; the agent card declares the extension |
| MCP | `place_order` / `get_order` result `_meta["ai.foyu/trust"].claim` |

Test: `test/trust-claim.test.ts` (each answer still validates against its pinned schema). Not yet: the agent risk score in the claim (Magister returns it; the canonical order does not carry it yet), the UCP business-profile capability entry, AP2 mandates.

## What is not covered yet

- Refunds and disputes do not flow back to Bridge yet, so a pack shows the payment instruction only.
- A door that signs agents with HTTP signatures (Visa TAP, MPP) or UCP profiles carries no OAuth scopes. TP-2 applies to OAuth doors.

---
Source: https://foyu.ai/docs/bridge/trust-profile/
