# Security policy

FOYU Pay is FOYU's payment instruction and ledger service. No live keys, no real money and no switch for real money
exist in this repository (ADR 0004).

## Reporting a vulnerability
Please report privately to the owner, Edoardo Ferrazzani (`@EdoardoFerrazzani` on GitHub), not in an issue,
pull request or any shared channel. This repository is internal, so GitHub's private vulnerability reporting is not
available for it.

Say what you found, how to reproduce it, and what it lets an attacker do. Do not test against systems you do not
own: use `docker compose up` locally (see AUDIT.md). The staging service at
`https://foyu-pay-api.onrender.com` holds no real money; please do not load-test or fuzz it.

No response time or bug bounty is promised at this stage.

## What FOYU Pay never holds
- **No funds (G1).** FOYU Pay sends instructions to a licensed partner. Charges are direct charges on the merchant's
  own account at the partner; FOYU's fee is an application fee. `assertZeroCustody` (`src/partner.ts`) refuses any
  request that would route money through FOYU (transfers, destination charges, `on_behalf_of` and similar), and a
  1,000,000-sequence property test runs in CI (`test/custody.property.test.ts`).
- **No card data (G2).** FOYU Pay stores no card numbers, bank account numbers or passwords. The partner holds the
  shopper's payment method; FOYU Pay sees only the partner's tokens and references. `assertNoCardData`
  (`src/partner.ts`) refuses any request in which a token, account, debit mandate or metadata value looks like a
  card number. Payout records are returned without the beneficiary's bank account.
- **No plain API keys.** Only the SHA-256 of each API key is kept (`config/seed.json`, `PAY_API_KEYS`).
- **No secrets in the repository.** Partner keys, webhook secrets and database URLs come from the host's settings
  (`.env` locally, gitignored; Render's environment in staging). `.env.example` holds only local simulator values.

## Controls in place
| Area | Control | Where |
|---|---|---|
| Consent | Every charge needs a signed cart mandate and a signed policy decision under 60 s old (strict mode) | `src/mandates.ts`, `src/decision-token.ts`, `src/kernel/checks.ts` |
| Replay | Idempotency-Key on every POST; cart nonce, decision id and proof id each used once | `src/api/idempotency.ts`, `src/kernel/instructions.ts` |
| Integrity | Append-only ledger (database triggers), hash chain, daily Ed25519-signed anchors | `src/postgres.ts`, `src/ledger.ts`, `src/anchor.ts` |
| Webhooks in | Partner signatures checked (Stripe, Adyen, Checkout.com, HitPay HMAC; PayPal's verify endpoint), secret rotation | `src/webhooks.ts`, `src/adyen.ts`, `src/providers/` |
| Webhooks out | Signed, from an outbox, with retries | `src/api/webhooks-out.ts` |
| Access | API keys with scopes per operation; tenant isolation on every read | `src/api/router.ts` |
| Real money | `PAY_MODE=live`, live keys and live hosts refused at start-up; x402 must be off | `src/runtime/config.ts`, `src/rails.ts` |
| Signing keys | Signer interface with a key-service slot (`PAY_SIGNER=kms`, `PAY_REQUIRE_KMS=true`); rotation; public keys at `/pay/v1/keys` | `src/keys/signer.ts` |
| Input | 1 MB body limit; malformed JSON is a 400; fuzzing of every operation finds no 500 | `src/runtime/serve.ts`, `test/m9.hardening.test.ts` |

The threat model (STRIDE), with the test behind each control, is docs/security/stride.md.

## Scanning
On every pull request: `pnpm audit` (moderate and above fails), a licence allow list, the repo's secret pattern scan
(`.github/workflows/ci.yml`), gitleaks over the full history (`.github/workflows/secrets.yml`), and CodeQL through
GitHub's default code-scanning setup. A CycloneDX SBOM is produced on main and on each release
(`.github/workflows/sbom.yml`), and release tarballs carry a build-provenance attestation
(`.github/workflows/release.yml`). All actions are pinned to commit SHAs.

## Known gaps
- No rate limiting or WAF in this service; it belongs at the edge and is not in place yet (live-readiness gate E3).
- No external penetration test yet (gate E2).
- Signing in a real key service is not configured yet (gate E1).
- Database roles per service are set in the deployment, not in this repository.

These are tracked in `config/live-readiness.json`; `pnpm live-readiness` prints what is open.

---
Source: https://foyu.ai/docs/pay/security/
