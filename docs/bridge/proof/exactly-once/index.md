# Exactly once under faults: the order path and the shopper's approval

FOYU Bridge is FOYU's reach into every assistant: one canonical commerce model and one adapter per agent protocol. Traffic from outside agents becomes FOYU orders that pass FOYU Magister's policy engine and are paid through FOYU Pay with FOYU's take rate.

**Status: test mode.** Everything here runs in one process against the labelled test doubles of Magister and Pay (`apps/bridge-edge/src/commerce/magister-double.ts`, `pay-double.ts`) and a model of the Postgres store. No assistant, card network or payment partner is involved.

This page says what was checked, how, what it found, and how to run it yourself. The harness is `test/sim/exactly-once.ts`; the tests are `test/exactly-once.test.ts` and `test/replay.test.ts`.

## The claim

For the outside-agent order path (an agent's order through any door, Bridge to Magister to Pay) and the shopper's approval path (Magister answers ask, the shopper approves in the FOYU app, Bridge pays), under crashes, lost messages, duplicates, reordering and two Bridge instances sharing one store:

| # | Invariant | Checked by |
|---|---|---|
| I1 | One order per intent: every answer an agent got for the same basket names the same order | every answer of every delivery, retry and the final resend |
| I2 | Each order executes at most once: FOYU Pay booked at most one payment for it, and Bridge used one Pay idempotency key for it | Pay's ledger; every key Bridge sent |
| I3 | Each payment instruction at most once: no instruction id is booked twice | Pay's ledger |
| I4 | Every accepted order reaches a settled state: `placed`, `cancelled`, or `needs_shopper` (handed to the shopper; Bridge has nothing left to do) | every order in the store after the run |
| I5 | Money and state agree: an order is `placed` if and only if Pay booked a payment for it; Pay never booked a payment for an order that does not exist | store against ledger |
| I6 | Replay equals live: the event log alone rebuilds each order's state, decision and payment exactly as the store holds them | `replayOrder` against every stored order |
| I7 | Each instance's event log is a gap-free prefix with an intact hash chain (a crash loses only rows not yet written) | every instance's durable rows |
| I8 | After faults stop, every agent that sends its order once more gets a settled answer that matches the store | one resend per intent |
| I9 | An order its shopper approved ends `placed` or `cancelled`, never left held; and it is cancelled only by the agent's cancel (fate row), a deny, or FOYU Pay refusing it, never by a check Bridge re-ran on an approval it had already sent | every approved order after the run, against its fate row, decision events and payment status |
| I10 | Only the order's own shopper approves: Pay never gets an approved payment for an order whose shopper did not approve; and every request under one Pay idempotency key carries the same policy decision | every key Bridge sent Pay, with the decision it carried |

"Exactly once" here means at-most-once effects (I2, I3, I5) plus eventual completion (I4, I8). Bridge reaches it the standard way: every retry carries the same keys, every downstream call is idempotent on its key, and every half-done step is recorded before it is taken so that someone can finish it.

## What a schedule is

One seed makes one schedule. Time is a logical clock; every wait is a timer on it; every choice comes from one seeded generator (mulberry32); keys are derived from the seed. The same seed gives the same schedule and the same result on any machine: `test/exactly-once.test.ts` runs seed 424242 twice and compares the results field by field.

Each schedule has:
- **Six order intents** (shopper, basket, mandate): allowed (`mdt_demo_1`), held for the shopper (`mdt_demo_small`), allowed at one merchant and denied elsewhere (`mdt_demo_grocer_only`), and denied (`mdt_demo_expired`).
- **Two Bridge instances** (`edge-a`, `edge-b`) sharing one store with Postgres semantics (`SimStore`: the order-key claim, its 30 s takeover, the first-writer-wins fate row, forward-only saves) and one durable event log keyed by instance and sequence.
- **Duplicate delivery**: each intent is delivered 2 or 3 times, through different protocols (MCP, A2A, UCP, ACP, MPP, Visa TAP), to either instance, at random times (reordering).
- **Faults at every step** Bridge takes against the store, the event log, Magister and Pay: crash before the step (2%), crash after the step took effect (2%), Magister or Pay request lost (3%), Magister or Pay answer lost after the effect (3%), a random 1 to 40 ms delay (30%). A crash drops the instance's memory (order path, event log, in-flight requests); it restarts from the store 0.1 to 3 s later (one time in ten, 30 to 120 s later) and runs the sweeper.
- **Client retries** with the same idempotency key, with back-off; one retry in ten comes minutes later, after the 60 s decision token has expired.
- **Agent cancels** for a quarter of the intents, at any moment (often while the order is being made), sometimes twice, to either instance.
- **The shopper's approval**: for 60% of the intents the shopper approves (`OrderPath.approve`), at a random moment, to either instance, with the same faults and retries; 30% of them tap twice; one approval in ten comes minutes later, past the decision token. For some of the others an intruder tries to approve with another principal. Approving an order Magister did not hold changes nothing.
- **FOYU Pay webhooks**: a quarter of new payments are answered `pending` and settled later by a status callback, delivered at least once (40% twice), sometimes preceded by a stale `pending`, to either instance, redelivered until acknowledged.
- **Heal**: faults stop, time moves 120 s past every lease, both instances restart and sweep, every shopper who approved approves once more, open webhooks are delivered, and every intent is sent once more. Then I1 to I10 are checked.

## Bugs it found, each fixed with a failing test first

| # | Bug | Fix | Regression test |
|---|---|---|---|
| 1 | An order whose Pay answer was lost, or whose instance crashed after saving it, stayed `ready` forever. Every retry waited 10 s and got `idempotency_conflict` | A retry (or the sweeper) resumes an order left `ready` for longer than a 30 s lease: Magister is asked again with the same key (same decision), and the order continues | `test/exactly-once.test.ts` "bug 1", "bug 1b", "the sweeper resumes a stale order" |
| 2 | Resuming re-ran the Trust Profile checks, so an expired decision token cancelled an order FOYU Pay had already booked (money moved, order cancelled) | A write-ahead pay intent (key and approval time) is recorded after the checks pass and before the Pay call. A resumed order with one re-sends the same request with the same key and runs no check again | "bug 2", "bug 2b" |
| 3 | The event log was written behind the store: a crash right after a save left a `placed` order whose log never said so (I6) | `save()` flushes the log first, so the log is never behind the store; resume catches the store up when the log is ahead | "bug 3" |
| 4 | An order Pay answered `pending` had no way to settle (I4) | `OrderPath.paymentUpdate()` takes Pay's status callback. Duplicates, stale `pending` and callbacks after the order settled change nothing; one that arrives before Bridge saved the payment is refused so Pay delivers it again | "bug 4" |
| 5 | An agent's cancel while Pay was booking left a paid order cancelled (I5) | One fate row per order, first writer wins: `pay` (the write-ahead intent) or `cancel`. A cancel that loses returns the order; a payment that loses is never sent | "bug 5" |
| 6 | A cancel that landed while the order path was still saving could be overwritten by the older state | Saves only move forward: once an order is `placed` or `cancelled`, a save of another state returns the stored order (PostgresStore: a guarded upsert) | "bug 6" |
| 9 | The shopper's approval, retried after FOYU Pay's answer was lost and the decision token expired, re-ran the Trust checks and cancelled an order Pay had booked (I5, I6, I9) | `approve()` resumes an order that already has a pay intent: the same Pay request with the same key, no check again | "bug 9" |
| 10 | An approval retried minutes after one whose Magister answer was lost got the same, now expired, decision (one approval key per order) and was cancelled (I9) | Each approval asks Magister under its own key; the pay intent records that decision key, so a resume or a losing double tap sends exactly the winner's request (I10) | "bug 10", "two approvals at once" |
| 11 | `approve()` returned a placed or cancelled order to any principal (the `/approve/:id` route leaked orders) | The principal is checked before anything else | "only the order's own shopper can approve it" |

The harness was checked against itself: with each fix removed in turn it reports violations (write-ahead log removed: 39 of 100 seeds; resume removed: 52 of 100; resume re-running the checks: 7 of 200; a per-attempt Pay key: 100 of 100; no order-key claim: 100 of 100; cancel without the fate row: 19 of 300). For the approval path: with the old approval code, 7 of 300 seeds (I5, I6, I9); with only bug 9 fixed (one approval key per order), 2 of 600 (I9). A harness that injects nothing proves nothing, so `test/exactly-once.test.ts` also fails if the schedules inject too few crashes, timeouts, duplicates or webhooks.

The code: `apps/bridge-edge/src/commerce/order-path.ts` and its parts in `order-path/` (`waitFor`, `resume`, `recover`, `pay`, `sendToPay`, `paymentUpdate`, `cancelOrder`, `approve`, `approveSigned`, `save`) and `store.ts` (`intend`, `intentOf`, `unsettled`, forward-only `save`, table `bridge.pay_intents` with `decision_key`). The sweeper runs at start-up and every 30 s (`apps/bridge-edge/src/main.ts`).

## Results

100,000 schedules, seeds 1 to 100,000, commit `ce9382a` (with the approval path), Node 22.23.5, 8 worker processes on the laptop this page was written on, 202 s:

| Measure | Count |
|---|---|
| Schedules | 100,000 |
| Schedules that broke an invariant (I1 to I10) | **0** |
| Steps (store, log, Magister, Pay calls) | 62,219,822 |
| Crashes | 551,818 (279,754 before a step, 272,064 after it took effect) |
| Restarts | 751,818 |
| Lost Magister or Pay requests | 32,858 |
| Lost Magister or Pay answers (effect happened) | 31,261 |
| Delays (reordering) | 4,199,191 |
| Deliveries | 1,499,533, of which 899,533 duplicates |
| Client and shopper retries | 4,221,841 |
| Agent cancels | 224,627 |
| Shopper approvals | 467,958, of which 108,060 double taps and 47,105 minutes late (past the decision token) |
| Intruder approvals (another principal) | 35,995, all refused |
| Pay answered `pending` | 65,754 |
| Webhooks | 530,916, of which 151,977 duplicates |
| Orders | 600,000: 394,865 placed, 160,352 cancelled, 44,783 held for the shopper, 0 unsettled |
| Payments booked | 394,865 (one per placed order) |
| Event rows written | 4,108,064 |
| Orders replayed from the log | 600,000, all equal to the store |

The earlier run (commit `dd69fb2`, outside-agent path only) placed 325,953 of the same 600,000 orders and held 111,234 for the shopper; the difference is the shoppers who now approve.

The report is `docs/proof/exactly-once.json` (written by the command below; `reports/proof/` is not kept in git).

In CI: `pnpm test` runs 1,000 schedules, the `ci` workflow's "Exactly-once under faults" step runs 5,000, and the `proof` workflow runs 20,000 and uploads the report.

## Run it yourself

```bash
pnpm proof:exactly-once                    # 20,000 schedules on all cores but one; exit 1 on any broken invariant
pnpm proof:exactly-once --seeds 100000     # the run above
EXACTLY_ONCE_SEEDS=5000 pnpm vitest run test/exactly-once.test.ts
pnpm replay --seed 7                       # one schedule: every order rebuilt from its event log, compared with the store
```

A failing seed reproduces exactly: `runSchedule(<seed>)` in a test, or `pnpm replay --seed <seed>`.

## Deterministic replay

`replayOrder` (`apps/bridge-edge/src/commerce/replay.ts`) rebuilds one order from its event rows alone: state, decision id and outcome, payment instruction and status, total. The fold is monotone (`ready` < `needs_shopper` < `placing` < `placed` or `cancelled`), so rows from several instances give the same answer in any order and with duplicates (`test/replay.test.ts`, 200 random permutations with repeats). A fact stated twice with different values, such as two payment instructions or `placed` and `cancelled`, is reported as a conflict and never folded in.

`pnpm replay` compares replay with live:
`pnpm replay --database` reads `bridge.event_log` and `bridge.orders` from `DATABASE_URL` (add `--order <id>` for one order);
`pnpm replay --file export.json` reads `{ "events": [...], "orders": [...] }`;
`pnpm replay --seed <n>` runs one fault schedule in memory.
It prints every difference and exits 1 if any order differs.

## What this does not prove

- The store is a model of Postgres (`SimStore`), not Postgres. The SQL itself is checked by the Postgres tests in `test/m7-storage-clients.test.ts` (fate rows, forward-only saves, `unsettled`, and an order whose Pay answer was lost on one instance finished once by another, with replay equal to live), which run in CI with a real Postgres 16. They were not run on the machine this page was written on (no Docker).
- Magister and Pay are the test doubles. Exactly-once at Pay rests on Pay answering the same idempotency key with the same instruction; FOYU Pay's own tests must hold that.
- The resume lease is time-based (30 s). An instance that stalls for more than 30 s between saving an order and recording its pay intent, while another instance resumes it, can still disagree on the order's state; money stays at most once because both use the same Pay key. A fencing token on the order row would close this; it is not built.
- A resumed order under a Connected Assistants link re-signs FOYU Pay's cart mandate with a new nonce. Pay answers the same key with the first instruction, so nothing is paid twice, but a real Pay that compares request bodies would refuse the second send; the order then stays for the sweeper.
- The harness drives `approve` (the test-mode approval page). `approveSigned` (Connected Assistants, the shopper's signed cart mandate) shares the fixes but is driven only by unit tests.
- Returns, exchanges and refunds after the order are not in the harness; their at-most-once rests on FOYU Pay's idempotency key and `test/returns.test.ts`.
- The harness calls `paymentUpdate` directly. The signed route Pay calls, `POST /bridge/v1/pay/status` (`docs/protocols/pay-callback.md`), is tested on its own (`test/pay-callback.test.ts`); FOYU Pay does not send it yet.

---
Source: https://foyu.ai/docs/bridge/proof/exactly-once/
