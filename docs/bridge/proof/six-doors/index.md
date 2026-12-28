# Six-door demo log

One shopper's cart (Harbour Grocer, mandate `mdt_demo_1`) sent through all six order doors, one after the other.
Every door returns the same order. Magister decides once, FOYU Pay is instructed once, and the other five arrivals
are recorded as duplicates. Test mode, fictional stores, test keys. Nothing here is live with any assistant.

Run it yourself: `pnpm demo:six-doors` (writes `reports/demo/six-doors.json`). The proof workflow runs it on every change to the demo.

Run of 26 Nov 2026, 08:06 UTC (commit on branch `claude/bridge-m10`). MPP was paid with its `card` method then; Bridge
now offers `stripe` and `foyu` there:

| Door | Protocol version | HTTP | Order | State | What the agent got back |
|---|---|---|---|---|---|
| MCP `tools/call place_order` | 2026-07-28 | 200 | `ord_e2cb629130cb93b4c8e16575` | placed | JSON-RPC result, `structuredContent.order.state=placed` |
| A2A `SendMessage` with a cart part | 1.0.1 | 200 | same | placed | task `TASK_STATE_COMPLETED` |
| UCP checkout `complete` with an AP2 checkout mandate | 2026-08-25 | 200 | same | placed | `checkout.status=completed`, `order.id=FOYU-E2CB629130` |
| ACP `checkout_sessions/{id}/complete` (Stripe SPT, test) | 2026-04-17 | 200 | same | placed | `session.status=completed` |
| MPP card: 402 challenge, then `Authorization: Payment` | aeaeb83 | 200 | same | placed | 402, then 200 with `Payment-Receipt` |
| Visa TAP signed checkout | Web Bot Auth 0.2.0 | 201 | same | placed | `order.state=placed` |

Totals: **1 order, 1 payment, FOYU fee 153 minor units (5% of USD 30.60)**.

Event log for the run (append-only, hash chain verified):

| Event | Count |
|---|---|
| `message.received` | 10 |
| `order.received` | 1 |
| `mandate.verified` | 1 |
| `policy.decided` | 1 |
| `payment.instructed` | 1 |
| `order.placed` | 1 |
| `order.duplicate_suppressed` | 5 |

---
Source: https://foyu.ai/docs/bridge/proof/six-doors/
