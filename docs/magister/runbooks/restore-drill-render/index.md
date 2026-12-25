# Runbook: backup restore drill on Render (staging)

Two drills. The first checks that a copy of the database can be made and read back. The second checks Render's own backup. Do the first one monthly and the second one each quarter, and save each output in `docs/evidence/`.

Both drills only read the live database. They never write to it.

## Drill A: dump and restore inside Render (about 2 minutes, one command)
1. Go to Render > foyu-magister > Shell.
2. Type `scripts/restore-drill.sh` and press Enter.
3. The script does four things:
   - copies the database with `pg_dump`;
   - restores the copy into a new, temporary database on the same server;
   - checks every cell's event chain and document counts against the live database;
   - deletes the temporary database again.
4. The last line must say `drill passed`. The `total` line gives the time it took; the target is under 15 minutes.

If the database user is not allowed to create databases, the script stops at `CREATE DATABASE`. Use drill B instead.

## Drill B: Render's own backup (owner clicks Restore)
1. Go to Render > foyu-magister-db > Recovery. Render shows how far back it can restore, and the price of the new database.
2. Pick a time about 10 minutes ago and click Restore. Name the new database `foyu-magister-db-drill`. Render creates it as a separate database; the live one is not touched.
3. When the new database is Available, open it and copy its Internal Database URL. Only paste it into Render; never paste it in chat.
4. Go to Render > foyu-magister > Shell and type:
   `node dist/ops/verify-restore.js "$MAGISTER_DATABASE_URL" "<paste the URL>"`
5. The last line must say `PASS: n cell(s) restored with an intact chain`. Each cell's line shows:
   - the restored event count, which may be lower than the live one (events written after the restore point);
`prefixOfSource: true`, meaning the backup matches the live chain up to that point.
6. Delete `foyu-magister-db-drill` (its page > Settings > Delete), so it stops costing money.

## What a failure means
| Output | Meaning | Do |
|---|---|---|
| `chainIntact: false` | The restored event log does not verify | Keep the drill database, follow `ledger-break.md` |
| `prefixOfSource: false` | The backup and the live log differ before the restore point | The same; this is a ledger break until shown otherwise |
| `restored > source` for a document kind | The restore holds documents the live database lacks | Check you restored the right database |

---
Source: https://foyu.ai/docs/magister/runbooks/restore-drill-render/
