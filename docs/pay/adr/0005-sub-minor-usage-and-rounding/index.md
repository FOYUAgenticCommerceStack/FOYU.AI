# ADR 0005: Sub-minor usage is summed exactly and settled once, by floor with the remainder carried

- Status: Accepted
- Date: 2 Dec 2026
- Related: ADR 0001 (integers in minor units), `src/metering.ts`, `src/splits.ts`, `src/posting-model.ts`, `src/fx.ts`

## Context
Agents pay for things that cost less than one minor unit: a tool call, a quote, a search. A card network or a bank
cannot move SGD 0.004, and the ledger (ADR 0001) holds integers in minor units only. If each event were rounded on
its own, a thousand events of 0.4 cents would become a thousand zeros (FOYU and the developer lose 4 dollars) or a
thousand ones (the payer is overcharged 6 dollars). Either way the books drift from what was used. The rounding
rule has to be written down, so that FOYU, the partner and an auditor get the same number.

Separately, the property tests found that two existing rounding helpers worked in floating point
(`Math.round(a * b / c)`): the fee in basis points (`bps` in `src/splits.ts`) and the pro-rata fee reversed on a
refund (`refundReversal` in `src/posting-model.ts`). Once `a * b` passes 2^53 the product is rounded before the
division, and a value that is exactly.5 can round the wrong way: a refund of 10,000,000,010 on an order of
20,000,000,000 with a fee of 1,000,000,000 reversed 500,000,000 instead of 500,000,001.

## Decision
1. **Unit.** Usage is recorded as an integer number of micro-minor units: 1,000,000 per minor unit
   (`MICRO_PER_MINOR`). 0.4 cents is 400,000.
2. **Sum exactly, round once.** Events are summed with integer (BigInt) arithmetic per payer and currency.
   Nothing is rounded per event.
3. **Floor, carry the rest.** A period's settlement line is `floor((carry in + sum) / 1,000,000)` minor units. The
   remainder, always under one minor unit, is carried to the payer's next period. A period whose total is under
   one minor unit produces no line; it is all carried.
4. **One line per payer and currency per period.** The line is an ordinary payment instruction through the
   licensed partner (G1); FOYU never holds the balance. The line carries the event count, the exact total and a
   hash of its event ids, so it can be traced back to every event.
5. **Replays count once.** An event id seen before is ignored; the same id with different content is refused.
6. **Every other division in the money path is exact half-up.** `mulDivHalfUp(a, b, c)` in `src/splits.ts`
   computes `round(a * b / c)` half up in integer arithmetic. `bps` and `refundReversal` use it. (`bps` keeps the
   earlier floating rule only for inputs that are not non-negative integers, such as a fractional rate from
   configuration, so no existing caller changes.) FX conversion already used BigInt and rounds the shopper's
   amount up (`src/fx.ts`); it now also refuses a zero rate and a result past 2^53.

## Consequences
- The payer is never charged more than they used; the shortfall at any moment is under one minor unit per payer
  and currency, and it is collected in a later period, never lost.
- Over any number of periods, settled amounts plus the final carry equal exactly what was used (no drift).
- The carry is state FOYU keeps per payer and currency. It is a record of usage not yet billed, not money held:
  no funds move until the partner collects a settlement line.
- Settlement is order-independent: the same events in any order give the same lines.
- Large orders now round fees and refunds exactly as an exact half-up partner would.

## Where it lives
`src/metering.ts` (`settleUsage`, `MICRO_PER_MINOR`), `src/splits.ts` (`mulDivHalfUp`, `bps`),
`src/posting-model.ts` (`refundReversal`), `src/fx.ts` (`fxQuote`).

## How it is tested
`test/wb.money.property.test.ts` "1,000 sub-cent usage events produce one settlement line with no rounding
  drift"; fast-check properties: conservation across any split into periods, order independence, replays count
  once, carry always under one minor unit; FX round trip bounded; `mulDivHalfUp` equals exact rational rounding.
`test/wb.rounding-guard.test.ts` (the two float-rounding bugs, failing before the fix).
`test/wb.fx-guard.test.ts` (zero rate and unsafe result, failing before the fix).

---
Source: https://foyu.ai/docs/pay/adr/0005-sub-minor-usage-and-rounding/
