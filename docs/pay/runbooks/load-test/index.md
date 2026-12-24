# Runbook: load test

The load test drives a running stack with real HTTP and a real Postgres, then checks the books.
It talks only to the partner simulator and the trust simulator. Never point it at a real partner.

## What it does
1. Resets the partner simulator's counters.
2. **Steady phase**: starts orders at a fixed rate (open loop: a new order starts on time even if earlier ones are
   slow). Each order: the trust simulator signs a mandate and policy decision, then Pay is asked to charge it.
   Every 50th order the client sends the same charge again with the same idempotency key (a retry must never
   charge twice). 90% of orders then get a signed "shipped" proof (capture), and 10% of those a partial refund.
3. **Peak phase**: the same at a higher rate, to push the ledger past 150 entries per second.
4. **Checks**: duplicate charges at the partner, every new ledger entry balanced, trial balance zero per currency,
   hash chain intact, ledger entries per second in each phase, latency percentiles per phase.
5. Writes a JSON report and exits with 0 only if every target is met.

## Targets (DoD item 5)
| Target | Report field |
|---|---|
| 25 orders/s for 10 minutes | `targets.steady25PerSecFor10Min` |
| Ledger peak of 150 entries/s | `targets.ledgerPeak150PerSec` (average over the peak phase) |
| Zero duplicate charges | `targets.zeroDuplicates` |
| Zero unbalanced postings | `targets.zeroUnbalanced` |
| p95 under 800 ms, excluding partner time | `targets.p95Under800msAt25PerSec` |

The latency is measured end to end at the client and **includes** the partner simulator's time, so it is stricter
than the target. Set the simulator's base latency to 0 (the default) for this run.

## How to run it
With Docker:
```
docker compose up -d --build
pnpm install && pnpm build
node dist/tools/load.js --rate 25 --seconds 600 --peak-rate 75 --peak-seconds 60 \
  --db postgres://foyu:foyu_local_only@localhost:5432/foyu_pay --out docs/evidence/load-$(date +%F).json
```
Use the database URL from your `.env`. Without `--db` the ledger checks are skipped and the run fails its targets.

Without Docker: start Postgres 16 yourself, then start `partner-sim`, `trust-sim`, `api` and
`worker reconciliation` with `node dist/bin/foyu-pay.js <name>` and the variables from `.env.example`
(`PAY_DATABASE_URL` pointing at your Postgres).

Options: `--pay`, `--trust`, `--sim` (base URLs), `--ship-share 0.9`, `--refund-share 0.1`.

## Reading a failure
`errors` counts responses of 400 and above by kind. Any `charge 500` means a bug: check the API log for
  `[pay-api] internal error`.
- A `drainSeconds` much above 1 means the stack fell behind the rate. Look at CPU first: the load generator,
  both simulators, the API and Postgres share the machine.
`chainIntact: false` or a non-zero trial balance is a stop-everything event: do not continue, page the owner.

## What the first runs found (25 Nov 2026)
- Charges failed with Postgres serialisation errors under parallel load, and concurrent requests could mix their
  ledger entries in memory, so an entry could be marked saved without being written (reproduced by
  `test/m10.concurrency.test.ts`). Fixed: one ledger writer at a time, in process and in Postgres; ledger commits at
  read committed after the lock; single statements retried on a serialisation failure.
- Proof submission scanned every instruction; it now uses the order index.
- A rerun on a larger database (about 40,000 orders already stored) failed with Postgres "out of shared memory":
  the server default was serialisable, so every read held predicate locks, and the reconciliation scans kept them
  alive. Pay now sets isolation per connection (read committed per statement, serialisable for multi-statement
  writes) and docker compose gives Postgres room for predicate locks (`max_pred_locks_per_transaction=256`).

## Two cautions
- The tool resets the partner simulator's counters at the start of each run, but the database keeps every earlier
  order. Reconciliation against the simulator is therefore only meaningful on a fresh database: earlier orders
  show up as "missing at the partner". `docs/evidence/reconciliation-2026-11-25.json` was made on a fresh database.
- Right after a restart the API loads the whole ledger into memory; with tens of thousands of entries the first
  requests wait a few seconds. Start the run after the API has answered one request.

---
Source: https://foyu.ai/docs/pay/runbooks/load-test/
