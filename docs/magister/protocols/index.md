# Protocol reach

Magister speaks five wire protocols and signs for a sixth. This page is the honest version of a logo wall:
for each one, what we read, when we read it, which of our field mappings rest on a stated requirement and
which rest on an example, and what we could not verify at all.

`GET /magister/v1/protocols` serves the same information as JSON, so a counterparty never has to read this
file or our source to find out.

Nothing here is live. No payment keys exist in this repository and FOYU Pay runs as a test double.

## The register

| Protocol | State | Pinned to | What it is here |
|---|---|---|---|
| AP2 | reference | Checkout and Payment mandates as published | A mandate pair, with both hash bindings checked |
| ACP | reference | `2026-04-17` | Create-session body plus the allowance we would authorise |
| UCP | reference | `2026-08-25` | `POST /checkout-sessions`, the three required headers, the AP2 extension |
| A2A | reference | `1.0` | `SendMessage` with a data part, and a corrected agent card |
| MCP | reference | `2025-06-18` | A JSON-RPC tool server with six tools and no approve tool |
| Visa TAP | headers | as published | RFC 9421 request signing and verification |
| Mastercard Agent Pay | unspecified | — | No wire contract is published that we could retrieve |
| x402, MPP | disabled | — | Off on purpose; the reason is below |

"reference" means implemented with a conformance test against a recorded sample, not that anything is
running against a counterparty.

## What each adapter does, and what it refuses to do

### AP2 — `src/protocols/ap2.ts`

AP2 states that the Checkout Mandate's `checkout_hash` and the Payment Mandate's `transaction_id` are both
the base64url hash of the `checkout_jwt` value. The adapter computes both and, on the way in, recomputes
both and refuses the pair if either differs. Swapping a cheaper cart into a mandate pair therefore fails on
the first check, and swapping it into both mandates fails on the second — there is a test for each.

Two things it will not do:

- **It does not forge a merchant signature.** AP2 requires `checkout_jwt` to be a merchant-signed JWT and
  FOYU is not the merchant. Without a `signCheckout` callback the adapter emits the RFC 7519 unsecured form
  (`alg: "none"`), which is enough to test the mapping and not enough to send anywhere. An *incoming*
  signed JWT is refused unless a verifier was supplied: it is not treated as trustworthy by default.
- **It does not originate a payment instrument.** The closed Payment Mandate requires one, and FOYU never
  holds card numbers (G1, G2), so the field is an input and the default is a clearly named test double.

The Intent Mandate and Cart Mandate pages do not load, and nothing we read says whether "Checkout Mandate"
is the renamed Cart Mandate — so this adapter binds a cart, not an intent, and says so.

### ACP — `src/protocols/acp.ts`

The parts we could verify are modelled; the part we could not is not guessed. The `CheckoutSession` object
— its status enum, totals, currency and fulfilment fields — is served only through a raw file view and a
json-schema directory, both of which refuse automated fetches, so this adapter does not model a
CheckoutSession. A merchant integration must confirm it first.

What it does model: the create-session body's `items`, and the delegate-payment `Allowance`, whose six
required fields are published — including `currency` as `^[a-z]{3}$`, so the adapter lowercases on the way
out and uppercases on the way back, with a test for it.

It deliberately builds **no `DelegatePaymentRequest`**, because that object requires
`payment_method.number`: a card number. That call belongs to the shopper's credential provider. A test
asserts the string `payment_method` does not appear anywhere in what we emit.

ACP's create request has no field for a unit price — the merchant is authoritative — so FOYU's priced lines,
mandate id and decision id ride in `metadata`, which the spec types as a required object of string values.
On the way back in, the session's items must match those priced lines one for one, and the allowance's
`max_amount` must equal their sum.

### UCP — `src/protocols/ucp.ts`

The best specified of the five, so the mapping is the most literal. Three facts shape it:

1. **UCP has no merchant-identity field.** The business is identified out of band, by its base URL and its
   `/.well-known/ucp` profile, so FOYU's merchant becomes the request's endpoint rather than a body field.
2. **The business is authoritative for prices.** A create request carries ids and quantities only.
3. **The AP2 extension says exactly where a mandate goes**, and `ucpCompleteBody` puts it there: the
   checkout mandate at `ap2.checkout_mandate`, the payment mandate at
   `payment.instruments[*].credential.token`.

`buildUcpProfile` serves FOYU's own profile, with `services` and `payment_handlers` present even when empty
and `keys` at the top level outside `ucp`, as the spec requires.

The one place we are guessing is marked as such: FOYU's mandate id and priced lines travel in `signals`
under `ai.foyu.decision`, following UCP's reverse-domain extension convention, but the spec names only
`dev.ucp.buyer_ip` and `dev.ucp.user_agent` there, so a business may reject an unknown key.

### A2A — `src/protocols/a2a.ts`

Reading the v1.0 specification found a real conformance break in our own agent card, now fixed: **there is
no top-level `url` in A2A v1.0**. The endpoint lives in `supportedInterfaces[]`, each entry carrying `url`,
`protocolBinding` and `protocolVersion`; `protocolVersion` moved off the card and `preferredTransport` and
`additionalInterfaces` were consolidated into that array. A v1.0 client reading our old card had no way to
learn our endpoint or which binding we speak. `capabilities.extendedAgentCard` likewise replaced
`supportsAuthenticatedExtendedCard`.

Three more things v1.0 changed that memory of 0.3 would have got wrong, each with a test:

- Methods are `SendMessage` and `GetTask`, not `message/send` and `tasks/get`.
- **A Part has no discriminator.** v1.0 removed `kind`; the content type is decided by which member is
  present (`text`, `raw`, `url`, `data`). So a structured payload is a Part whose `data` is set, and
  `kind: "data"` does not exist.
- Role values are `ROLE_USER` and `ROLE_AGENT`.

An absent or empty `A2A-Version` means version 0.3, which this adapter refuses rather than treat as 1.0.

### MCP — `src/protocols/mcp.ts`

This is Magister's own small reference server, at MCP `2025-06-18`. The servers assistants connect to are
FOYU's at foyu.ai and FOYU Bridge, with newer versions:
[which server speaks which version](https://foyu.ai/docs/mcp/#versions).

`POST /magister/v1/mcp` speaks JSON-RPC 2.0: `initialize`, `ping`, `tools/list`, `tools/call`. A
notification gets 202 and no body. Six tools: `find_products`, `place_order`, `get_order`, `list_orders`,
`get_my_limits`, `pause_all_orders`.

**There is no approve tool, and there cannot be one.** Approving an order takes the shopper's signature over
the exact cart. When a decision comes back as "ask", the tool result carries `approval_path` and a line
saying the caller cannot approve it, and nothing else happens. `pause_all_orders` is in the list because G7
has to be reachable from every surface.

A refusal from the service becomes a JSON-RPC error carrying the same RFC 9457 problem `type` and status a
REST client would have seen, so an MCP client can branch on the same values.

The `Idempotency-Key` header is **optional on this endpoint and only this endpoint**, because an MCP client
cannot be asked to invent a key to read a tool list. The three tools that write refuse without one, so the
house rule still holds: every action carries a mandate id and an idempotency key. The invariant test in
`test/api.test.ts` names this exception explicitly rather than quietly skipping it.

### Visa TAP — `src/protocols/tap.ts`

TAP's agent-recognition requirement is small and fully published, so it is implemented rather than
described: two standard RFC 9421 headers (`Signature-Input`, `Signature`), covered components
`("@authority" "@path")` and no others, and six required parameters — `created`, `expires`, `keyid`, `alg`,
`nonce`, `tag` — with `tag` carrying the intent as `agent-browser-auth` or `agent-payer-auth`. Signing and
verification both work, and the tests cover a wrong path, an expired signature, a signature from the future,
the wrong tag, an unknown key and a tag outside the two the spec names.

What is *not* published, and so is not assumed: a `Signature-Agent` header (the page uses the words
"signature agent" in prose only), any Visa-proprietary header, and any complete list of permitted
algorithms — `Ed25519` appears in the examples and that is what we sign with.

One deliberate difference: the published signature-base example puts the signature label inside the base
string (`"@signature-params": sig2=(...)`), which RFC 9421 §2.5 does not. We follow RFC 9421, since the page
itself cites that RFC. A counterparty test would settle it.

TAP's richer objects — the Agentic Consumer Recognition Object, the Agentic Payment Container, the browsing
IOU — are published and deliberately not implemented: they carry cardholder credentials and payment tokens.

### Mastercard Agent Pay — unspecified

Mastercard publishes no header or field-level wire contract in its reachable developer documentation. The
Verifiable Intent pages describe a three-layer SD-JWT credential (L1 issued by Mastercard, L2 signed by the
cardholder, L3 signed by the agent) and mTLS on some APIs; "Agentic Tokens" appears only in an April 2025
press release and not in any technical page. The OpenAPI files that would state the names could not be
retrieved from this environment. Building an adapter now would mean inventing field names, so there isn't
one, and the register says why.

### x402 and MPP — off, on purpose

Both are pay-per-request schemes: the server answers HTTP 402 with a price and the agent pays from its own
wallet to proceed. FOYU's model is the other way round. Every movement of money here is bound to a mandate
the shopper signed, to a cart, and to a policy decision that can be replayed afterwards; and FOYU never
holds funds. An agent wallet paying per request has no mandate, no cart and no decision to bind to, so an
order placed that way could not be explained to the shopper or reconstructed in a dispute.

Turning them on is not an afternoon's wiring. It needs a decision about who holds that wallet and under what
signed authority — the owner's decision, with a partner contract and counsel's sign-off behind it.
`MAGISTER_ENABLE_PAYMENT_PROTOCOLS` exists so that decision is recorded in configuration rather than in a
code change; setting it does not conjure an adapter, and a test proves the default is off.

FOYU Bridge does have an [MPP door](https://foyu.ai/docs/bridge/protocols/mpp-and-tap-doors/), and it does not go
around this rule. It turns the request into an ordinary order under the shopper's mandate, Magister decides it, and
FOYU Pay charges only what was allowed or approved. Bridge keeps x402 off too.

## A cart that arrives from outside

`POST /magister/v1/carts/decide` is the single entry point for a cart that came in over any of these wires
rather than from a FOYU proposal. Agreed with the FOYU Bridge thread, and deliberately narrow:

- **The same engine.** It runs `evaluatePolicy`, the same deterministic function a tap runs. There is no
  second policy path.
- **Typed fields only.** Skus, quantities, whole-number amounts, a merchant id. No free text reaches the
  engine at all, so nothing in a listing or a message can be read as an instruction (G6).
- **Decide only.** It places nothing; placing stays `POST /orders`.
- **The hash binds the cart.** A caller that sends `cartHash` has it checked against the cart we hash
  ourselves, and a mismatch is refused with 422. The cart you showed someone and the cart we decided cannot
  drift apart.
- **An uncertified agent never reaches "allow".** An agent below tier 1 gets "ask" at best, with the reason
  said plainly. Certification moves that line, not the wording of the request. A request that *says* its
  agent is verified changes nothing: the claim can only lower what the certification registry told us, never
  raise it.
- **Nor does a category the caller typed.** Each line's category is resolved from the catalogue we hold for
  that merchant — the one they lodged through the API, or the one the store agent we run for them serves.
  A sku we hold nothing for is capped at "ask" and the reason names it, because otherwise a caller could
  call anything coffee and turn a scope refusal into an allow. A declared category that is out of scope is
  still refused outright; the cap only ever moves an "allow" down.

Both caps and the engine call live in one function, `decideIncomingCart` in `src/cart-decision.ts`, which
the HTTP endpoint and `Magister.decideCart` — the `Orchestrator.decideCart` the PoC calls through
`@foyu/schemas` — both go through, so the two paths cannot drift. The contract's cart carries no category
field at all, so a runtime with no catalogue for the merchant refuses a category-scoped mandate rather than
guessing; that is the gap a merchant integration closes by lodging a catalogue.

The token it returns is the ordinary decision token: signed, 60 seconds, bound to merchant, amount and cart
hash. A token for an "ask" cannot be used without the shopper's signed cart mandate, and FOYU Pay refuses
anything else.

A test sends the same cart through the AP2 adapter and the UCP adapter and asserts both produce one cart
hash and one outcome: one cart, one decision, whichever wire it came in on.

## Keeping this page honest

The samples in `test/protocols.test.ts` are recorded, not fetched, so the suite runs offline and a spec
change shows up as a failing test rather than silent drift. Each adapter's `provenance` record carries the
pages it was built from and the date they were read, and every mapping is labelled `spec`, `example`,
`out_of_scope` or `unverified`. A test asserts that every implemented protocol has at least one source with
a readable date, and that Mastercard's entry is labelled `unverified` throughout rather than filled in.

When a spec moves, the honest repair is to re-read it, change the dates, and let the failing tests say what
changed.

---
Source: https://foyu.ai/docs/magister/protocols/
