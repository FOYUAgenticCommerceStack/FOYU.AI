# AP2 adapter and the Universal Cart path

**Pinned:** AP2 v0.2.0 (SD-JWT mandates). Adapter: `packages/adapters/ap2`.

## Mandates
| AP2 vct | Canonical `Mandate.kind` |
|---|---|
| `mandate.checkout.1` | checkout_closed (bound to one merchant-signed checkout by `checkout_hash`) |
| `mandate.checkout.open.1` | checkout_open |
| `mandate.payment.1` | payment_closed |
| `mandate.payment.open.1` | payment_open |

The schema constants end in `.1`; the spec text omits it. Bridge accepts both. `risk_data` is refused, because an opaque blob could carry instructions (G6). Bridge keeps the mandate exactly as received in `Mandate.raw` and never rewrites it.

## Verifying a presentation
`verifyAp2Presentation` checks the issuer's signature (FOYU ID or the shopper's trusted surface), every disclosure, the key-binding JWT signed by the `cnf` key, its audience, its age (5 minutes) and its nonce (one use). The `cnf` key thumbprint is the agent's identity (G4).

## Universal Cart path (UCP checkout + AP2 mandate)
1. The agent creates a UCP checkout. Bridge prices it from the merchant and signs it (`ap2.merchant_authorization`, ES256, detached JWS over the checkout without `ap2`).
2. The shopper's trusted surface issues a closed checkout mandate whose `checkout_jwt` is that signed checkout and whose `checkout_hash` is its SHA-256.
3. The agent completes the checkout with `ap2.checkout_mandate` (SD-JWT plus key binding, audience = the merchant's UCP service URL).
4. Bridge verifies the presentation and that `checkout_hash` matches the checkout the merchant signed, then binds the mandate to Magister's cart hash.
5. Magister decides as always. A mandate FOYU ID does not hold gets `ask`; FOYU Pay accepts an `ask` only with the shopper's approval or a verified cart mandate bound to exactly this cart and amount (Magister `verifyDecisionToken`).

Tested in `test/m4-gate0.test.ts` ("UCP door and the Universal Cart path").

---
Source: https://foyu.ai/docs/bridge/protocols/ap2/
