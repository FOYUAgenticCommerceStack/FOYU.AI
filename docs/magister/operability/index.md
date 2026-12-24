# Operability

What an operator gets: traces, metrics and logs with no personal data, a dashboard, alerts with error budgets
for each service-level objective, a runbook for each way Magister is expected to fail, and a backup and
restore drill that proves the event log survives a restore intact.

```
docker compose --profile observability up      # Grafana http://localhost:3000, Prometheus http://localhost:9090
```

## Telemetry

| Signal | How | Where |
|---|---|---|
| Traces | One server span per API request, named by operationId; FOYU Pay calls as client spans under it. W3C `traceparent` in and out. | OTLP/HTTP JSON to `OTEL_EXPORTER_OTLP_ENDPOINT` |
| Metrics | Counters and histograms from the core (decisions, policy time, task graphs, store answers), the service (order states, saga failures, delivery proofs) and the edges (HTTP, FOYU Pay, model chain, event-log verification). | Prometheus text on `MAGISTER_METRICS_PORT` (9464), and OTLP |
| Logs | Structured events (`event_log.chain_broken`, `foyu_pay.call_failed`, `http.unhandled`), joined to the active trace. | OTLP; one JSON line per event on stdout with `MAGISTER_LOG_JSON=on` |

`src/telemetry/otel.ts` writes the OTLP encoding itself rather than using the OpenTelemetry SDK. The SDK's automatic
instrumentation records URLs, headers and query text, and in Magister those carry order ids, mandate ids and API
keys. Here, nothing leaves the process unless its attribute key is on the allow-list in `src/telemetry/redact.ts`,
and any value that looks like an email, a phone or card number, a shopper DID or a key is replaced whatever key
it came under. `test/telemetry.test.ts` runs a whole order and asserts that the shopper's id, the order id, the
mandate id, the API key, the URL, the tracking reference and the intent text appear nowhere in the exported spans,
logs or metrics. `TelemetryRefusedPersonalData` pages if production code ever tries.

Every exported metric is listed with its meaning in `MAGISTER_METRICS` (`src/telemetry/instrument.ts`), and a test
fails if the dashboard or an alert uses a name that is not in that list, or if Magister exports one that is not.

## Objectives and alerts

`ops/prometheus/alerts.yml`, 16 rules, checked with `promtool` in CI. Burn-rate alerts over two windows
(14.4x over 1 h and 5 m pages; 1x over 3 days opens a ticket).

| Objective (Table 175) | Target | Budget a month | Alert | Runbook |
|---|---|---|---|---|
| Order path | 99.9% complete or fail cleanly | 43 min | `OrderPathBudgetBurnFast`, `…Slow` | partner-outage |
| Proposal latency | 95% under 4 s | n/a | `ProposalLatencyOverObjective` | partner-outage#store-agents-slow |
| Policy engine | 99.99% available, p99 under 20 ms | 4 min | `PolicyEngineBudgetBurnFast`, `PolicyEngineSlow` | ledger-break#policy-engine |
| Kernel instructions | 99.95% accepted first time | 22 min | `KernelInstructionsBudgetBurnFast`, `PaymentsPartnerDown` | partner-outage |
| Model serving | 99.95% answered | 22 min | `ModelServingBudgetBurnFast`, `ModelFallbackCarryingTraffic` | model-outage |
| Store agents | 99.9% inside the time box | 43 min | `StoreAgentsBudgetBurnFast` | partner-outage#store-agents-slow |
| Ledger | zero unreconciled breaks | n/a | `EventLogChainBroken`, `EventLogNotVerified` | ledger-break |
| (G6) | — | — | `InjectionSpike` | injection-spike |

Developer results (99% within declared latency) are metered by FOYU Pay, so their alert belongs there.

## Runbooks
`docs/runbooks/`: [partner outage](https://foyu.ai/docs/magister/runbooks/partner-outage/), [model outage](https://foyu.ai/docs/magister/runbooks/model-outage/),
[ledger break](https://foyu.ai/docs/magister/runbooks/ledger-break/), [injection spike](https://foyu.ai/docs/magister/runbooks/injection-spike/). Each starts with what
the shopper sees and why money is or is not at risk, then the checks in order, then what to do and what not to do.

## Backup and restore drill

`scripts/restore-drill.sh` dumps the database (`pg_dump`, one consistent snapshot), restores it into a new
database, and runs `dist/ops/verify-restore.js`, which checks for every cell that the chain verifies end to end,
that the restored log is a prefix of the live one (same hash at the same sequence number), and that no
document kind has more rows than the source. It prints each step's time against the 15-minute RTO of Table 177.
CI runs it against the compose database on every push, after `scripts/smoke-order.mjs` has placed and settled one
sandbox order over HTTP, so the drill always has a real order log to restore (an empty database fails it).

Last local run: dump 105 ms, restore 164 ms, verify 113 ms, three cells intact. The same drill with one event
altered in the restored copy fails at that event (`brokenAt: 7`). Output: `docs/evidence/restore-drill.txt`.

## Seen working
`docs/evidence/observability-stack.txt` and `docs/evidence/grafana-magister.png`: the full profile up, 63 sandbox
orders driven through the API, Prometheus scraping Magister with all 16 rules healthy and none firing, the
dashboard drawing every panel, and the collector receiving traces, metrics and logs.

## Not done
- Traces and logs go to the collector's own output. Pointing it at Tempo, Loki or a vendor is a configuration
  change in `ops/otel-collector.yaml`, not made here because none is chosen.
- The alerts have no receiver: Alertmanager, a pager and an on-call rota are an operator's choice.
- Failure drills of Table 178 other than the restore (kill the database primary, lose a region) need a
  two-region deployment that does not exist yet.

---
Source: https://foyu.ai/docs/magister/operability/
