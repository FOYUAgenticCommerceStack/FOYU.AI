# DR 0002: Pay-on-Proof, re-authorisation and pools

Status: accepted, 25 Nov 2026.

## Context
Before this decision a merchant could capture any authorised charge with one API call. That means the shopper pays on the
merchant's word. FOYU's promise is the opposite: the money moves when the goods move, and FOYU can show why.

## Decision
1. **Every charge with an order id and a cart hash is held for shipment** as soon as it is authorised
   (`hold.releaseOn = "shipment"`). `POST /pay/v1/charges/{id}/capture` on such a charge answers 409.
   Voiding stays open to the merchant, because a void only gives the shopper's money back.
2. **Only a signed DeliveryProof moves held money** (`POST /pay/v1/proofs`). `ProofVerifier` accepts a proof only if:
   - it is signed by FOYU Promise (`did:foyu:promise`) or FOYU Magister's saga (`did:foyu:magister`), and the
     `issuer` field names that same signer. A merchant-signed proof is refused even when its signature is valid;
   - the Ed25519 signature verifies against FOYU ID's published keys;
   - it names the same order id and cart hash as the charge;
   - it is no more than 7 days old and not dated in the future (5 s clock skew allowed);
   - its id was never used before. Ids are recorded in the kernel store, so every instance sees them.
3. **What each outcome does:**

   | Outcome | Charge authorised | Charge captured |
   |---|---|---|
   | `shipped` | capture | nothing (already done) |
   | `delivered` | capture | recorded |
   | `not_delivered` | void | full refund |
   | `partially_delivered` | capture, then refund the undelivered part | refund the undelivered part |

   The answer's `action` says what moved: `captured` whenever this proof captured the charge (a `delivered`
   proof on an authorised charge included), `recorded` when nothing moved.

   Each money step has its own idempotency key (`proof:<id>`). A retry after a crash finishes the step and
   never doubles it. Every applied proof is kept on the charge and written to the event log with its hash.
4. **Re-authorisation is merchant-initiated.** It runs on the shopper's saved method at the partner
   (`off_session`), under the same mandate and for the same amount, never more. The new authorisation is made
   first and the old one is voided after, so the order is never left with no funds secured. It is refused when
   the mandate is revoked or expired, or when there is no saved method. In that case the shopper is asked to
   approve again. The held-funds worker tries it automatically 24 h before the authorisation runs out.
5. **Authorisation validity is configuration** (`src/auth-validity.ts`), set per network, MCC and initiator
   (customer- or merchant-initiated). The default values are **working assumptions marked VERIFY**. Counsel and
   the partner must confirm every row before any live switch.
6. **Pools.** A pool is a group buy. Shoppers join with an *authorised* charge, and the hold becomes
   `pool_fill`. When the target is reached, every member is captured. When the pool expires unfilled, every
   member is voided. A pool whose window is longer than an authorisation's life is refused at creation, and a
   charge whose authorisation would run out before the pool closes cannot join. Members whose capture or void
   failed are retried by the next sweep. FOYU never holds pooled money: each member's money stays on their own
   card authorisation at the partner.

## Consequences
- A merchant can no longer take money for goods that were never shipped. The merchant console shows
  "Held until FOYU Promise proves shipment" in place of a Capture button.
- On a local stack, FOYU Promise and Magister are stood in for by the local trust simulator (`POST /sim/v1/proofs`),
  which also signs as a merchant, to demonstrate the refusal.
- Open: the real authorisation validity per network and MCC (partner and counsel); whether a partial
  delivery should also be allowed to *reduce* the capture amount (partial capture) instead of capture-then-refund
  (VERIFY with Stripe and Adyen: partial capture avoids a refund fee but some networks treat it differently).

---
Source: https://foyu.ai/docs/pay/decisions/0002-pay-on-proof/
