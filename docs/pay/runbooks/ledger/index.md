# Runbook: ledger anchors, reconciliation breaks and retention

All commands are for the local stack or the staging deployment, which holds no real money.

## Check the anchors
`GET /pay/v1/ledger/anchors` with the operator key. `auditOk: true` means every closed day's signed root still
  matches the stored entries and the anchor chain is unbroken.
`auditOk: false` names `firstBadDay`. Treat it as a **ledger break**: stop the ledger writers,
  page on-call, compare that day's entries with the last backup. Do not "fix" rows: the tables are append-only.

## Work a reconciliation break
`GET /pay/v1/reports/reconciliation` shows the latest run, open breaks by class and the oldest break's age.
`timing`: wait for the next partner report; it should clear within a day.
`missing_in_ledger`: a refund or charge made outside FOYU (e.g. the partner dashboard). Replay the partner's
  webhook or import the report; the refund is then booked by the normal rules.
`missing_in_partner`: check the charge at the partner by id; if it never existed, the instruction is wrong:
  escalate, do not delete.
`amount_differs`: compare the partner's amount with the instruction and its refunds. Rounding of one minor unit
  is matched automatically (pass 3); anything else is a real difference.
- Target: no break older than 48 hours. The run shows `meetsTargets.breakAge`.

## Retention (7 years)
`PostgresStore.retentionPlan(now)` lists monthly partitions and which are older than 7 years.
`archivePartition(name, now)` detaches an eligible month and renames it `archive_...`. It refuses anything inside
  the period. Export the archive table, then remove it only with counsel's sign-off for that market.

---
Source: https://foyu.ai/docs/pay/runbooks/ledger/
