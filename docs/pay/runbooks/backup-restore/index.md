# Backups and the restore check (staging)

Pay's records are in the Render database `foyu-pay-db` (Postgres 16, Singapore). A backup only counts once it has been restored and checked, so this is the procedure, and it was run once on staging (see the log at the end).

## Where the backups are
Render keeps backups of paid Postgres databases on its own: **Render > foyu-pay-db > Recovery**.
- **Point-in-time recovery** restores the database as it was at any moment in the recovery window into a *new* database. The original is never touched.
- **Exports** are daily logical backups that can be downloaded.

## Restore and check (about 15 minutes)
1. Render > foyu-pay-db > Recovery > *Restore to a point in time*. Pick a time and name the new database `foyu-pay-db-restore-check`. Render shows the price first; the copy costs only while it exists.
2. When the copy is *Available*, note two things on its Info page: its hostname (`dpg-...-a`) and its **Database** name. The name gets a new suffix (on 26 Nov 2026 the copy's database was `foyu_pay_xeiv`), so the live name does not work there. The copy keeps the live database's user and password.
3. Render > foyu-pay-worker > Shell. Build the copy's address from the worker's own `PAY_DATABASE_URL`, so nobody has to copy or paste a password. Replace `<copy host>` and `<copy database>`:
   ```
   RESTORED_DATABASE_URL="$(node -e 'const u=new URL(process.env.PAY_DATABASE_URL);u.hostname=u.hostname.replace(/^dpg-[a-z0-9]+-a/,"<copy host>");u.pathname="/<copy database>";process.stdout.write(u.toString())')" node dist/tools/restore-check.js
   ```
   The worker's `PAY_DATABASE_URL` is still the live database, so the check also compares the copy with live.
4. It prints a report and `Restore check: PASS` or `FAIL`. It checks:
   - the hash chain is intact;
   - every currency balances to zero;
   - the copy's last entry is the same entry in the live ledger;
   - the tables are present.
   It only reads: both connections are opened read-only.
5. Delete `foyu-pay-db-restore-check` (Render > the copy > Settings > Delete) so it stops costing.

## Uptime
The GitHub workflow **Staging uptime** calls `https://foyu-pay-api.onrender.com/healthz` every 10 minutes. After 3 failed tries it opens the issue "Staging down: foyu-pay-api", assigned to the owner. When the service answers again, it closes that issue.

## Log
| Date | Restored to | Result |
|---|---|---|
| 26 Nov 2026 (copy `foyu-pay-db-restore-check`, made about 17:58 MYT, deleted 18:05 MYT) | 17:51:01 MYT, the latest point available | **PASS**: hash chain intact; SGD trial balance 0; the copy's last entry (seq 1) matches live; tables present (ledger_entries 1, instructions 1, partner_events 18, ledger_keys 1, nonces 2). Staging ledger is still small, so this proves the procedure rather than volume. |

---
Source: https://foyu.ai/docs/pay/runbooks/backup-restore/
