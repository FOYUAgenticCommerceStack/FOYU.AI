# ADR 0006: Every completed order has a receipt signed with Ed25519 that anyone can check with public keys only

- Status: Accepted
- Date: 2 Dec 2026
- Related: ADR 0001 (hash-chained ledger), ADR 0002 (idempotency), `src/keys/signer.ts` (key ring),
  `src/receipts.ts` (the pre-authorisation receipt and daily Merkle roots), `src/signed-receipt.ts`,
  `src/receipt-verify.ts`, `src/tools/receipt-verify.ts`

## Context
FOYU's trust claim (dimension 6) is that a shopper, a merchant or a dispute reviewer can check what an agent did on
an order without trusting FOYU's word: what was asked, what was decided, what was charged and refunded. Before
this decision, FOYU Pay wrote a receipt before authorisation (fee lines, mandate and decision ids) and signed a daily Merkle
root of those receipts, but nothing signed the order's outcome (capture, refunds, returns) or tied it to the ledger,
and there was no tool to check one offline.

## Decision
1. **One signed receipt per completed order** (`captured`, `partially_refunded`, `refunded`, `returned`, `voided`),
   served at `GET /pay/v1/receipts/{id}/signed`. An order still in flight gets 409.
2. **Content** (`foyu-pay-receipt/1`): `asked` (intent and cart mandate, proposal, shopper, agent, order id, cart
   hash), `decided` (policy decision id, outcome and time, merchant, total, every fee line, reasons, and the sha256
   of the pre-authorisation receipt that the partner charge already carries as metadata), `charged` (status,
   partner, charge id, captured amount), `refunded` (every refund, return and exchange, and the total), `dispute`,
   and `ledger` (seq, id, event and hash of every ledger entry booked for the order).
3. **Signature**: Ed25519 (`alg: "EdDSA"`) over the canonical JSON of the body (keys sorted at every level, no
   whitespace, `src/hash.ts`), base64url. The signature names its `kid`; the key is the key ring's active key
   (dev key locally, the key service in a deployment), published with its validity at `GET /pay/v1/keys`.
4. **Times**: `asOf` is the time of the order state described; `issuedAt` is the signing time, and must fall inside
   the key's validity. An old order is re-signed by today's key, never back-dated into a retired one.
5. **Verification needs public keys only.** `src/receipt-verify.ts` (and `pnpm receipt:verify <file> --keys
   <keys.json> [--ledger <export.json>]`) checks, in order: shape and format; kid known and Ed25519; key not expired
   now, receipt signed inside the key's validity and not in the future; the signature; the sums (fee lines = total,
   refunds and returns = refunded, refunded <= captured, ledger entries in order); and, with a ledger export, that the
   export's chain is intact and contains every listed entry with the same seq, id, event and hash. Exit 0 valid, 1
   invalid, 2 bad input.

## Consequences
- Changing any single field of a receipt fails verification (tested on every leaf field).
- A rotated-out key keeps verifying its receipts until its `notAfter` (8 years by default in `KeyRing.rotate`);
  after that they fail as "key expired" and must be re-signed by a current key. This is deliberate: a verifier never
  trusts a key past its published life.
- The receipt carries ids and amounts, never card data (G2) and never a partner token.
- Signing happens on read, so the receipt always reflects the latest state; the same state signed at the same time
  gives the same bytes (Ed25519 is deterministic). Receipts are not stored, so there is nothing to keep in sync.
- Not covered: the verifier cannot prove the ledger export it is given is the complete ledger (dropping entries from
  the end is caught by the signed daily anchors, `src/anchor.ts`, not here), and it does not re-verify the mandate
  and decision-token signatures (those live in FOYU ID and Magister; the receipt names their ids).

## Where it lives
`src/signed-receipt.ts` (`receiptBody`, `signReceipt`), `src/receipt-verify.ts` (`verifySignedReceipt`),
`src/tools/receipt-verify.ts` (CLI), `src/api/handlers/charges.ts` (`getSignedReceipt`), `src/keys/signer.ts` (key ring).

## How it is tested
`test/wc.receipts.test.ts`: content and verification with the ledger; determinism; every single-field tampering
refused (57 fields on the sample order); unknown, expired, impostor, back-dated and future keys or times refused;
signed-but-inconsistent receipts and mismatched ledger exports refused; returns and exchanges covered; the CLI's exit
codes; and the HTTP route in strict mode against `GET /pay/v1/keys` and `GET /pay/v1/ledger`.

---
Source: https://foyu.ai/docs/pay/adr/0006-verifiable-order-receipts/
