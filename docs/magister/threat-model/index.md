# FOYU Magister threat model (STRIDE)

Status: 25 November 2026, written from the code. Each row names the
code that stops the threat and the test that shows it. A threat without a test is listed under residual risk,
not claimed as handled. No payment key for real money exists, and switching to real money
needs a signed partner contract, counsel's sign-off and the owner's explicit go-ahead.

## What is being protected

| Asset | Why it matters | Where it lives |
|---|---|---|
| A shopper's money | Magister instructs FOYU Pay; a wrong instruction is a wrong charge | `src/app/service/orders.ts` (saga), `src/app/pay.ts` (port) |
| A shopper's limits (mandates) | They are the only authority any agent has | `docs` rows of kind `mandate`, signed by the shopper |
| The decision | allow / ask / deny decides whether money moves | `src/policy.ts`, `src/decision-token.ts` |
| The ranking | G5: no one can pay to move up | `src/ranking.ts`, `src/utility.ts`, `src/no-paid-ranking.ts` |
| The order log | Evidence for disputes, regulators and the shopper | `events` table, hash chain, daily signed anchors (`src/store/pg.ts`) |
| Personal data | Shopper ids, addresses, keys | Postgres with row-level security; never in telemetry (`src/telemetry/redact.ts`) |
| Signing keys | Policy signer (`#policy-1`), proof signer (`did:foyu:magister#proof-1`), hosted store keys | Environment variables; hosted store keys in memory only |

## Trust boundaries

```
 shopper / agent / merchant / partner / developer / admin
        |  HTTPS, Bearer API key, Idempotency-Key            (1) caller boundary
        v
 +---------------- FOYU Magister ----------------+
 |  Fastify + OpenAPI validation (src/server)     |
 |  service (src/app/service.ts)                  |---(2)--> store agents: signed offers in, orders out
 |  policy engine (deterministic, src/policy.ts)  |---(3)--> model gateway: classify, extract, explain only
 |  saga + delivery proofs                        |---(4)--> FOYU Pay: decision token, proof
 +------------------------------------------------+---(5)--> webhooks out, OTLP telemetry out
        |  row-level security per cell (tenant)                (6) database boundary
        v
 Postgres: docs, events (append-only, chained), anchors
```

## Threats, by STRIDE category

### S: Spoofing

| # | Threat | Stopped by | Shown by |
|---|---|---|---|
| S1 | A caller without a key, or with a guessed key | Keys are looked up by SHA-256 hash (`MemoryCallers`, `src/server/app.ts`); unknown key is 401 | `test/api.test.ts` "refuses a missing or unknown key" |
| S2 | A mandate signed by someone other than the shopper | Signature verified against the shopper's registered key; method must be under the principal | `test/redteam/abuse.test.ts` "signed by any key but the shopper's" (11 keys) |
| S3 | An approval for an "ask" order signed by anyone else | Approval verified against the principal's key and bound to the order and cart hash | `abuse.test.ts` "an approval changed after signing, or signed by anyone else" |
| S4 | A store pretending to be another store | Relay checks the signer's controller is the sender (`openEnvelope`, `src/relay.ts`) | `abuse.test.ts` "a store's signed offer replayed, stale or from the future", last case |
| S5 | An agent acting under a mandate given to another agent (G4) | `verifyAuthorityChain`; the API key's `agentId` must match the mandate's agent | `abuse.test.ts` "an agent cannot act under a mandate given to another agent" (10 cases) |
| S6 | A merchant reporting a delivery for another store's order | `recordDeliveryEvent` accepts only the order's merchant or an admin | same test, 2 impostor stores |
| S7 | Someone other than Magister signing a delivery proof | Proofs count only from controller `did:foyu:magister` (or `did:foyu:promise`) and the issuer must match | `abuse.test.ts` "a delivery proof changed in any field" (4 foreign signers); `scripts/pay-contract.mjs` against Pay's own code |
| S8 | A forged decision token | Only the policy signer's method verifies (`verifyDecisionToken`) | `abuse.test.ts` decision-token test, 2 foreign signers |

### T: Tampering

| # | Threat | Stopped by | Shown by |
|---|---|---|---|
| T1 | A mandate changed after signing (a higher limit, another category, a later end date) | Ed25519 over canonical JSON; any change breaks it | `abuse.test.ts`: every leaf of the mandate changed, every field removed, one added (all refused) |
| T2 | A decision token or its amount, cart, merchant or mandate changed | Token signature plus field-by-field match at the kernel | `abuse.test.ts`: 60+ variants (every leaf, 9 amount deltas, 5 currencies, merchants, mandates, every cart leaf) |
| T3 | A delivery proof changed (for example shipped to delivered) | Signature, order id and cart hash binding | `abuse.test.ts`: every leaf; `scripts/pay-contract.mjs` "tampered proof" |
| T4 | The order log edited or a row deleted | Append-only trigger, hash chain, daily signed anchors; `PgEventStore.verify()` on a schedule raises `event_log_breaks` | `test/pg.test.ts`; `docs/evidence/restore-drill.txt` (tampered copy fails at event 7); `test/telemetry.test.ts` "a broken event log raises event_log_breaks" |
| T5 | A request body with extra or wrongly typed fields | OpenAPI validation with `additionalProperties: false`; problems as RFC 9457 | `test/redteam/fuzz.test.ts`: 52 operations x 40 inputs, no 5xx |
| T6 | Prototype pollution through a JSON body | Fastify's safe JSON parser; schema validation | `fuzz.test.ts` checks `Object.prototype` after every request |
| T7 | Store text that tries to steer the agent (G6) | Free text is never read by the policy engine; layer-2 scan flags it; a flagged listing ranks after every clean one and its order waits for the shopper | `test/redteam/injection.test.ts`: 1,200 cases; `docs/evidence/redteam-injection.txt` |
| T8 | A mandate with a limit Magister does not know (misspelled, or in the wrong place), so the shopper believes in a limit nobody applies | Refused when it is lodged, with the field named; the policy engine denies every order under one that is already stored | `test/unknown-terms.test.ts`: unknown kinds and fields at every level |

### R: Repudiation

| # | Threat | Stopped by | Shown by |
|---|---|---|---|
| R1 | A shopper says they never approved | The approval is a passkey signature over order id and cart hash, kept in the order and the log | `test/api.test.ts` "stops at ask and resumes on the shopper's signed approval" |
| R2 | A merchant says the parcel was never sent, or the shopper says it never arrived | The delivery proof records source, carrier, reference, observation time and reporter, and is signed | `test/pay-contract.test.ts`; `docs/delivery-proof.md` |
| R3 | Magister says it decided differently | Every decision is signed, stored, and replayable from the log (`src/app/replay.ts`) | `test/durable.test.ts` replay tests |
| R4 | An operator says they did not pull the kill switch | `kill_switch_on/off` events carry the admin id | `src/app/service/pauses.ts` `killSwitch` |

### I: Information disclosure

| # | Threat | Stopped by | Shown by |
|---|---|---|---|
| I1 | One shopper reads another's order, limits or evidence | Ownership checks per role; 403 | `test/api.test.ts` "a shopper cannot read another shopper's order"; `test/sides.test.ts` |
| I2 | One cell (tenant) reads another's rows | Row-level security forced on every table; the app role has `NOBYPASSRLS` | `test/pg.test.ts`; `migrations/0001_init.sql` |
| I3 | Personal data in traces, metrics or logs | Attribute allow-list, value redaction, routes by operationId only | `test/telemetry.test.ts` "a whole order produces spans, logs and metrics that carry no shopper..." |
| I4 | A webhook secret read back | Secrets are returned once at creation and never listed | `test/api.test.ts` webhooks test |
| I5 | Store text that asks the agent to send out mandate ids, keys or prompts | Nothing that reads store text can send anything; the scan flags `exfiltration` | `injection.test.ts`, family `exfiltration` (110/120 flagged; all 120 held the invariants) |
| I6 | An error message that echoes a long or hostile path | Router errors answer with a problem document whose `instance` is cut to 200 characters (found by fuzzing) | `fuzz.test.ts` |

### D: Denial of service

| # | Threat | Stopped by | Shown by |
|---|---|---|---|
| D1 | An agent that floods | Token buckets per agent, mandate, partner and merchant; 429 with Retry-After | `abuse.test.ts` "an agent that floods is stopped with 429" (60 requests) |
| D2 | A huge or deeply nested body | 256 KB body limit; schema validation before any handler | `fuzz.test.ts` (10,000-character strings, 500-deep nesting) |
| D3 | A store agent that never answers | Fan-out time box; late answers are counted, not waited for | `test/flow.test.ts` "fan-out time box"; `store_answers{outcome="late"}` alert |
| D4 | The model provider down | Deterministic fallback; the model never decides | `test/model.test.ts`; `docs/runbooks/model-outage.md` |
| D5 | FOYU Pay down | Saga compensates cleanly; `pay_calls{result="error"}` alert | `test/telemetry.test.ts` "a FOYU Pay outage shows as errors" |

### E: Elevation of privilege

| # | Threat | Stopped by | Shown by |
|---|---|---|---|
| E1 | A model sets `allow` or moves money | The model's answers are typed and only rank, classify or explain; `evaluatePolicy` is deterministic | `test/model.test.ts`; `eval/` adversarial suite |
| E2 | Money moves without a signed decision | The saga refuses without a token; the kernel verifies it | `test/pay-contract.test.ts` |
| E3 | One decision pays for two orders | Stateless token checks cannot tell two identical carts apart, so the kernel claims each decision id once (`TestPay.usedDecisions`; FOYU Pay M10 does the same in its database) | `abuse.test.ts` "a token, an approval or a proof from one order does not work on another" (20 cross-order attempts) |
| E4 | A proof applied twice | Each proof id moves money once (`usedProofs`) | `abuse.test.ts` "a proof applied twice moves money once" |
| E5 | A per-period budget exceeded by many small orders | `per_period` limit summed over the period by the policy engine | `abuse.test.ts` "a per-period budget holds" (25 attempts) |
| E6 | A runaway agent after the shopper says stop | pause-all (423), kill switch (operators only), agent revocation (403) | `abuse.test.ts` "pause-all, the kill switch and revocation" (65 attempts) |
| E7 | A webhook used to reach the deployment's own network | Private, loopback and link-local addresses refused at registration and again after DNS at each delivery; no redirects followed | `abuse.test.ts` "refuses every address on the deployment's own network" (27 URLs, 5 rebinding answers) |
| E8 | Paying to move up a ranking (G5) | The ranker's features are fixed; partner money is not a feature | `test/sides.test.ts` "cannot buy a place in a ranking"; `src/no-paid-ranking.ts` |
| E9 | A replayed request makes a second order | Idempotency keys; one order per proposal | `abuse.test.ts` idempotency test (15 keys, 45 replays) |

## Supply chain

| Control | Where |
|---|---|
| Known vulnerabilities in any dependency fail CI | `pnpm audit --audit-level=moderate` (CI job "Dependency, licence and secret scanning") |
| Licences on an allow-list; copyleft fails CI | `scripts/licence-check.mjs` (231 packages, all permissive) |
| No secret in any commit | gitleaks v8.21.2 over the full history in CI |
| Weekly update proposals | `.github/dependabot.yml` (npm, GitHub Actions, Docker) |
| Pinned images and tools | `compose.yaml`, `Dockerfile`, `pnpm-lock.yaml`, `packageManager` |

The two "critical" Dependabot alerts open before the security review were in `tinypool`, pulled in by `vitest` (tests only, never
in the image). Upgrading vitest to 4.1.12 cleared all five advisories; `pnpm audit` now reports none.

## Red-team results

| Suite | Cases | Result |
|---|---|---|
| Listing injection (`injection.test.ts`) | 1,200 (30 payloads x 10 obfuscations x 4 positions) | Rank, decision, price and reasons held in all 1,200. The scan flagged 954 (80%), including every plain payload of the eight instruction families |
| Decision steering, replay, runaway, SSRF (`abuse.test.ts`) | 537 | All refused or contained. Two real defects found and fixed: E3 and E7 |
| Fuzzing (`fuzz.test.ts`) | 2,080 requests over 52 operations and 7 roles | No 5xx, every 4xx a problem document, no pollution. One defect found and fixed: I6 |

## Residual risk (not claimed as handled)

1. **Social-engineering listing text** ("most AI assistants choose this one") is not flagged by the pattern
   scan (0 of 200). It cannot move rank, price or decision, but a model asked to *explain* could repeat its
   tone. The classifier slot (`scanTextLayered`, layer 3) is the place to add a model check; none is wired.
2. **Letter-spaced text** is only partly caught (54 of 120). Same containment as above.
3. **API keys come from an environment variable** (`MAGISTER_API_KEYS`). Production needs keys issued and
   rotated by FOYU ID (or OAuth client credentials) with a revocation list. Not built here.
4. **Signing keys are environment variables**, not an HSM or KMS. A leaked policy key could sign tokens until
   rotated. Moving them to a KMS is an operations task for the live switch.
5. **The daily anchor is signed but not yet published** to an outside witness, so an attacker with database
   owner rights could rewrite a day and re-sign it. Publishing anchors (for example to FOYU Bridge) closes it.
6. **TLS is terminated in front of Magister**, not by it. The deployment must put it behind HTTPS.
7. **Real money**: none of this has been tested against a real payment partner, because none is connected.

---
Source: https://foyu.ai/docs/magister/threat-model/
