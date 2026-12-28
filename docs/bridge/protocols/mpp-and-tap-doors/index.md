# The MPP and Visa TAP order doors

Both doors are for agents that buy on the web with a signed HTTP request. Both use the shared order path
(`order-path.md`): Magister decides, FOYU Pay pays. Test mode only.

## Who the agent is
The agent signs the request with Web Bot Auth (the Visa TAP profile, RFC 9421). For an order the signature must
cover `@method`, `@authority`, `@path` and `content-digest`, so nobody can change the cart on the way. A nonce can
be used once. An unsigned order gets 401 with `WWW-Authenticate: Signature`. Bridge never presents the agent as a
human (G4).

Bridge knows an agent's keys once the agent has proved them ([Prove who your agent is](https://foyu.ai/docs/bridge/outside-agents/)). A proven
agent may look at products; an order from one that FOYU has not set `live` gets 403 `agent_not_live`.

The body holds only `lines` (sku and quantity) and an optional `mandate_id`. Any other field is refused, so store or
agent text cannot reach policy (G6). Every order needs an `Idempotency-Key` header (up to 128 characters).

`FOYU-Repeat-Of` buys the same basket again on purpose ([the order path](https://foyu.ai/docs/bridge/protocols/order-path/#buying-the-same-basket-again)).

## Visa TAP: `POST /m/{merchant}/checkout`
One signed request places the order. Answers: 201 placed, 202 waiting for the shopper, 403 refused by policy.

## MPP: `POST /mpp/{merchant}/orders`
Pinned to `tempoxyz/mpp-specs` commit `aeaeb83`. Two methods: `stripe`
(draft-stripe-charge-00) and FOYU's own `foyu` ([mpp-foyu-method.md](https://foyu.ai/docs/bridge/protocols/mpp-foyu-method/)).

1. Without `Authorization: Payment`, Bridge prices the cart and answers **402** with one `WWW-Authenticate: Payment`
   challenge per method, all in one header: `stripe` (only when `BRIDGE_MPP_STRIPE_PROFILE` is set),
   then `foyu`. Each is for the merchant's total, bound with HMAC to the cart hash and the merchant, and expires in
   five minutes.
2. The agent picks one and sends the same request again with `Authorization: Payment <credential>`:
`stripe`: a Stripe Shared Payment Token (`payload.spt`, `spt_...`). Bridge checks the challenge named its own
     Stripe profile and passes the token to FOYU Pay as `stripe_spt`. FOYU Pay creates the Stripe PaymentIntent in
     test mode; Bridge never calls Stripe;
`foyu`: no payment data, only the owner's passkey-signed FOYU mandate. FOYU Pay charges the method on file.

   Bridge checks the challenge, the cart, the amount and the currency, then places the order. A placed order comes
   back with a `Payment-Receipt` header whose `method` is the method used and whose `reference` is FOYU Pay's
   instruction id. An order that needs the shopper answers 202 with the approval link; nothing is paid.

`BRIDGE_MPP_SECRET` signs the challenges. Every Bridge instance must share it; if it is empty, each start makes a
random one (fine for one instance and for tests). `BRIDGE_MPP_STRIPE_PROFILE` is FOYU's Stripe Business Network
Profile id; Bridge refuses to start with one that does not begin `profile_test_`. Stripe offers Shared Payment
Tokens only to sellers in the US, Canada and some European countries. Crypto methods (Tempo, stablecoins,
Lightning, other chains) stay off (ADR 0003). The method `card` (draft-card-charge-00, an encrypted network token) is read
by the adapter but not offered: FOYU Pay cannot charge a network token yet.

---
Source: https://foyu.ai/docs/bridge/protocols/mpp-and-tap-doors/
