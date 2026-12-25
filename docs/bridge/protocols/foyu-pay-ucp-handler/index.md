# FOYU Pay as a UCP payment handler

Every merchant's UCP profile (`/m/{merchant}/.well-known/ucp`) offers the handler `foyu_pay_test`. Its spec page is
served by Bridge at `/handlers/ai.foyu.pay`, and its config schema at `/handlers/ai.foyu.pay/config.schema.json`.

The config says, in fields an agent can read before it pays:
`mode`: `test` (no live money until a signed partner contract, counsel's sign-off and the owner's go-ahead).
`accepts`: the credentials FOYU Pay takes (`stripe_spt` in test mode, `network_token`, `foyu_pay_token`).
`requires`: a policy decision from FOYU Magister and an idempotency key.
`fee`: FOYU's take rate, 500 basis points, collected as an application fee and shown before authorisation.

The handler never receives a card number (G2) and FOYU Pay never holds funds (G1).

---
Source: https://foyu.ai/docs/bridge/protocols/foyu-pay-ucp-handler/
