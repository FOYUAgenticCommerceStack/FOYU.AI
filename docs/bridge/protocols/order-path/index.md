# The order path behind every door

Code: `apps/bridge-edge/src/commerce/`. Every door calls the same `Commerce` interface (`packages/canonical/src/ports.ts`).
Bridge is FOYU's reach into every assistant: whichever door an agent uses, the order passes FOYU Magister's policy
engine and is paid through FOYU Pay with FOYU's take rate.

1. **Price.** Bridge prices the cart from the merchant's catalogue. If an agent's cart has other prices or totals, it is refused (`cart_changed`).
2. **One order.** The order key is built from the shopper (`principal:<id>` when the mandate names one, else the mandate id, else the agent), the merchant and the cart hash. The cart hash does not depend on the cart id, so the same order through two doors, or a retry, returns the first order. Concurrent duplicates wait for the first. With Postgres the key is claimed in `bridge.order_keys`, so this holds across several Bridge instances too. An agent that means to buy the same basket again says so: see [below](#buying-the-same-basket-again).
3. **Decide.** Magister's policy engine gets only identifiers and numbers (`assertPolicySafe`). It returns allow, ask or deny with a signed 60-second decision token bound to mandate, merchant, amount and cart hash. Bridge checks the signature and every bound field before it goes on.
4. **Hold unverified agents.** An agent whose identity was not verified never gets an automatic order: even an allow is held as `needs_shopper` until the shopper approves.
5. **Pay.** Only allow (or ask plus the shopper's approval or signed cart mandate) reaches FOYU Pay. Pay re-checks every field of the token, applies FOYU's take rate (500 basis points) and posts a balanced ledger entry.
6. **Record.** Every message and step writes an append-only, hash-chained event with an idempotency key and the mandate id.

## The six order doors
The same cart reaches one order whichever door the agent uses. `pnpm demo:six-doors` runs it and writes `reports/demo/six-doors.json`.

| Door | Path | Agent identity | Payment credential |
|---|---|---|---|
| MCP | `POST /mcp` tool `place_order` | OAuth token (client credentials, signed assertion) | FOYU Pay on file |
| A2A | `POST /a2a` `SendMessage` with a `application/vnd.foyu.cart+json` part | OAuth bearer token | FOYU Pay on file |
| UCP | `POST /ucp/{m}/checkout-sessions` then `/complete` | UCP agent profile signature | FOYU Pay handler `foyu_pay_test` |
| ACP | `POST /acp/{m}/checkout_sessions` then `/complete` | OAuth bearer token | Stripe Shared Payment Token (test) |
| MPP | `POST /mpp/{m}/orders` | Web Bot Auth / Visa TAP signature | Stripe Shared Payment Token (test) or the owner's FOYU mandate (`foyu`) |
| Visa TAP | `POST /m/{m}/checkout` | Visa TAP signature over method, path and body | FOYU Pay on file |

The MPP and TAP doors are described in `mpp-and-tap-doors.md`.

A payment token FOYU Pay cannot charge is refused at every door, before Magister is asked. Bridge never charges the
shopper's saved method in its place: to pay with the saved method, send no token (ACP always needs one).

When an order waits for the shopper's yes, Bridge keeps the token with the order, apart from the order itself and the
log, and pays with it after the yes. If the agent sends the order again with another token while it waits, that one pays;
another agent's token never does. It is wiped the moment the order is placed or cancelled.

## Buying the same basket again
The same basket, at the same price, from the same shopper and store is the same order, today or next month, whichever
assistant sends it. That is what stops a retry from charging twice. When the shopper wants it once more, the agent names
the order it repeats:

| Door | How |
|---|---|
| UCP, ACP, MPP, Visa TAP, and MCP or A2A as well | Header `FOYU-Repeat-Of: <order id>`, or the confirmation number (`FOYU-` and ten characters) |
| MCP | `repeat_of` in `place_order` |
| A2A | `repeatOf` in the FOYU extension's metadata |

- The order named must be finished (placed or cancelled) and belong to the same shopper, or to the same agent when no
  shopper is known. Otherwise the answer is that no such order exists.
- The basket and its price must be the same as in that order. If they changed, it is a new order already: send it without the name.
- Magister decides and FOYU Pay pays afresh, under the shopper's limits as they are now.
- Retries stay safe. Everything that names the same earlier order is one second order. A third purchase names the second order.
- An agent that sends the same basket under a new idempotency key and names nothing gets its first order back, with a
  notice (`duplicate_order`) that says how to buy it again.

## Idempotency keys and limits
Every order needs an idempotency key: the `Idempotency-Key` header (UCP, ACP, MPP, Visa TAP), `idempotency_key` (MCP)
or the FOYU extension's `idempotencyKey` (A2A). A key holds only letters, digits and `. _ : -`, up to 128 characters;
anything else is refused, so no text an agent writes reaches the event log (G6). Requests are rate limited per door,
per agent credential and per merchant (`RATE_LIMIT_*` in `.env.example`); a refused request gets 429 with `Retry-After`.

## Storage
Without `DATABASE_URL` everything lives in memory (fine for tests). With it, Bridge creates the `bridge` schema at start:

| Table | What it holds |
|---|---|
| `event_log` | Every event (instance, sequence, type, protocol, idempotency key, mandate id, agent id, order id, data, hash). Triggers refuse update, delete and truncate |
| `order_keys` | One row per order key: the claim that makes idempotency hold across instances. A claim older than 30 seconds with no order is taken over |
| `orders` | The latest state of each order |

Events are written behind the request, in order, and retried if the database is briefly away. `docker compose up` starts Postgres and Bridge reports `"storage":"postgres"` in `/bridge/v1/info`.

## Magister and FOYU Pay: real or double
| Set these | Bridge uses |
|---|---|
| `MAGISTER_URL`, `MAGISTER_API_TOKEN`, `MAGISTER_POLICY_PUBLIC_KEY_PEM_B64` | Magister's `POST /magister/v1/carts/decide` |
| `PAY_URL`, `PAY_API_TOKEN` | FOYU Pay's `POST /pay/v1/charges` (test mode only; a live answer is refused) |
| none | `MagisterDouble` (`test-double:magister`) and `PayDouble` (`test-double:pay`) |

`/bridge/v1/info` names which one is in use. The doubles copy the agreed rules and Magister's token format exactly. They are never presented as the real products.

| Rule | Where |
|---|---|
| Cart hash mismatch refused | Magister (real or double) |
| Unverified agent never gets an automatic order | Bridge (hold) and MagisterDouble |
| Same idempotency key gives the first decision | Magister (real or double) |
| Mandate limit, merchant list, expiry, principal | Magister (real or double) |
| Token signature, lifetime, every bound field | Bridge and FOYU Pay (real or double) |
| 5% take rate, balanced ledger, no card numbers | FOYU Pay (real or double) |

Known limits with the real products are listed in `versions.md` under "Not verified yet".

## Attribution
`GET /bridge/v1/attribution` (console token) counts orders per door, assistant and currency: placed, waiting for the shopper, cancelled, the amount placed and FOYU's fee. The door is the one the order first arrived through.

## Demo mandates
| Mandate | Shopper | Limit | Merchants |
|---|---|---|---|
| mdt_demo_1 | p_demo_1 | USD 100.00 | all |
| mdt_demo_small | p_demo_2 | USD 10.00 | all |
| mdt_demo_grocer_only | p_demo_3 | USD 500.00 | m_demo_grocer |
| mdt_demo_expired | p_demo_4 | expired | all |

The three demo stores (Harbour Grocer, Plum Books, Lantern Electronics) are fictional. One product description holds a prompt injection on purpose; tests prove it never reaches policy.

---
Source: https://foyu.ai/docs/bridge/protocols/order-path/
