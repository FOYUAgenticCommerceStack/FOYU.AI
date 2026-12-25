# FOYU Pay architecture

FOYU Pay is FOYU's Fintech Kernel. It **sends instructions** to a
licensed payment partner and **keeps the books**. It never holds money and never sees card numbers or bank
details (guardrails G1 and G2). No key for real money, no live mode and no switch for real money exists.

## The picture in one paragraph
A shopper's agent (through FOYU Magister) asks Pay to charge an order. Pay checks the signed cart mandate and the
signed policy decision, shows every fee, then tells the partner (Stripe Connect or Adyen for Platforms) to
authorise a **direct charge on the merchant's own account**, with FOYU's fee as an application fee. The money goes
from the shopper's card to the merchant at the partner. FOYU's ledger records only FOYU's fee and an off-balance memo of the order. When FOYU Promise or Magister signs a delivery proof, Pay tells the
partner to capture (or refund). Workers reconcile against the partner's reports, deliver webhooks and release holds.

```
 Magister / apps ──HTTPS──► pay-api ──► kernel ──► partner adapter ──► Stripe / Adyen
                              │           │
                              │           └──► Postgres: instructions, ledger (hash chain), events, nonces
                              │
 partners ──webhooks──► pay-api       workers: webhooks, reconciliation (+ daily anchors), payouts, holds
```

## Processes (docker compose)
| Service | What it runs | Port |
|---|---|---|
| `postgres` | Postgres 16 (published on 127.0.0.1 only) | 5432 |
| `pay-api` | The HTTP API (`src/api`), OpenAPI at `openapi/pay-v1.json` | 8080 |
| `pay-worker-webhooks` | Delivers outgoing webhooks with retries | |
| `pay-worker-reconciliation` | Daily reconciliation against partner reports; signs ledger anchors | |
| `pay-worker-holds` | Voids expired holds and abandoned 3-D Secure, flags re-authorisation, submits dispute evidence | |
| `consoles` | Merchant, partner, developer and shopper consoles (read-mostly) | 3000 |
| `partner-sim` | Stripe and Adyen test APIs, with chaos controls | 12111-12113 |
| `trust-sim` | FOYU ID and Magister stand-in: keys, mandates, decisions, proofs | 8090 |
| `otel-collector` | Traces and metrics | 4318 |

The two simulators exist only for local runs and tests. With real Stripe or Adyen test keys, point
`STRIPE_API_BASE` / `ADYEN_API_BASE` at the partner instead (see `.env.example`).

## Code map
| Area | Files | Job |
|---|---|---|
| Gate | `mandates.ts`, `decision-token.ts`, `controls.ts` | Signed mandate, signed policy decision under 60 s old, limits, kill switch |
| Kernel | `kernel.ts` | The state machine of one instruction: authorise, capture, void, refund, dispute, re-authorise |
| Lifecycles | `lifecycle.ts` | The instruction and dispute lifecycles as declarative tables the kernel consults (diagrams: `docs/lifecycle.md`) |
| Replay | `replay.ts`, `tools/replay.ts`, `sim/workload.ts` | `pnpm replay`: rebuild state from the posting and event logs and diff it with the stored state |
| Metering | `metering.ts` | Sub-minor usage summed exactly and settled once per payer and currency (ADR 0005) |
| Money maths | `splits.ts`, `fee-quote.ts`, `posting-model.ts`, `fx.ts` | Shares, the fee quote shown before authorisation, pro-rata reversals, FX quotes |
| Books | `ledger.ts`, `anchor.ts`, `postgres.ts`, `store.ts` | Double entry, hash chain, daily signed anchors, append-only storage |
| Partners | `partner.ts`, `adyen.ts`, `routing.ts`, `rails.ts`, `webhooks.ts` | Adapters, failover, bank rails, partner webhooks |
| Evidence | `proof.ts`, `held-funds.ts`, `pools.ts`, `disputes.ts`, `receipts.ts` | Pay-on-Proof, holds, dispute packs, receipts |
| Reconciliation | `reconciliation.ts`, `recon-runs.ts`, `recon-import.ts` | Matching, breaks, the 99.9% / 48 h targets |
| Merchant and shopper | `merchant/`, `shopper/` | Trust Score, wallet, dividends |
| Keys | `keys/signer.ts` | Signing through a KMS slot, rotation, published keys |
| Runtime | `runtime/`, `api/`, `bin/` | Config, wiring, HTTP, workers, telemetry |

## How safety is built in
- **Zero custody (G1).** Direct charges only; no account for client money; a 1M-sequence property test in CI.
- **No card data (G2).** Only partner tokens and mandate ids; `assertNoCardData` refuses card-like numbers anywhere.
- **No instruction without consent.** A signed cart mandate and a signed, fresh policy decision from the
  deterministic policy engine. No model code runs in Pay.
- **Idempotency.** Every write takes an `Idempotency-Key`; the instruction is claimed by that key in the database,
  and every partner call carries a derived key, so a retry never creates a second charge.
- **Failover without doubles.** Pay moves to the next partner only on a definite refusal. An unknown outcome
  (timeout) retries the same partner with the same key.
- **Books you can trust.** Each entry balances; tables are append-only; entries are hash-chained; each day is
  anchored with an Ed25519 signature that anyone can check against `/pay/v1/keys`.
- **Concurrency.** One ledger writer at a time: an in-process lock plus a Postgres advisory lock. Ledger
  commits run at read committed after taking that lock; other multi-statement writes are serialisable and retried
  when Postgres cannot serialise them; single statements run at read committed.

## Real money is configuration, but the switch is not built
`PAY_MODE=live`, live keys (`sk_live_`, Adyen live endpoints) and `PAY_RAIL_X402` are refused at start-up
(`src/runtime/config.ts`). Adding it needs a signed partner contract, counsel's sign-off and the owner's
explicit go-ahead, and then a reviewed change to that file.

## Related documents
API: `docs/api.md` and `openapi/pay-v1.json`.
Decisions: `docs/decisions/`. Runbooks: `docs/runbooks/`. Threat model: `docs/security/stride.md`.

---
Source: https://foyu.ai/docs/pay/architecture/
