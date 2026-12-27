# ADR 0002: Idempotency keys on every write; one instruction and one partner charge per key

- Status: Accepted
- Date: 1 Dec 2026
- Related: CLAUDE.md rule 6, `docs/api.md`

## Context
Agents, apps and networks retry. A payment kernel that turns a retry into a second charge loses money and trust.
Partner webhooks also arrive more than once and out of order. FOYU Pay must give the same answer to the same
request, and must never ask the partner to charge twice, across restarts and across several API instances.

## Decision
1. **Every POST needs an `Idempotency-Key`** (except partner webhooks, which are authenticated by the partner's
   signature and de-duplicated by event id). The router stores the request hash and the response for 24 hours:
   the same key and body replays the stored answer (`idempotent-replayed: true`), the same key with a different body
   is 422, and a repeat while the first is still running is 409 with `retry-after`. A 5xx forgets the key, so a
   retry runs again. Keys are namespaced per tenant.
2. **The instruction is claimed by its key in the database.** The instruction id is derived from the key
   (`stableId("pi", key)`), and `claim` inserts with `on conflict do nothing`; a second instance that loses the
   claim reads the first one's record instead of creating its own.
3. **Every partner call carries a derived key** (`<key>`, `<key>:capture`, `<key>:void`, `<key>:refund:n`,
   `<key>:reauth:n`), so the partner itself de-duplicates a call FOYU repeats.
4. **Unknown outcomes are retried, never failed over.** A timeout or 5xx from the partner leaves the instruction
   `pending`; the client retries with the same key and the same partner. Failover to the next partner happens only
   on a definite refusal (connection refused, 429, 401/403).
5. **Single-use evidence.** The cart mandate nonce and the policy decision id are each claimed once
   (`claimNonce`), so a new key cannot reuse an approval; a recurring renewal's nonce is `recurring:<id>:<n>`.
6. **Partner events apply exactly once** per event id, with the de-duplication record kept in the store.

## Consequences
- Clients can retry any write safely; the documented contract is "retry with the same key".
- Storage grows with keys and nonces; the 24-hour window bounds the HTTP replay table.
- A request that crashes mid-way is held as in flight for up to 120 s before a retry may run.

## Where it lives
`src/api/idempotency.ts`, `src/api/postgres-api.ts` (the Postgres store for it), `src/api/router.ts` (the key check
and replay), `src/kernel/instructions.ts` (`instruct`, derived partner keys, nonce claims), `src/store.ts` and `src/postgres.ts`
(`claim`, `claimNonce`), `src/routing.ts` (`FailoverPartner`), `src/webhooks.ts` (`PartnerEventProcessor`).

## How it is tested
`test/api.integration.test.ts`: every POST in the spec demands `Idempotency-Key`; "partner webhooks in: Stripe
  signature checked, duplicates applied once"; "fails over to Adyen when Stripe refuses connections, with no
  duplicate charge".
`test/v03.test.ts` "A2: a second instance seeing an in-flight claim answers pending, not a second charge";
  "unavailable partner: pending; retry with the same key authorises"; "survives a restart: keys, nonces, ledger and
  webhook de-duplication are all remembered".
`test/v02.test.ts` "a cart mandate cannot be replayed under a new idempotency key"; "a full day of duplicate
  webhooks produces no double booking".
`test/m10.concurrency.test.ts` "a decision token cannot fund a second order, even with a new cart mandate and a
  new key; a retry with the same key still works".
`test/m9.hardening.test.ts` chaos: partners refuse, black-hole and slow down mid-run, with client retries; zero
  duplicate charges.
`test/s1.recurring.test.ts` "pays each renewal once, whatever the idempotency key".

---
Source: https://foyu.ai/docs/pay/adr/0002-idempotency-and-exactly-once/
