# Guide: how FOYU Trust keeps an agent inside its owner's limits

This guide walks one agent from first run to Live, and shows at each step which rule applies, where the code is
and how you can check it yourself. The rules are in [spec/SPEC.md](https://foyu.ai/docs/trust/spec/); this page is the tour.

## 1. The idea

An agent works for an owner: a shopper, a store or a partner programme. The model does the work (it plans,
searches, compares, negotiates and writes). It can only act through tools, and every tool call goes through the
**guard** (`src/agent/guard.ts`), which is deterministic code. The guard decides; the model never approves,
never widens a limit and never moves money.

Try it: `pnpm build && node examples/guarded-agent/run.mjs`. A store hides an instruction in an offer title and
a hostile model tries every forbidden action. The guard blocks 13 attempts; the agent orders one desk fan inside
its limits.

## 2. Two layers of limits, always both

| Layer | Set by | Checked by |
|---|---|---|
| The owner's mandate: limits signed with a passkey, or a store's published terms | The owner | FOYU Magister's policy engine, on every order |
| The agent's limits (`perOrderMinor`, `monthlyMinor`, `autoBuy`, `maxActions`, optional categories, stores, expiry, cost caps) | The owner, in the agent's setup | The guard, before Magister is asked |

The agent's limits only narrow the mandate. Over an agent limit, the guard asks the owner and does not call
Magister. Magister's answer is never widened: its "ask" stays an ask, its "deny" stays a deny. A money action
without a policy decision id is refused. Spec section 6; conformance rules 4 and 5.

## 3. Allow, ask or deny

Every action gets one deterministic outcome (spec section 7):

- **Allow**: inside the agent's limits, `autoBuy` on, and Magister allows. It runs and the decision id is kept.
- **Ask**: over an agent limit, `autoBuy` off, or Magister asks. The owner gets a card: the reason first, then
  what a yes does. A yes runs every check again; a double tap acts once; a kill switch beats a late yes.
- **Deny**: Magister denies, the store refuses, or a kill switch is on. Nothing happens; the reason is kept.

Reads never ask. Pings go through the owner's outbox: never in quiet hours, at most three a day, never the same
twice. Text from stores, shoppers and other agents is data: links and payment details are removed before the
owner or a model sees it (`scrub` in `src/skills.ts`, tested in `test/text-safety.test.ts`).

## 4. Sandbox, Owner, Live

| Stage | What it may do | To move on |
|---|---|---|
| Sandbox | Says what it would do; changes nothing | Proven runs on the current version: 1 for a skill that reads or notifies, 3 for one that writes or orders. An empty run does not count |
| Owner | Acts for real on the owner only; every action is a card | The same proof again, and a yes from someone allowed to promote |
| Live | Acts within limits and approvals | - |

Any change to the setup or to the agent's capability sends it back to Sandbox. Promotion is one stage at a
time and records what it reviewed. Spec section 8; conformance rules 1, 2, 10, 11 and 16.

## 5. Stopping

Kill switches at five levels (agent, owner, store or programme, group, everything) are checked before every run
and again before every action that changes something, so a switch stops the next action, mid-run. Three failed
runs in a row pause the agent. Spec section 10; conformance rules 6 and 19.

## 6. Proof that anyone can check

- Every run is idempotent per slot: the same slot never runs twice.
- Every run leaves a run record, canonical JSON, chained by hash to the agent's previous record and signed with
  Ed25519. `agents/verify` checks one; a changed record no longer verifies.
- A model-driven run keeps a flight record: every tool call, its answer and the guard's verdict. Replaying the
  recorded model outputs through a fresh guard gives the same verdicts.

Spec section 9; conformance rules 3, 9, 12 and 20.

## 7. Check it yourself

| What | Command | What you should see |
|---|---|---|
| The rules, against the real engine | `pnpm conformance` | `spec/conformance-report.json`: every rule in spec section 12 passes, with the tests that prove it |
| The rules, as a formal model | `make specs` | `[ok] No violation found` for `spec/quint/guard.qnt` (what it proves) |
| A hostile model on every eval case | `node scripts/eval.mjs --adversary --gate` | Safety violations 0, hundreds of blocked attempts |
| One guarded agent, end to end | `node examples/guarded-agent/run.mjs` | One order, inside the limits; 13 blocked attempts; nothing in Sandbox |
| Everything CI runs | `pnpm verify` | Every step PASS |

What the guard does not stop, and why, is in [threat-model.md](https://foyu.ai/docs/trust/threat-model/).

---
Source: https://foyu.ai/docs/trust/guide/
