# BridgeSlowRequests: requests are slow

**Means:** p99 request time on one app has been over 500 ms for ten minutes.

**Check first**
1. Grafana "Magister and FOYU Pay call time p99". If that is high too, the time is spent downstream: see `downstream-errors.md`.
2. If downstream is fast, look at "Event rows waiting for Postgres" (a slow database) and the process heap (`bridge_process_heap_bytes`).
3. Jaeger: open a slow trace and see which span is long.

**Fix**
- Slow Postgres: check its CPU and connections; restart Bridge if its pool is stuck.
- One route only: look for a large merchant catalogue or a client sending big bodies (the limit is 256 KB).
- Adapter mapping itself has a 5 ms p99 budget. If adapter time grows, a recent adapter change is the first suspect.

---
Source: https://foyu.ai/docs/bridge/runbooks/slow-requests/
