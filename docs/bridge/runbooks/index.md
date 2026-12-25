# Runbooks

One page per alert in `infra/observability/alerts.yml`. Each page says what the alert means, what to check first,
and what to do. Bridge is test mode only: no runbook ever switches on live money, live keys or x402.

| Alert | Severity | Runbook |
|---|---|---|
| BridgeDown | page | [bridge-down.md](https://foyu.ai/docs/bridge/runbooks/bridge-down/) |
| BridgeHigh5xxRate | page | [high-error-rate.md](https://foyu.ai/docs/bridge/runbooks/high-error-rate/) |
| BridgeSlowRequests | ticket | [slow-requests.md](https://foyu.ai/docs/bridge/runbooks/slow-requests/) |
| BridgeDownstreamErrors, BridgeDownstreamSlow | page, ticket | [downstream-errors.md](https://foyu.ai/docs/bridge/runbooks/downstream-errors/) |
| BridgeEventSinkBacklog, BridgeEventSinkErrors | page | [event-sink-backlog.md](https://foyu.ai/docs/bridge/runbooks/event-sink-backlog/) |
| BridgeSignatureFailures, BridgeRateLimited | ticket | [signature-failures.md](https://foyu.ai/docs/bridge/runbooks/signature-failures/) |
| BridgePolicyDenySpike | ticket | [policy-deny-spike.md](https://foyu.ai/docs/bridge/runbooks/policy-deny-spike/) |
| BridgeNoPlacedOrders | ticket | [no-placed-orders.md](https://foyu.ai/docs/bridge/runbooks/no-placed-orders/) |

Useful everywhere:
`GET /healthz` on each app; `GET /bridge/v1/info` says which Magister, Pay and storage the edge uses.
`GET /metrics` (with `Authorization: Bearer $BRIDGE_METRICS_TOKEN` when that is set).
- Logs are JSON lines on stdout: `docker compose logs -f bridge-edge`.
- Traces: Jaeger at http://localhost:16686 when the `observability` profile runs. Every request is one trace; Magister and Pay calls are child spans.

---
Source: https://foyu.ai/docs/bridge/runbooks/
