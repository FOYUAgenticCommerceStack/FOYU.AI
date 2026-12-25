# Runbook: payments partner or FOYU Pay outage

**Alerts:** `PaymentsPartnerDown`, `KernelInstructionsBudgetBurnFast`, `OrderPathBudgetBurnFast`, `OrderPathBudgetBurnSlow`.
**Objective:** kernel instructions 99.95% accepted first time (22 min a month); order path 99.9% complete or fail cleanly (43 min).
**Drill:** "Black-hole a payments partner", monthly. Pass: orders queue or route to the second partner; no duplicate charge.

## What the shopper sees
Orders stop at "authorising". Nobody is charged twice: every FOYU Pay call carries an idempotency key, so a
retry returns the first answer. A saga that gives up voids what it authorised and ends `declined_or_expired`
with the reason, so the shopper can try again.

## Check, in order
1. **Is it errors or refusals?** Grafana, panel "FOYU Pay calls by result". `refused` is FOYU Pay saying no to a
   bad token or proof: that is a bug or an attack upstream, not an outage. `error` is the outage.
   `sum by (op, result) (rate(magister_pay_calls_total[5m]))`
2. **Which operation?** `authorise` failing means new orders stop; `submit_proof` failing means settled orders
   wait for capture, which is safe: the money stays authorised.
3. **Is it FOYU Pay or its partner?** FOYU Pay's own dashboard and `GET /pay/v1/healthz`. A partner outage shows
   in FOYU Pay as `pending` instructions.
4. **Traces:** in the collector output, spans named `foyu_pay.authorise` with `error.type`.

## Act
- **Do not** restart Magister to "clear" it: sagas are durable and resume on their own (`MAGISTER_RECOVER_INTERVAL_MS`).
- If FOYU Pay can route to its second partner, that is FOYU Pay's switch, made in FOYU Pay (its runbook).
- If the outage will outlast the authorisation window, pause new agent orders for the cell with the operator
  kill switch, so shoppers get a clear "paused" rather than failures.
  Lift it when `pay_calls{result="error"}` is back under 0.05%.
- Afterwards, list orders that failed in the window (`GET /magister/v1/orders?state=declined_or_expired`) and
  check each has `failure.compensated` and an empty `failure.stuck`. A non-empty `stuck` is an unclean failure:
  void it by hand in FOYU Pay with the authorisation id from the order, then write it up.

## Store agents slow
**Alerts:** `StoreAgentsBudgetBurnFast`, `ProposalLatencyOverObjective`. **Drill:** "slow every store agent by 2 s", monthly.

The time box holds by design: proposals come back with fewer offers, not later. Check
`sum by (outcome) (rate(magister_store_answers_total[5m]))`. If one store is late, its response score falls and
it is asked less. If all are late, look at the network between the cell and the store agents.
Nothing to switch off: do not raise the time box to "fix" latency, because that moves the 4 s objective.

---
Source: https://foyu.ai/docs/magister/runbooks/partner-outage/
