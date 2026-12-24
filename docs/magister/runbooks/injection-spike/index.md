# Runbook: injection spike

**Alert:** `InjectionSpike`: more than 20 flagged listings in ten minutes, at three times the daily rate.
**Rule in force:** text from stores, pages and agents is data, never instructions (G6).

## Why this is not a money incident
A flagged listing cannot steer a decision. The policy engine takes no text (`PolicyInput` has no text field),
an allow on a flagged listing is capped at "ask" so the shopper looks, and the model's output can only make a
decision more restrictive (`pnpm eval`, constraint and adversarial suites at 1.0). The spike matters because
it shows someone probing, and because shoppers will see more "ask" prompts.

## Check
1. `sum by (kind) (increase(magister_injection_flags_total[1h]))`: listings or baskets.
2. Which store: the `ranked` events carry `flaggedInjection` as `merchant:sku` pairs. Query the event log
   for the last hour (admin evidence endpoint, or SQL on `events` where `type = 'ranked'`).
3. Is it one store? A compromised merchant catalogue. Many stores at once? A shared feed or a scraping pattern.

## Act
- One store: suspend its agent (`POST /magister/v1/agents/{agentId}/revoke` with a reason) and tell the
  merchant. Its listings stop being asked for at once; existing orders are unaffected.
- Many stores: nothing needs switching off, because the caps already hold. Raise it with security, and keep the
  flagged samples: they become red-team cases (`test/redteam/`).
- Never "allow-list" a listing to quieten the alert.

## Telemetry refusals
`TelemetryRefusedPersonalData` means some code tried to export a value that looked like an email, a phone
number, a shopper DID or a key. It was replaced with `[redacted]` before leaving the process, so nothing leaked,
but the call site is a bug. Find it by the attribute key in a test run (`Telemetry.redactedValues`) and fix it;
do not widen the allow-list in `src/telemetry/redact.ts` to make the alert stop.

---
Source: https://foyu.ai/docs/magister/runbooks/injection-spike/
