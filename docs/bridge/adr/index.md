# Architecture decision records

One file per decision, numbered in order. A decision is changed by a new record that supersedes the old one, never by editing it.

| ADR | Decision | Date | Status |
|---|---|---|---|
| [0001](https://foyu.ai/docs/bridge/adr/0001-typescript/) | TypeScript now, Go only if the numbers ask for it | 25 Nov 2026 | accepted |
| [0002](https://foyu.ai/docs/bridge/adr/0002-canonical-model/) | One canonical model, owned by `@foyu/schemas` | 25 Nov 2026 | accepted |
| [0003](https://foyu.ai/docs/bridge/adr/0003-x402-off/) | x402 and crypto rails stay off | 25 Nov 2026 | accepted |
| 0004 | One order, one payment, in any crash: write the intent before the call | 2 Dec 2026 | accepted |
| 0005 | Saved shopper keys count for five minutes, and a stop always counts | 28 Dec 2026 | accepted |

To add one: take the next number, follow the shape of 0001 (date and status, context, decision, why), and add a row here.

---
Source: https://foyu.ai/docs/bridge/adr/
