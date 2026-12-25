# BridgeDown: an app is not answering

**Means:** Prometheus could not scrape one of bridge-edge, mcp-server or conformance-service for a minute. Agents using that door get no answer.

**Check first**
1. `docker compose ps`: is the container running and healthy?
2. `docker compose logs --tail 100 <service>`: look for a start error (bad config, Postgres not reachable, port in use).
3. `curl -s localhost:8080/healthz` (8090 for MCP, 8095 for conformance).

**Fix**
- Restart: `docker compose up -d <service>`. Bridge keeps no state in the process that matters when Postgres is on: orders, order keys and events are in the database.
- If it stops at start with a Postgres error, follow `event-sink-backlog.md`.
- If a config value is wrong, fix it in the provider's settings (never in a committed file) and restart.

---
Source: https://foyu.ai/docs/bridge/runbooks/bridge-down/
