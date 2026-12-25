# ADR 0004: No live-mode switch in code; live readiness is a register of gates

- Status: Accepted
- Date: 1 Dec 2026
- Related: CLAUDE.md rule 3, `config/live-readiness.json`, `docs/owner-actions.md`, `docs/counsel-questions.md`

## Context
Real money needs a signed payments-partner contract, counsel's sign-off and the owner's explicit go-ahead. Until
then, nothing in FOYU Pay may be able to move real money, by configuration mistake or otherwise. But the path to
live must still be visible and measurable, so the owner, counsel and engineering know what is left.

## Decision
1. **Live is refused at start-up, not just off by default.** `loadConfig` throws on `PAY_MODE=live`, on a Stripe key
   that is not `sk_test_`/`rk_test_`, on any gateway host that is not its sandbox host or the local simulator, and
   on `PAY_RAIL_X402` set to anything but `off`. Every adapter also declares `mode: "test"` and pins its sandbox
   host. Every API object says `livemode: false`; `/healthz`, `/readyz` and `/v1/version` say `mode: "test"`.
2. **There is no switch to flip.** Turning live on is gate E7: a separate, reviewed pull request written only after
   gates L1-L4 (contract, counsel, terms, owner's written go-ahead) are done.
3. **Readiness is data.** `config/live-readiness.json` lists every gate with an owner (owner, counsel, accountant,
   partner, engineering), a status and evidence, plus per-gateway gates. `pnpm live-readiness` prints it and exits
   0 only when every gate is done with evidence. A gate marked done without evidence does not count, and E7 cannot
   be done before L1-L4. The tool is read-only: even an all-done register changes nothing at runtime.

## Consequences
- Staging and every developer machine can never move real money; a leaked live key makes the service refuse to start
  instead of charging.
- Going live is a code change with review, not an environment variable, which is slower on purpose.
- At the time of writing, E4 (restore drill) and E5 (a Stripe test order end to end) are done with evidence; the
  legal, partner and other engineering gates are open (`config/live-readiness.json`).

## Where it lives
`src/runtime/config.ts` (the refusals), `src/rails.ts` (`assertX402Off`), `src/providers/registry.ts` (live hosts and
key names listed for the owner only), `src/tools/live-readiness.ts`, `config/live-readiness.json`, `src/version.ts`.

## How it is tested
`test/live-readiness.test.ts`: the committed register is not ready; a gate done without evidence does not count;
  the live switch cannot be done before the contract, counsel, terms and go-ahead; all gates done still leaves live
  mode refused; gate ids unique and `after` links valid.
`test/pay.test.ts` "refuses live keys"; `test/v03.test.ts` "refuses the live endpoint" (Adyen);
  `test/w1.stripe-staging.test.ts` "still refuses a live key, wherever it comes from".
`test/w4.gateways.test.ts` "config refuses every gateway's live host"; "every gateway in the register has gates;
  only the first live gateway blocks the switch".
`test/m7.reach.test.ts` x402 stays off.
`test/version.test.ts` `/v1/version` reports `mode: "test"`.

---
Source: https://foyu.ai/docs/pay/adr/0004-live-mode-switch-and-readiness-gates/
