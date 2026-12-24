# ADR 0003: the order saga runs on a journalled Postgres engine, not Temporal

- Status: accepted
- Date: 25 November 2026
- Repository: FOYU Magister (`FOYU_MAGISTER`)

## Context

The order saga is: check the kill switch, send the authorisation
instruction, check the kill switch again, place the order with the store, and compensate in reverse if a step
fails. The milestone asks for "the order saga on a durable workflow engine (Temporal, or an equivalent you
justify) with compensations and exactly-once effects".

Two properties are what "durable" has to buy us:

1. **A run that survives its process.** If the Node process dies between the authorisation and the store
   placement, the order must not be left authorised with no order behind it.
2. **Exactly-once effects.** A resumed or retried run must not authorise twice or place two store orders.

## Decision

The saga runs in process, journalled to the same Postgres database as the orders
(`src/app/durable-engine.ts`, `DurableOrderEngine`). Each run writes one journal row keyed by order id and
workflow, holding the steps it has completed. A resumed run reads that row and skips what is already done.
`recover(tenant)` sweeps rows still marked `running` after 30 seconds and resumes them; it runs at start-up
and on a timer.

Exactly-once comes from two places that were already in the design, not from the engine:

- every activity derives its idempotency key from the order id and the step name, so FOYU Pay and the store
  agents collapse a repeat into the first answer (`idempotencyKey(mandateId, "authorise:<order>")`);
- the event log refuses a second write of the same key at the database level (`magister.event_keys`, unique
  on tenant and idempotency key — see `migrations/0001_init.sql`).

The `OrderEngine` interface (`place`, `settle`) is unchanged, and the workflow bodies in
`src/app/order-workflow.ts` only sequence activities. A Temporal worker can implement the same interface with
those same bodies later, without the service, the API or the tests changing.

## Why not Temporal now

- **Shape of the problem.** The saga is four steps with two compensations and no timers, signals, child
  workflows or long waits. Temporal's value grows with workflows that run for days and fan out; this one
  finishes in under a second.
- **One datastore per cell.** A cell is the unit of isolation. Temporal adds a second
  stateful system (its own Postgres or Cassandra, plus frontend, history, matching and worker services) to
  every cell, which means a second backup and restore drill, a second upgrade path and a second way for a
  cell to be half-up. The backup drill covers one database today.
- **Determinism constraints.** Temporal workflow code may not call the clock, the network or random
  directly. Our activities already hold all the effects, so we would gain the constraint without needing it.
- **Operability for a one-engineer team.** The failure modes of a journal row in a table we already back up
  are ones a beginner can read with a `SELECT`. A stuck Temporal history is not.

## What we give up, and what we do about it

| Temporal gives | We get it from | Gap that remains |
|---|---|---|
| Durable timers and long sleeps | Nothing today | The saga has none. A future workflow that waits days (a return window) needs this; revisit then. |
| Automatic retry with backoff per activity | `DurableOrderEngine.withRetry()` | Only in-process retries. A crash relies on `recover()`, which runs every 30 s rather than immediately. |
| Visibility and a UI over runs | `SELECT * FROM magister.docs WHERE kind = 'saga'`, plus the event log and OpenTelemetry traces | No search UI. The evidence pack covers disputes, which is the use that matters. |
| Rate limiting and worker fan-out | One process per cell, scaled horizontally | A very large cell would need work partitioned by order id; not a PoC concern. |

## When we would revisit

- A workflow appears that waits longer than a process lives (returns, subscriptions, scheduled restocks that
  must fire at a time rather than on a request).
- More than one cell needs more order throughput than a single process can place.
- An operator asks for a run console rather than SQL.

## Consequences

`compose.yaml` needs Postgres only, so one `docker compose up` still starts the whole product.
- The journal is tenant-scoped like every other row, so row-level security covers it with no extra policy.
- Replay of an order does not depend on the journal at all: `src/app/replay.ts` rebuilds state from the event
  log alone, which is the property the order path actually needs.

---
Source: https://foyu.ai/docs/magister/adr/0003-durable-workflow-engine/
