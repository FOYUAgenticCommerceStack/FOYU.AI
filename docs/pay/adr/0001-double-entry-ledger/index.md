# ADR 0001: Double-entry ledger in integer minor units, append-only and hash-chained

- Status: Accepted
- Date: 1 Dec 2026
- Related: DR 0008 (ledger at scale), `docs/posting-rules.md`, `docs/runbooks/ledger.md`

## Context
FOYU Pay keeps the books for FOYU's own fee. It must be possible to prove, at any
time and to an outsider, that every posting balanced, that nothing was edited after the fact, and that no client
money ever appears in FOYU's books (G1). Floating-point money and mutable rows would make all three unprovable.

## Decision
1. **Double entry.** Every entry is a list of lines on the chart of accounts in `ACCOUNTS`. `Ledger.post` refuses an
   entry whose debits and credits differ (`entry does not balance`).
2. **Integers in minor units.** Every line amount must be a non-negative safe integer (`amounts must be
   non-negative integers`). 15900 means SGD 159.00. Decimal partner amounts are converted exactly at the edge
   (`src/providers/money.ts`, the AP2 adapter in `src/mandates.ts`), never rounded silently.
3. **No client-money account.** The chart has no account for merchants' or shoppers' funds. The order value is
   recorded only in the off-balance memo account 9000.
4. **Append-only.** Corrections are reversing entries (`reverses`). In Postgres, triggers on `ledger_entries` and
   `ledger_keys` raise on UPDATE or DELETE (the trigger on the partitioned `ledger_entries` table covers its monthly
   partitions).
5. **Hash chain.** Each entry carries `prevHash` and `hash` (SHA-256 over its canonical content and `prevHash`,
   genesis is 64 zeros). `verifyChain` finds the first broken entry, and the ledger refuses to load a broken chain.
   `Ledger.freeze` marks an account frozen (for example on a reconciliation break); `post` then refuses lines on it.
6. **Daily signed anchors.** Each closed day's Merkle root is signed (Ed25519) and chained to the previous anchor;
   the public keys are at `GET /pay/v1/keys`.
7. **One writer at a time.** An in-process lock plus a Postgres advisory lock (`LEDGER_LOCK`) serialise ledger
   commits, so two requests cannot interleave entries (found by the load test).

## Consequences
- Any copy of the ledger can be checked offline: chain, balance per currency, anchors. The restore check
  (`src/tools/restore-check.ts`) does exactly that on a restored backup.
- Fixing a mistake costs a reversing entry; history is never rewritten.
- The single writer caps ledger throughput. The load run recorded its numbers in
  `docs/evidence/load-2026-11-25.json`.
- Rounding is a business rule, not an accident: refunds reverse the fee pro rata, rounded once, as the partner
  rounds (`src/posting-model.ts`).

## Where it lives
`src/ledger.ts` (accounts, `post`, `verifyChain`, `trialBalance`, posting `rules`), `src/posting-model.ts`,
`src/postgres.ts` (append-only triggers, partitions, advisory lock), `src/anchor.ts`, `src/receipts.ts` (Merkle),
`src/hash.ts` (canonical JSON and SHA-256).

## How it is tested
`test/pay.test.ts` "rejects unbalanced entries and is idempotent".
`test/v02.test.ts` "detects tampering through the hash chain and blocks writes to a frozen account";
  "trial balance is zero and 1100 is predicted exactly after many random event sequences".
`test/v03.test.ts` "the ledger table is append-only"; "two instances writing to one database keep one unbroken
  ledger chain".
`test/custody.property.test.ts` "the chart of accounts has no client-money account"; "every sequence balances to
  zero and FOYU's books only ever hold FOYU's own fee" (1,000,000 sequences in CI).
`test/m8.ledger.test.ts` partitions, append-only, "anchors each closed day once, chained and signed; tampering is
  detected".
`test/m10.concurrency.test.ts` reproduces the lost-entry race the single writer fixed.
`test/w1.restore-check.test.ts` the restore check passes a true copy and fails a different or empty one.

---
Source: https://foyu.ai/docs/pay/adr/0001-double-entry-ledger/
