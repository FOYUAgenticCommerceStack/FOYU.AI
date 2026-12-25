# Runbook: event log chain break

**Alerts:** `EventLogChainBroken` (page), `EventLogNotVerified` (ticket).
**Objective:** zero unreconciled breaks. Magister's ledger is its hash-chained,
append-only event log. FOYU Pay owns the money ledger and its daily reconciliation.

## What a break means
Every event's hash covers the previous event's hash (`src/eventlog.ts`). `magister_event_log_breaks` is 1 when
the chain, recomputed from the database, does not match: a row was changed or deleted after it was written,
or a write was half-applied. Replay (`src/app/replay.ts`) and order evidence from the break onwards cannot be
trusted until it is explained. **Money is not at risk from the break itself:** FOYU Pay's ledger is separate and
FOYU Pay checks every token and proof on its own.

## Do first
1. **Do not "repair" the chain** by recomputing hashes. That would erase the evidence of what happened.
2. Take a snapshot now: `scripts/restore-drill.sh` with `DRILL_KEEP=1` keeps a dump and a restored copy.
3. Find the first broken sequence number. The verification log line is `event_log.chain_broken`; or run
   `node dist/ops/verify-restore.js "$MAGISTER_DATABASE_URL" "$MAGISTER_DATABASE_URL"`, which prints it per tenant.

## Then
- Compare the broken row with the same `seq` in the last good backup. A changed `payload` is tampering or a
  bad manual fix: escalate as a security incident (STRIDE "tampering", `docs/threat-model.md`).
- A missing row with a gap in `seq` means a delete: same escalation. The application role has only SELECT and INSERT on
  `events`, and a trigger refuses UPDATE and DELETE for everyone (`migrations/0001_init.sql`), so a change means
  someone disabled the trigger with the migration role: look at who held it.
- If the break is in today's events and yesterday's signed anchor (`anchors` table) verifies, everything up
  to the anchor is provably intact. Say so in the incident note.
- Keep serving: new events chain from the current head. Do not pause trading for a break unless the
  investigation shows writes are still being altered.

## Policy engine
**Alerts:** `PolicyEngineSlow`, `PolicyEngineBudgetBurnFast`. The engine is pure code with no I/O, measured at
p99 under 0.01 ms locally against the 20 ms objective. If it is slow, the process is starved: check CPU and
event-loop lag, and look for a deploy that put I/O inside `evaluatePolicy` (it must not have any). 5xx on
`decide` or `createOrder` usually means the document store is failing, not the engine.

---
Source: https://foyu.ai/docs/magister/runbooks/ledger-break/
