# FOYU Pay threat model (STRIDE)

Scope: the Pay API, its workers, the Postgres store, the partner adapters (Stripe Connect and Adyen for Platforms,
sandbox hosts), and incoming and outgoing webhooks. Out of scope: FOYU ID, Magister and the partners' own systems.

## Assets
- Shopper money: never in FOYU's hands (direct charges on the merchant's account; G1).
- FOYU's own fee and the ledger (hash-chained, append-only, anchored daily).
- Mandates and policy decisions (signed by FOYU ID and Magister's policy engine).
- API keys (only their SHA-256 is stored), partner keys and webhook secrets (environment only), signing keys.

## S: Spoofing
| Threat | Control | Evidence |
|---|---|---|
| An agent or app acts without the shopper's consent | Every instruction needs a signed intent and cart mandate and a signed policy decision under 60 s old (strict mode) | `test/api.integration.test.ts` "refuses an instruction without a valid signed decision or mandate"; `test/v03.test.ts` |
| Someone uses a stolen agent key | Revocation list from FOYU ID; unknown keys never verify | `test/v02.test.ts` (revoked key), `test/api.integration.test.ts` (stolen key) |
| A merchant claims delivery to get paid | Only proofs signed by FOYU Promise or Magister move money | `test/m3.pay-on-proof.test.ts` |
| A forged partner webhook | Stripe HMAC with a 5-minute window, Adyen HMAC; secret rotation accepts old and new only | `test/m9.hardening.test.ts` "webhook signatures" |
| A forged ledger anchor | Ed25519 signature over the anchor body; keys published at `/pay/v1/keys` | `test/m8.ledger.test.ts`, `test/m9.hardening.test.ts` |

## T: Tampering
| Threat | Control | Evidence |
|---|---|---|
| Changing the amount after approval | Partner authorises the exact cart amount; the decision token binds the amount | `test/api.integration.test.ts` (tampered amount) |
| Editing or deleting ledger rows | Append-only triggers on every ledger table and partition; hash chain; daily signed anchors; incremental chain check | `test/v03.test.ts`, `test/m8.ledger.test.ts` |
| Replaying a cart mandate, a policy decision or a proof | Cart nonce, policy decision id and proof id each used once, kept in the store (decision rule added after FOYU Magister's red-team review) | `test/v02.test.ts`, `test/m3.pay-on-proof.test.ts`, `test/m10.concurrency.test.ts` |
| Swapping a dispute evidence pack | The pack's hash travels with the submission (`foyu_pack_hash`) | `test/m6.merchant.test.ts` |

## R: Repudiation
| Threat | Control | Evidence |
|---|---|---|
| "I never approved this order" | The receipt holds every share and is written before authorisation; the shopper's signed cart mandate and the policy decision are kept as evidence | `test/v02.test.ts`, `test/m6.merchant.test.ts` (evidence pack) |
| "The ledger was changed later" | Daily anchors chained to each other; ledger proofs against the signed anchor | `test/m8.ledger.test.ts` |

## I: Information disclosure
| Threat | Control | Evidence |
|---|---|---|
| Card numbers or bank details reach FOYU | Only partner tokens and mandate ids; a card-like number in any field is refused (G2) | `test/custody.property.test.ts`, `src/partner.ts` `assertNoCardData` |
| Tenants see each other's charges | Every read is filtered by the caller's tenant; shopper reads need the shopper's principal | `test/api.integration.test.ts`, `test/m5.shopper.test.ts` |
| Secrets in responses or the repo | Fuzz test checks no key, secret or private key ever appears in a response; secret scan in CI | `test/m9.hardening.test.ts`, `scripts/secret-scan.mjs` |
| Trust Score used against shoppers | Only merchants and agents are scored; only the partner-risk key may read it (DR 0005) | `test/m6.merchant.test.ts` |

## D: Denial of service
| Threat | Control | Evidence |
|---|---|---|
| A partner is down or black-holed | Fail over only on a definite refusal; unknown outcomes retry the same partner with the same key; partner timeout | `test/m7.reach.test.ts`, `test/m9.hardening.test.ts` chaos (0 duplicates) |
| Huge or malformed bodies | 1 MB body limit; JSON errors are 400s; fuzzing of every operation never yields a 500 | `src/runtime/serve.ts`, `test/m9.hardening.test.ts` |
| Request floods | **Open**: rate limiting belongs at the edge (load balancer or API gateway), per key; not in this service yet |

## E: Elevation of privilege
| Threat | Control | Evidence |
|---|---|---|
| A merchant key calls operator functions | Scopes per key, checked for every operation from the spec | `test/api.integration.test.ts`, fuzz test (random keys on every operation) |
| A model (LLM) moves money or sets ALLOW | The kernel only acts on a signed decision from the deterministic policy engine; no model code in Pay | CLAUDE.md rule 2; `src/decision-token.ts` |
| Turning on real money or x402 | Live keys and `PAY_MODE=live` are refused; `PAY_RAIL_X402` must be off | `test/m7.reach.test.ts`, `src/runtime/config.ts` |

## Open items (for the gap table)
- Rate limiting at the edge; WAF rules.
- Signing in a real key service (the KMS slot exists; the provider and its Ed25519 support are a deployment choice).
- An external penetration test before any live use (needs the owner and counsel).
- Database access controls (roles per service, no superuser) are set in the deployment, not in this repo.

---
Source: https://foyu.ai/docs/pay/security/stride/
