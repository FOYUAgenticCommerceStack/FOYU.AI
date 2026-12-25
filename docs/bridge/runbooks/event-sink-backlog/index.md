# BridgeEventSinkBacklog / BridgeEventSinkErrors: events are not reaching Postgres

**Means:** event rows are queued in memory because writes to `bridge.event_log` fail or are slow. Nothing is lost while the process runs: rows stay queued in order and are retried. If the process stops before Postgres comes back, the queued rows are lost, so act fast.

**Check first**
1. `docker compose ps postgres` and `docker compose logs --tail 50 postgres`.
2. Edge logs: `event sink write failed; rows stay queued` with the database error.
3. Disk space on the database volume.

**Fix**
- Bring Postgres back (restart it, free disk). Bridge drains the backlog by itself; watch `bridge_event_sink_backlog` fall to 0.
- Do not restart Bridge while the backlog is above 0 unless Postgres cannot come back.
- An error like "event_log is append-only" means something tried to change or delete rows. That is refused on purpose; find who tried.

---
Source: https://foyu.ai/docs/bridge/runbooks/event-sink-backlog/
