# Architecture decision records

Each record states one decision as the code already implements it, why, and which files and tests hold it.
They were written on 1 Dec 2026 from the code on `main` (commit `ed84b12`), so they describe what is, not a plan.

| ADR | Decision | Status |
|---|---|---|
| [0001](https://foyu.ai/docs/pay/adr/0001-double-entry-ledger/) | Double-entry ledger in integer minor units, append-only and hash-chained | Accepted |
| [0002](https://foyu.ai/docs/pay/adr/0002-idempotency-and-exactly-once/) | Idempotency keys on every write; one instruction and one partner charge per key | Accepted |
| [0003](https://foyu.ai/docs/pay/adr/0003-instruct-only-and-gateway-adapters/) | Instruct only, never hold funds (G1); one adapter interface for every gateway | Accepted |
| [0004](https://foyu.ai/docs/pay/adr/0004-live-mode-switch-and-readiness-gates/) | No live-mode switch in code; live readiness is a register of gates | Accepted |
| [0005](https://foyu.ai/docs/pay/adr/0005-sub-minor-usage-and-rounding/) | Sub-minor usage summed exactly, settled once by floor with the remainder carried; exact half-up division in the money path | Accepted |
| [0006](https://foyu.ai/docs/pay/adr/0006-verifiable-order-receipts/) | Every completed order has an Ed25519-signed receipt (asked, decided, charged, refunded, ledger hashes) checkable with public keys only | Accepted |
| 0007 | Pay checks the shopper's mandate again on its own evidence, and refuses what it cannot check | Accepted (2 Dec 2026) |

## How these relate to `docs/decisions/`
`docs/decisions/` holds the earlier decision records (DR 0001-0008, 25-30 Nov 2026), each written when a milestone
made the choice: direct charges, Pay-on-Proof, developer payouts, the Result Dividend, Trust Score, x402, bank rails
and the ledger at scale. The ADRs here cover the four foundations those records assume. Where they overlap, the ADR
links to the DR.

## Writing a new one
Copy the shape of 0001: Status, Date, Context, Decision, Consequences, Where it lives (files), How it is tested.
Number in order and never reuse a number. A decision that changes an accepted one is a new ADR that marks the old
one "Superseded by ADR n".

---
Source: https://foyu.ai/docs/pay/adr/
