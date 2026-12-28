# Payment credentials and identity (Gate 1)

Bridge never decides and never moves money. Each adapter below turns a protocol's credential into a canonical
`PaymentCredential`, `Mandate` or `Agent`. FOYU Magister's policy engine decides, and FOYU Pay instructs its
licensed partner. Card numbers are never received or stored (G2). Test mode only.

| Protocol | Pinned | Adapter | Conformance | What Bridge does |
|---|---|---|---|---|
| Stripe Shared Payment Tokens | API `2026-09-30.preview` | `packages/adapters/stripe-spt` | warn (a dated preview API, no release) | Maps a granted token to `PaymentCredential` (`stripe_spt`) with its usage limits. A `livemode: true` token is refused |
| Visa Trusted Agent Protocol | Web Bot Auth 0.2.0, tags `agent-browser-auth`, `agent-payer-auth` | `packages/adapters/visa-tap` | pass | Verifies the RFC 9421 signature against the agent's key directory: authority, tag, eight-minute window, nonce. Door: `GET /m/{m}/products/{sku}`. A signed agent is recorded as verified; a bad signature gets 401; an unsigned visitor gets the public page as unverified |
| Mastercard Agent Pay | Verifiable Intent v0.1.0 | `packages/adapters/mastercard-agent-pay` | pass | Verifies the chain L1 (issuer) → L2 (user) → L3b (agent): ES256, `sd_hash` links, delegated key, audience, nonce, checkout hash. Gives a `checkout_closed` mandate bound to one merchant-signed checkout and a `mastercard_agentic_token` reference |
| MPP, card, stripe and foyu methods | commit `aeaeb83` | `packages/adapters/mpp` | warn (unreleased pin) | Issues `WWW-Authenticate: Payment` challenges bound with HMAC-SHA256 (matches the spec's test vectors). Accepts intent `charge` with method `card` (an encrypted network-token payload), `stripe` (a Stripe Shared Payment Token, redeemed by FOYU Pay in test mode) or FOYU's own `foyu` (the owner's passkey-signed mandate, no payment data). The door offers `stripe` and `foyu`; `card` waits until FOYU Pay can charge a network token. Refuses anything shaped like a card number. Crypto methods stay off (ADR 0003) |

Conformance for the card networks is checked against the open standards they publish. Visa's and Mastercard's
own developer pages could not be read from the build machine; see `versions.md`.

The canonical credential has no field for the MPP Payment Account Reference (PAR). It is dropped, not stored.
A typed extension `mpp.payment_account_reference` is registered for when FOYU Pay's partner needs it.

# AG-UI renderer

**Pinned:** `@ag-ui/core` 1.0.5 (protocol 1.0). Package: `packages/adapters/agui`. Outbound only.

`renderCart` and `renderOrder` turn a FOYU cart or order into AG-UI events: `RUN_STARTED`, `ACTIVITY_SNAPSHOT`
(`foyu.cart` or `foyu.order`, carrying the canonical object and the approval link), then fixed FOYU sentences in
`TEXT_MESSAGE_*`, then `RUN_FINISHED`. Store text appears only inside the activity content, as data, never in
assistant text (G6). Every event is checked against the official `@ag-ui/core` schema in the tests. AG-UI is a
renderer, not one of the nine order doors, so it has no conformance report.

# Agent order risk signal to the networks

FOYU Magister signs an agent order risk claim into every decision token about an agent's cart (rule
`agent-order-risk/1`, FOYU-MAGISTER `src/order-risk.ts`, commit `73b025d`): score 0 to 100, band, factor codes and
the circuit breaker (`score` or `price_halt`). Bridge carries it to the card networks' outbound messages.

How it gets onto the order: `OrderPath.make` asks the Trust Profile gateway for `riskOf(decision)`, which returns the
claim only if the token verifies against Magister's policy key, names this decision, and the claim has exactly the
published shape (`packages/canonical/src/risk-claim.ts` `parseRiskClaim`: the rule id, a whole score, a band, factor
codes from Magister's list, the breaker). The claim is then `Order.decision.risk` in the canonical model. An
`orderRisk` in Magister's HTTP answer outside the token, a token that does not verify, a claim changed after signing
or a claim with any other field or code is never carried; the `policy.decided` event then says
`orderRiskRefused: true`. A deny carries none.

Where it lands, per adapter. **None of this is verified with Visa, Mastercard or Stripe**: it uses only extension
points their published specifications allow, and no network has been asked whether it reads them.

| Adapter | Outbound payload | Field | Why there |
|---|---|---|---|
| Visa TAP (`packages/adapters/visa-tap/src/risk.ts`) | Bridge's answer to a TAP-signed `POST /m/{m}/checkout` | `FOYU-Agent-Risk: rule="agent-order-risk/1", score=45, band=medium, factors=(credential_new velocity_burst), breaker=none` and `FOYU-Decision: id="pd_...", signer="did:foyu:policy#key-1", token-sha256=:<base64>:` (RFC 8941 dictionaries) | TAP (RFC 9421 + Web Bot Auth) defines how an agent signs requests and no merchant-to-network field; RFC 9421 lets any HTTP field be a signed component and RFC 8941 gives it a strict syntax |
| Mastercard Agent Pay (`packages/adapters/mastercard-agent-pay/src/checkout.ts`) | The merchant-signed `checkout_jwt` (Verifiable Intent 0.1.0) | `ai.foyu.agent_risk` `{ rule, score, band, factors, breaker? }` and `ai.foyu.decision_token_sha256`, next to the existing `ai.foyu.decision_id`, `ai.foyu.decision_outcome`, `ai.foyu.cart_hash` | VI leaves the checkout JWT's payload to the merchant; RFC 7519 §4.3 allows private claims with collision-resistant names. Inside the JWT the claim is covered by the merchant's signature and the mandate's `checkout_hash` |
| Stripe SPT (`packages/adapters/stripe-spt/src/spt.ts` `paymentIntentParams`, `riskMetadata`) | The PaymentIntent FOYU Pay's partner adapter creates with the granted token | `metadata[foyu_risk_rule]`, `[foyu_risk_score]`, `[foyu_risk_band]`, `[foyu_risk_factors]` (comma list), `[foyu_risk_breaker]`, `[foyu_decision_id]`, `[foyu_decision_token_sha256]` | Stripe publishes PaymentIntent `metadata` for the seller's key-value data (50 keys, 40-character keys, 500-character values) and Radar rules can read it; the SPT preview defines no risk field |

Every form carries the decision id and the SHA-256 of Magister's signed token, so a party that holds the token (FOYU
Pay sends it to its partner as evidence on `POST /pay/v1/charges`) can check the claim against Magister's published
key. Tests: `test/risk-claim.test.ts`.

---
Source: https://foyu.ai/docs/bridge/protocols/payments/
