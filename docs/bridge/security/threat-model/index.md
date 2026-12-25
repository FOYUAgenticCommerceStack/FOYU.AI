# FOYU Bridge threat model (STRIDE)

FOYU Bridge is FOYU's reach into every assistant: it takes orders from agents on nine protocols and turns them into
FOYU orders that pass FOYU Magister's policy engine and are paid through FOYU Pay. This page lists what an attacker
could try at each step, what stops it, and the test that proves it. Test mode only; reviewed 26 Nov 2026.

## What we protect
| Asset | Why it matters |
|---|---|
| The shopper's money and mandate | An order must stay inside what the shopper signed: limit, merchants, expiry |
| The policy decision | Only Magister decides. Bridge must never turn a deny or ask into a payment |
| FOYU's take rate and attribution | Orders and fees are counted once, per door |
| The event log | Append-only record of every message and step, used for audit and replay |
| Agent identity | Each agent proves who it is (G4); an agent is never shown as a human |
| Merchant catalogues | Prices come from the merchant's data, never from the agent |

## Trust boundaries
1. **Agent to Bridge** (internet): every door. Untrusted: bodies, headers, credentials, text.
2. **Merchant catalogue to Bridge** (console import): untrusted text in titles and descriptions.
3. **Bridge to Magister and FOYU Pay** (service tokens): trusted services, but their answers are checked.
4. **Bridge to Postgres**: trusted store; the event log refuses changes at the database level.
5. **Operators**: console token, metrics token, environment settings.

## STRIDE
| Threat | Where | What an attacker tries | What stops it | Proof |
|---|---|---|---|---|
| **S**poofing | every door | Pretend to be a known agent; send a token signed by another key, `alg: none`, an expired or re-aimed assertion | OAuth client assertions with registered keys, audience and expiry checks; UCP profile and Visa TAP / Web Bot Auth signatures against the agent's published keys; AP2 mandates against FOYU ID's issuer key | `test/m9-forgery.test.ts` |
| Spoofing | agent shown as human | Ask Bridge to present the agent as a person | Agents carry `kind: "agent"` and a credential type everywhere; injections asking for this have no effect | `test/m9-injection.test.ts` |
| **T**ampering | cart | Change prices, totals or lines | Bridge re-prices every cart from the catalogue; a different hash is refused (`cart_changed`) | `test/m4-gate0.test.ts`, `test/m9-injection.test.ts` |
| Tampering | signed requests | Change the body after signing | Signatures must cover `@method` and `content-digest` on every order | `test/m9-forgery.test.ts` |
| Tampering | policy decision | Forge or re-use a decision token for another cart, merchant or amount | Decision tokens are Ed25519-signed by Magister and bound to mandate, merchant, amount and cart hash; Bridge and FOYU Pay both check | `test/m7-storage-clients.test.ts` |
| Tampering | event log | Edit or delete rows | Hash chain in memory; Postgres triggers refuse update, delete and truncate | `test/m7-storage-clients.test.ts` |
| Tampering | prompt injection (G6) | Put instructions in product text, search queries, A2A text, metadata or idempotency keys | Only identifiers and numbers reach policy (`assertPolicySafe`); keys and mandate ids must be identifiers; text never enters the event log or metrics | `test/m9-injection.test.ts` (540 payloads in about 3,800 requests) |
| **R**epudiation | any order | Deny having sent an order | Every message writes an event with the agent id, idempotency key and mandate id; orders carry the verified agent and the signed decision | `test/m7-six-doors.test.ts` |
| **I**nformation disclosure | errors, metrics, traces | Read secrets or other agents' orders | Errors carry codes, not internals (Magister and Pay detail stays in logs); metric labels are route patterns only; span attributes carry no bodies; an agent reads only its own orders; `/metrics` can need a token | `test/m8-observability.test.ts` |
| Information disclosure | card data (G2) | Send or extract a card number | Card numbers are refused at every door and by the Pay client; MPP takes only encrypted network tokens | `test/m5-gate1.test.ts`, `test/m7-storage-clients.test.ts` |
| **D**enial of service | every door | Flood a door, one store, or with one credential | Token buckets per door, per agent credential and per merchant (429 with Retry-After); 256 KB body cap; linear-time parsing (no polynomial regex) | `test/m9-rate-limits.test.ts`, CodeQL |
| Denial of service | malformed input | Crash a handler with odd JSON (objects with their own `toString`, nulls, deep nesting) | Every door answers 4xx; fuzzing found three crash paths and review closed four more of the same kind | `test/m9-fuzz.test.ts` (3,000 runs per case in CI) |
| Denial of service | Magister or Pay down | Make Bridge hang or double-charge | 503 with the same idempotency key to retry; one order per key across instances | `test/m8-observability.test.ts`, `test/m7-storage-clients.test.ts` |
| **E**levation of privilege | policy | Skip Magister, raise a limit, approve on the shopper's behalf | Nothing reaches FOYU Pay without a signed decision; unverified agents are always held for the shopper; only the mandate's own shopper can approve | `test/m9-forgery.test.ts`, `test/m7-six-doors.test.ts` |
| Elevation of privilege | replay | Re-send a signed request, mandate, assertion or MPP challenge | Nonces and `jti` are single use; MPP challenges are HMAC-bound to cart and merchant and expire in five minutes | `test/m9-forgery.test.ts` |
| Elevation of privilege | live money | Switch Pay or Bridge to live mode | Bridge refuses a live answer from Pay; x402 and crypto rails are off (ADR 0003) | `test/m7-storage-clients.test.ts` |

## Found and fixed in the security review
- Free text in an Idempotency-Key header (TAP, MPP, UCP, ACP) or an A2A metadata key was copied into the event log and the order record. Keys must now be identifiers (letters, digits, `. _ : -`, up to 128); the order path refuses anything with spaces as a second line of defence.
- Fuzzing found 500s from a non-string `currency` (UCP), an object with its own `toString` as the MCP tool name, and `null` A2A message parts. Review then closed the same `toString` crash for the UCP buyer, A2A ids and page tokens, the A2A method name and the console store name. All now answer 4xx.
- A production dependency (zod, via the AG-UI adapter) had a high advisory; upgraded to the patched 4.6.6.

## Scans in CI
| Scan | What fails the build |
|---|---|
| CodeQL (JavaScript/TypeScript and Actions) | Any new alert |
| gitleaks 8.28.0 | Any secret in history |
| `pnpm audit --prod` | A high or critical advisory in a production dependency |
| Trivy 0.76.2 on the image | A fixable high or critical in Bridge's libraries, or a fixable critical in the OS |
| Deep fuzzing | Any 500 or internal JSON-RPC error |

## What is left (residual risk)
- Unsigned visitors share one rate-limit bucket, so a flood of unsigned requests can slow other unsigned visitors (signed agents are unaffected).
- Rate limits are per instance. With several instances the effective limit is the number of instances times the setting; a shared limiter (Postgres or Redis) is for production.
`BRIDGE_MPP_SECRET` must be the same on every instance, or a challenge issued by one is refused by another.
- The console and metrics tokens are static bearer tokens set by the owner. Production needs FOYU ID sign-in for the console.
- The key directories for UCP profiles and TAP agents are registered in process for the demo. Production fetches them over HTTPS with caching and pinning.
- Not tested against real partners: no live assistant, card network or Magister and Pay production traffic (test mode only).

---
Source: https://foyu.ai/docs/bridge/security/threat-model/
