# DR 0008: Ledger at scale: monthly partitions, 7-year retention, daily signed anchors

Status: accepted, 25 Nov 2026.

## Decision
1. **Partitions.** `foyu_pay.ledger_entries` is range-partitioned by `booked_on` (the UTC day of the entry) with one
   partition per month (`ledger_entries_yYYYYmMM`) and an always-empty default partition. A month's partition is
   created before its first row, by the single ledger writer under the advisory lock. Global uniqueness (entry id,
   idempotency key, hash, seq) lives in a small unpartitioned table, `foyu_pay.ledger_keys`. Both are append-only
   (triggers). A pre-M8 database is upgraded in place: the old table is kept as `ledger_entries_v1` and copied.
2. **Serialisable writes.** Every write runs in a serialisable transaction (`pgPoolClient`; docker compose sets it as
   the database default too); the hash chain makes a lost update visible, and a stale writer is refused.
3. **Reads by index.** The API, Pay-on-Proof and the anchor job read slices (by seq, mandate, day or order id),
   never the whole table. Chain checks are incremental. The ledger sits behind `LedgerStore`, so memory and
   Postgres are interchangeable (and a dedicated ledger database could be added later).
4. **Retention.** Nothing is ever deleted by code. A month older than 7 years may be **detached** (kept as
   `archive_ledger_entries_...`, outside the live ledger) by `archivePartition`, which refuses anything younger.
   Exporting and finally removing an archived month is an operator step, with counsel's sign-off per market.
5. **Daily signed anchor.** Each closed UTC day gets an Ed25519-signed Merkle root over its entry hashes, the chain
   head at the end of the day, and the hash of the previous anchor, so anchors form their own chain
   (`src/anchor.ts`, `GET /pay/v1/ledger/anchors`). Ledger proofs for closed days are against the signed anchor.
   The key is a dev key until the key ring moves signing behind the key service.
6. **Reconciliation.** Three passes (charge id and amount; idempotency key and amount; within one minor unit),
   four break classes (missing in partner, missing in ledger, amount differs, timing), indexed so a month runs in
   well under a second. Every run is kept and each break is aged from the day it is first seen
   (`GET /pay/v1/reports/reconciliation`). Targets: auto-match >= 99.9%, oldest open break <= 48 hours.

## Known limits (gap table)
- The kernel still keeps the ledger in memory (it catches up incrementally from other instances). At 150 entries/s
  sustained that is too much for one process over years: the next step is a head-only kernel ledger with balances
  in the database. Fine for the PoC and the load targets; it must change before high volume.
- A very large day is anchored in one Merkle tree in memory; hourly sub-roots would bound that.
- "2 business days" is measured as 48 hours (stricter on weekends).

---
Source: https://foyu.ai/docs/pay/decisions/0008-ledger-at-scale/
