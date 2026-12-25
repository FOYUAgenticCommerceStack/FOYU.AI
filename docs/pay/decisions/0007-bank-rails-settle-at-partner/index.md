# DR 0007: Bank rails (PayNow, ACH, SEPA) settle at the partner and are never held

Status: accepted, 25 Nov 2026.

## Decision
1. The rail comes from the shopper's saved method at the partner (`paymentMethods.methodFor`): `card`, `paynow`
   (SGD), `ach_debit` (USD) or `sepa_debit` (EUR). The wrong currency is refused.
2. **Strong customer authentication happens at the partner or the bank, never at FOYU.** PayNow: the shopper scans
   a QR in their own banking app, so a PayNow order is never placed while the shopper is away. ACH and SEPA: the
   shopper signs a debit mandate in the partner's sheet once; each payment names that mandate's id. A debit with no
   mandate id is refused. FOYU stores only the partner's mandate reference, never an account number (G2).
3. **Bank payments cannot be held.** The partner settles them on its own (Stripe `capture_method=automatic`).
   FOYU records them as authorised (settling) and books the capture and its fee only when the partner reports
   success. FOYU never captures or cancels a settling debit itself. A bounce (charge failed) voids the instruction
   and releases any Result Dividend; no fee is booked.
4. **Pay-on-Proof for bank rails is refund-based.** Shipment and delivery proofs are recorded. A non-delivery
   proof refunds the shopper once the payment has settled (before that it is refused and can be sent again).
5. Only the Stripe adapter offers bank rails for now. The Adyen adapter declines them with
   `rail_not_supported_by_this_adapter` before sending anything, so the router may try the next partner.

## Consequences
- Shoppers on bank rails are protected by refunds, not by holds. Copy must not promise "you are only charged
  when it ships" for bank rails (claim guard).
- ACH returns can arrive days later (up to 60 days for unauthorised debits under NACHA rules; VERIFY with the
  partner). Those come in as refunds or disputes from the partner and are booked by the existing rules.
- VERIFY with the partner: processing fees per rail (the quote uses the card processing assumption, relabelled).

---
Source: https://foyu.ai/docs/pay/decisions/0007-bank-rails-settle-at-partner/
