# Runbook: model outage

**Alerts:** `ModelServingBudgetBurnFast`, `ModelFallbackCarryingTraffic`.
**Objective:** 99.95% of model calls answered by the in-house model or the fallback (22 min a month).
**Drill:** "Fail the in-house model", quarterly. Pass: fallback takes over; cost alarm fires.

## Why this is never a money incident
The model picks a task graph, reads a listing and writes a sentence. It never decides and never moves money
(`docs/intelligence.md`). When no model answers, the deterministic classifier does, explanations use our own
template, and extraction answers "not read". Orders keep flowing; intent accuracy drops toward the measured
baseline (0.63 against 0.90).

## Check
1. `max(magister_model_providers)`: how many providers are configured. 0 is a supported setup, and the alerts
   stay quiet there.
2. `sum by (task, result) (rate(magister_model_calls_total[5m]))`: which task is going unanswered.
3. `max(magister_model_fallback_share)`: the open-weight model first, Claude second. A high share means the
   in-house endpoint (`MAGISTER_OPEN_MODEL_BASE_URL`) is down or slow.
4. The model gateway logs every call with the provider id and latency; there is no key in any log.

## Act
- In-house model down: nothing to switch. The chain falls back on every call. Tell the model-serving owner.
- Hosted model down too: nothing to switch either. The deterministic path answers. Expect more "ask" outcomes
  where intent is unclear; that is the safe direction.
- **Never** set a key in a running container's environment by hand to "fix" it; keys live in the provider's
  settings and arrive by redeploy.

## Cost
`ModelFallbackCarryingTraffic` is a cost alarm: the hosted fallback costs more per call than the in-house model. `magister_model_cost_usd_micros_total` is an estimate from a price table, not a bill. If the
fallback will carry traffic for days, decide with the owner whether to accept the cost or let the
deterministic path carry more.

---
Source: https://foyu.ai/docs/magister/runbooks/model-outage/
