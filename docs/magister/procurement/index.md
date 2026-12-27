# Procurement and pooled demand

Dimension 1 (parametric procurement) and dimension 7 (demand pooling). The model ranks nothing and decides
nothing here: every number below is computed by deterministic code, and every award still goes through the
policy engine and the shopper's own approval.

Code: `src/procurement.ts` (utility, landed cost, bargaining strategies), `src/rfq.ts` (lifecycle, record, replay),
`src/reverse-auction.ts` (pools), `src/collusion.ts` (collusion signals), the service in `src/app/service/rfqs.ts`
(`createRfq`... `replayRfq`, `submitPoolBid`, `closeSealedPool`, `getPoolAward`). Proofs: `AUDIT.md` section 5, procurement rows.

## 1. Request for quotes

`POST /magister/v1/rfqs` with the parameter card:

| Field | Meaning | Hard or weighted |
|---|---|---|
| `spec`, `category`, `quantity` | What and how many. `spec` is data, never instructions (G6). | hard (quantity must match) |
| `limit` | Most the shopper pays in total, landed, in the mandate's currency | hard (see bargaining) |
| `deadlineDays` | Latest arrival | hard |
| `mustHaves` | `authentic` (FOYU Verify attestation, never the store's label), `free_returns`, `returns_30`, `signed` | hard |
| `avoidStores` | Stores not to ask | hard |
| `fx` | Known rates, minor units of the limit's currency per minor unit of the quote's | a quote in another currency without a rate is excluded, never guessed |
| `policy` | Optional FOYU Policy Language v0.1 mandate policy (`docs/policy-language.md`) | can only narrow: its `stores`, `categories` and `negotiation.maxRounds` apply on top of the mandate |

Who is asked: up to ten stores the mandate allows (`selectStoreAgents`: certified if the mandate says so, selling the
category, not excluded), best response score first, then store id. Never by what a store pays (G5). Each store
answers with signed Relay `offer` envelopes carrying `quantity`, `deliveryFee`, `tax` and `negotiable`; a quote
that does not verify, or whose numbers are not whole amounts, is dropped.

## 2. The utility (weights `procurement-v1`)

Feasible set first, then utility:

```
landed L(q)   = unit x quantity + delivery + tax                 (in the quote's currency)
                x fx[currency], rounded up                        (only when converted)
feasible(q)   = fresh, store not avoided, quantity matches, currency comparable,
                deliveryDays <= D, every must-have present,
                L(q) <= limit  OR  the store takes counter-offers   (then it ranks after every quote within the limit)

U(q) = 0.60 x L_min / L(q)                       cost: 1 for the cheapest landed cost
     + 0.25 x (D - deliveryDays(q) + 1) / (D + 1) arrival: 1 for today, 1/(D+1) on the deadline
     + 0.15 x wilsonLower(fulfilled, placed)      trust: lower bound of the store's delivery record, 0 when new
```

`L_min` is the lowest landed cost among the ranked quotes; `D` is `deadlineDays`.
- Trust record: of our orders the store accepted (`accepted_by_store` in the history), how many reached
  `fulfilled` (a signed delivery proof). Lower bound, never the mean.
- Order: within the limit before over it; known landed cost before uncertain (delivery or tax unknown); then utility; ties by landed cost, store id, sku. Never by arrival order (proved).
- Price enters only as landed cost. Fees, sponsorship and tier are not fields the ranker can read: the G5
  proof wraps every quote in a proxy that throws if one is read.
- Every term is returned (`terms.cost`, `terms.arrival`, `terms.trust`) with reasons, so the explanation is the
  arithmetic.

### Worked example (`test/procurement.test.ts`)

Two lamps, limit SGD 200.00, deadline 5 days.

| Quote | Goods | Delivery | Tax | L | Days | Record | cost | arrival | trust | U |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 2 x 5,000 | 500 | 900 | 11,400 | 2 | 39 of 40 | 0.7895 | 0.6667 | 0.8712 | 0.7710 |
| B | 2 x 4,800 | 1,200 | 864 | 11,664 | 5 | 3 of 3 | 0.7716 | 0.1667 | 0.4385 | 0.5704 |
| C | 2 x 4,500 | 0 | unknown | >= 9,000 | 1 | none | 1 | 0.8333 | 0 | 0.8083 |

C has the highest utility but its tax is unknown, so A and B rank first: A, B, C.

## 3. Bargaining (only where the store's rules allow it)

The default mechanism is verified fixed-price comparison. A store takes counter-offers only when its rules say
`procurement.bargaining: { concessionShare, maxRounds <= 5 }` and the item has a floor below its price. Otherwise
`POST /rfqs/{id}/counter` answers 409 `fixed-price`.

| Side | Strategy (published, deterministic) |
|---|---|
| Shopper's agent | `respond()` in `src/negotiation.ts`: open at 0.9 x the store's price, then concede 0.5 of the gap, never above the ceiling `floor((limit / fx - delivery - tax) / quantity)`. After 5 counter-offers it only accepts (at or below the ceiling) or declines. |
| Store's agent | `storeRespond()` in `src/procurement.ts`: new ask = max(floor, ask - concessionShare x (ask - counter)); accept a counter at or above the new ask; never above its own last ask; stop after its round cap. The store's FPL store policy (`evaluateStorePrice`) checks every price before the store signs it. Magister never sees the floor. |

The loop brake (5) is inside `respond()` itself (`roundCap`), in `storeRespond()`, in FPL (`FPL_MAX_ROUNDS`), in
the store rule schema and in the service. A sixth caller-priced counter-offer is refused with 409 `round-cap`.

Demo (Kopi Corner, coffee pods, list 2,490, floor 2,200, 4 units, limit 10,500, so the ceiling is 2,326):
agent 2,241 / store 2,366 / 2,304 / 2,335 / 2,320 / 2,328 / 2,324 / 2,326 / 2,325 / 2,326, then the agent
accepts 2,326 after round 5.

Accept (`POST /rfqs/{id}/accept`): at the agreed price; at the store's current signed price while a negotiation is
open; or at the fixed price re-checked with the store through `requote()` (a price that rose is
refused with 409 `price-changed` and the quote updated; a price that fell goes through at the lower price; a store
that does not answer the re-check leaves its signed, unexpired quote standing). A store agent that fails or sends
an answer that does not verify ends its negotiation (`no_deal`) or drops its quote; it never fails the request. Landed
cost above the limit is refused (409 `over-limit`). The award is a proposal under the shopper's mandate; with
`placeOrder` the service runs `POST /orders` on it, so the order machine, the policy engine (allow, ask, deny) and
the decision token decide as for any order. The proposal's line carries the quantity and the landed total.

## 4. Pools: sealed reverse auction

1. Members join with their own limit and a signed cart mandate for the pool (unchanged).
2. Stores lodge one sealed bid each: `POST /pools/{id}/bids` `{ store, unitPrice, deliveryPerMember, deliveryDays }`.
   A merchant bids only for its own store. The store's agent checks the bid is inside its own policy (`priceInsideFloor`:
   at or above its floor, at or below its list price); outside it, 422. Only the bid's SHA-256 is logged now
   (`pool_bid`); the bids are revealed in `pool_awarded` at the close. No other store can read a bid.
3. Close (`POST /pools/{id}/close` with `bids: []`): `awardPool` in `src/reverse-auction.ts`.
   - landed cost for the pool = unit x units of chargeable members + delivery x chargeable members;
   - lowest landed cost wins (ties: lower unit price, then store id) and is paid its own bid (first price);
   - each member is charged `unit x quantity + delivery`, only if that is within `limit x quantity`, only if they
     signed, once per mandate;
   - each member's order is proposed under that member's own mandate and decided by the policy engine; a member
     whose policy denies is dropped and the auction re-run without them;
   - if the members who can be charged do not reach the minimum, nothing is charged: zero instructions, every pool
     proposal is voided (a later `POST /orders` on it is denied), no Pay call.
   - otherwise each member's order goes through `POST /orders` (allow places it; ask waits for that member).
4. The winning store reads `GET /pools/{id}/award`: status, unit price, number of orders, units, and per order an
   opaque reference, the units and the delivery area. No member id, mandate id or limit. Other stores get 403; a
   member sees their own order on `GET /pools/{id}`.

The operator's bid list (`bids` in the close body) is the older path and is kept for current clients; it is not mixed
with sealed bids (422).

FOYU never holds funds (G1): a pool produces orders under members' own mandates, and money moves only through FOYU
Pay with the licensed partner.

## 5. Collusion signals

`detectCollusion` (`src/collusion.ts`) runs at every sealed close over every sealed auction in the cell, and reports
flags that involve the closing pool's bidders. For each pair of stores, over the auctions both bid in, oldest first:

| Flag | Rule (defaults in `COLLUSION_RULES`) |
|---|---|
| `identical_bids` | the same unit price in at least 2 shared auctions |
| `lock_step` | at least 3 shared auctions, the price ratio within 0.5% of the first ratio throughout, and each store changed its price at least twice |

Not flagged (tested): one coincidence; prices that never move; both moving the same way by different amounts; a
store matching different rivals in different auctions; only one store moving. A flag is written as a
`collusion_flagged` event and shown to FOYU's operator in the close result. It never changes who wins: the rule was
announced before the bids, and a heuristic does not silently move it.

## 6. Events and replay

Every step writes an event with the mandate id (`pool:<id>` for bids and awards) and an idempotency key:
`rfq_created`, `rfq_quote`, `rfq_ranked` (with the trust records and the time used), `rfq_move` (every agent and
store move), `rfq_requoted`, `rfq_awarded`, `rfq_state` (every lifecycle change); `pool_bid` (hash only),
`pool_awarded` (bids revealed), `collusion_flagged`, `pool_closed`.

`GET /rfqs/{id}/replay` folds those events alone (`foldRfq`) and compares terms, quotes, ranking, utilities, every
negotiation, the award, the status and the history with the stored record.

## 7. Metrics that show the shift (measure, do not invent targets)

Counters: `rfqs` by status, `rfq_rounds`, `rfq_awards` by mechanism, `pools_closed` by status. To measure: landed-cost
saving of the award vs the best single fixed-price quote, rounds per deal, pool fill rate, saving vs the single-buyer
price. No targets are set here.

---
Source: https://foyu.ai/docs/magister/procurement/
