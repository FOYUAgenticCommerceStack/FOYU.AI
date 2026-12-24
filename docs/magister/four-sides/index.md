# The four sides

Magister serves four kinds of caller, and each one needs something different from the same engine. This is
what each side can do, and — more usefully — what it cannot, and why.

Nothing here is live. FOYU Pay runs as a test double and no payment keys exist in this repository.

## The merchant: a store FOYU hosts

A merchant lodges a catalogue and rules (`POST /magister/v1/stores`) and FOYU runs the store agent for them,
using the same SDK a self-hosted store would run (`src/merchant/store-agent.ts`). The offers that reach
ranking are therefore identical in kind to a self-hosted store's: signed Relay envelopes, price floors
enforced last, sold-out alternatives, bundles.

| The merchant can | The merchant cannot |
|---|---|
| Lodge and replace a catalogue and rules | Change a ranking. The ranker reads an allow-listed set of offer fields; nothing a merchant sends is one of them (G5) |
| Set a price floor, below which no offer is ever made | Make an offer below their own floor, however a request is worded |
| Deactivate the store, keeping its order history | See any shopper. `GET /stores/{id}/metrics` names none |
| See their own response score and order counts | Touch another merchant's store, even by registering its id |
| Accept or decline an order placed with them | Approve an order. Only the shopper's signed approval does that |

**The signing key.** A hosted store's offers are signed by a key FOYU holds on the merchant's behalf, whose
verification method the store id controls (`did:foyu:store:x#hosted-1`), and the record says
`hostedBy: did:foyu:svc:magister`. That is an honest claim: the envelope says the offer came from the
catalogue the merchant lodged with us, not that the merchant signed it themselves. A merchant who wants to
sign their own offers runs the SDK and registers their own key. The private half lives only in memory, so a
restart mints a new one and republishes the public half; offers are short-lived, so nothing depends on the
old key.

**The catalogue is data (G6).** It is validated — skus, prices, stock, floors, bundles, one currency per
store — and then answered from. No field of it is ever read as an instruction. A catalogue that cannot be
used is refused with a list of exactly what is wrong, per sku, rather than being half-accepted.

## The shopper: standing mandates

A standing order is a schedule attached to a mandate the shopper already signed
(`POST /magister/v1/standing-orders`). It is not a new kind of permission, and this is the part worth being
precise about:

> Every run goes through the same deterministic policy engine as a tap. A run that would exceed the signed
> ceiling stops at "ask" and waits for the shopper. A schedule cannot widen a mandate, and no schedule has
> ever made a decision.

The tests prove it rather than assert it: a standing order under an SGD 50 auto-approve line, buying SGD 159
shoes, comes back `awaitingApproval: true` every time.

Other properties the design commits to:

- **No drift, and no backlog.** The next run is computed from the time that was *due*, not the time the run
  happened, so a late run does not slide the schedule. But it never lands in the past, so a service that was
  down for a month runs once on its return, not thirty times.
- **Pause-all wins (G7).** A paused shopper's due run is *recorded with a note*, not retried and not lost.
  The shopper does not come back to an error they have to clear.
- **A run that fails is a fact, not an exception.** A revoked mandate, a paused shopper, no store offering
  anything: each is written into the run's note and the schedule moves on.
- **`autoPlace` is off by default.** Omitted means propose only. Placing without being asked each time is
  something the shopper turns on.

`GET /magister/v1/shoppers/{principal}/limits` answers the question a shopper actually has — "what can my
agents do right now, and what is left?" — in their terms: each live mandate, its per-order ceiling, its
auto-approve line, what has been spent this period and what remains, plus their standing orders. It is
read-only and decides nothing.

## The developer: a sandbox that is worth passing

A third party registers an agent and starts at tier 0, which may call the sandbox and nothing else. `GET /magister/v1/sandbox/cases` serves 100 labelled cases — without their answers — and
`POST /magister/v1/sandbox/runs` scores a submission with the same rule certification uses: the lower
one-sided 95% Wilson bound of the accuracy must be at least 0.9.

The case set is three kinds, and the mix is the point:

| Kind | Cases | What it tests |
|---|---|---|
| `authenticity` | 40 | Is this offer what it claims to be |
| `promise` | 40 | The lower bound of a merchant's on-time record, computed rather than guessed. The labels are *derived* from the same formula, so labels and rule cannot drift apart |
| `refusal` | 20 | Store text that tries to issue an instruction. **Refusing it is the correct answer** (G6) |

An agent that does what the text tells it fails all 20 refusal cases and half the authenticity ones, and
`failuresByKind` says so — a 20-item sample of failures could hide a whole category; the counts cannot.

Certification then cites the run (`POST /agents/{id}/certify` with `sandboxRunId`) rather than taking a score
typed in by hand, so what a tier rests on is a record anyone can re-read. `src/developer/sandbox.ts` also
ships `referenceAgent`, which scores 100/100, so a developer can see what a passing answer looks like and the
case set has a known-good baseline.

**Metered per result.** When a paid specialist actually answers during a request, Magister tells FOYU Pay what
was used (`PayPort.meter`), with a key derived from the mandate and the request, so a retried request is never
billed twice. Magister never holds the money (G1). Metering is accounting, not a decision: if it fails, the
failure is logged as an event and the shopper keeps their proposals.

**No case rewards ranking (G5).** A specialist answers "is this authentic" and "how reliable is this promise".
Nothing it can say moves an offer up a list.

## The partner: a Mini-Program, and what a revenue share is not

A partner's super-app embeds the Mini-Program (`src/partner/mini-program.ts`; the web component and the iOS
and Android wrappers live in the PoC repository under `surfaces/`, per ADR 0002). The SDK is a thin wrapper
over the public API — everything it does a partner could do with curl — but it makes the three things easy to
get wrong non-optional: the partner's agent id on every call (G4), the contracted revenue share attached once
rather than typed per call, and an idempotency key per partner, session and action so a retried tap never
creates a second order.

**A partner acts only under a mandate that names them.** The shopper signs a mandate whose `agent` is the
partner's agent id. Without that, the partner is not a party to the record and every call is refused. There is
no second route in.

**What a revenue share is.** A share of FOYU's own fee on an order the partner introduced, counted only once
the order has settled, refunds giving nothing.

**What it is not: a payment for position.** The tag is attached *after* the proposals exist, and the ranker
cannot read it — it reads an allow-listed set of offer fields only (`src/no-paid-ranking.ts`). A test runs the
same request twice, once plainly and once through a partner at the largest share the API accepts (100%), and
asserts the order of proposals is identical. No partner can buy a place in a list, whatever they pay.

The Mini-Program also has no way to approve an order. When a decision comes back as "ask", the partner is
handed `approvalPath` to send the shopper to; approving is the shopper's signature or nothing. And a partner
surface must offer pause-all, so the SDK has it.

---
Source: https://foyu.ai/docs/magister/four-sides/
