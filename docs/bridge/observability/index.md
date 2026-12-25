# Running FOYU Bridge: metrics, traces, alerts

Bridge is FOYU's reach into every assistant, so the questions an operator asks are: are orders coming in through
every door, does Magister decide, does FOYU Pay pay, and is anything slow or failing? This page shows where to see
each answer. Test mode only.

## Start it
```
OTEL_EXPORTER_OTLP_ENDPOINT=http://jaeger:4318 docker compose --profile observability up
```
| What | Where |
|---|---|
| Grafana dashboard "FOYU Bridge" (read-only, no login) | http://localhost:3000 |
| Prometheus and its alerts | http://localhost:9090/alerts |
| Jaeger traces | http://localhost:16686 |
| Raw metrics | http://localhost:8080/metrics (also:8090 and:8095) |

Without the profile, `docker compose up` runs Bridge alone; `/metrics` still works and traces are off.

## Metrics
Every app exposes `GET /metrics` in Prometheus text format. Set `BRIDGE_METRICS_TOKEN` to require
`Authorization: Bearer <token>` (do this in any shared environment). Labels hold only route patterns, door names,
outcomes and status codes, never ids, store text or agent text (G6). A test checks this.

| Metric | What it tells you |
|---|---|
| `bridge_http_requests_total{service,method,route,status}` | Requests per route pattern and status |
| `bridge_http_request_duration_seconds` | Time to answer, per route pattern (histogram) |
| `bridge_messages_total{protocol,verified}` | Agent messages per door; `verified="false"` agents never get an automatic order |
| `bridge_orders_total{protocol,state}` | Orders reaching placed, needs_shopper or cancelled, by first door |
| `bridge_order_duplicates_suppressed_total{protocol}` | Retries and second doors that got the first order back |
| `bridge_policy_decisions_total{outcome}` | Magister's allow, ask and deny |
| `bridge_payments_instructed_total{protocol}` | FOYU Pay instructions |
| `bridge_order_value_placed_minor_total{currency}` | Value of placed orders, minor units |
| `bridge_downstream_duration_seconds{target,outcome}` | Time in Magister and FOYU Pay calls |
| `bridge_downstream_errors_total{target}` | Failed Magister or Pay calls |
| `bridge_event_sink_backlog`, `bridge_event_sink_errors_total` | Event rows waiting for Postgres, and failed writes |
| `bridge_build_info{version,policy,payments,storage,mode}` | What this instance runs (real or test-double Magister and Pay) |
| `bridge_process_uptime_seconds`, `bridge_process_heap_bytes` | Process health |

## Traces
Set `OTEL_EXPORTER_OTLP_ENDPOINT` (base URL; Bridge sends to `/v1/traces` over OTLP/HTTP). Each request is a span
named after its route pattern; calls to Magister (`magister.decide_cart`) and FOYU Pay (`pay.instruct`) are child
spans. Span attributes carry no bodies, tokens or store text.

## When Magister or FOYU Pay fails
The agent gets **503** `downstream_unavailable` (try again with the same Idempotency-Key; no second order is made)
or **502** `downstream_error` (the answer failed Bridge's checks, for example a decision token that does not
verify, or Pay answering in live mode). The detail stays in Bridge's logs.

## Alerts and runbooks
Rules: `infra/observability/alerts.yml`. Each alert links its runbook in `docs/runbooks/`. CI checks the rules with
`promtool`, starts the profile, and checks that Prometheus scrapes all three apps and loads every rule. A test checks
that each alert and dashboard panel reads only metrics Bridge exposes.

Pinned images: `prom/prometheus:v3.16.0`, `grafana/grafana:13.2.7`, `jaegertracing/jaeger:2.23.0`.
Libraries: `@opentelemetry/api` 1.10.0, `@opentelemetry/sdk-node` 0.301.2.

---
Source: https://foyu.ai/docs/bridge/observability/
