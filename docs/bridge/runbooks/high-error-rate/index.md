# BridgeHigh5xxRate: many server errors

**Means:** more than 1% of requests on one app ended with a 5xx for five minutes. A 5xx is Bridge's fault, not the agent's.

**Check first**
1. Grafana "Errors and refusals" and "Busiest routes": which route and which status?
2. Logs: `docker compose logs bridge-edge | grep '"level":"error"'`. An `unhandled` line has the error name.
3. Jaeger: search for traces with errors on that route; a failing Magister or Pay call shows as a red child span.

**Fix**
- 502 or 503 from the order path usually means Magister or FOYU Pay is failing: follow `downstream-errors.md`.
- A new 500 after a deploy: roll back to the previous image and open an issue with the trace id.
- Never "fix" it by sending orders round the policy check: nothing reaches FOYU Pay without a signed policy decision.

---
Source: https://foyu.ai/docs/bridge/runbooks/high-error-rate/
