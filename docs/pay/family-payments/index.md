# Family payments (child allowance, senior care)

A family mandate is an IntentMandate with a `family` block (`@foyu/schemas`, 26 Nov 2026; FOYU Magister PR #20, PoC #40). The payer signs a smaller mandate for one family member inside their own mandate:
`allowance` is a parent's agent for a child;
`care` is a family agent for a senior that restocks.

**The payer pays. The member never adds a payment method.**

## Who checks what
| Check | Where |
|---|---|
| Categories a child's allowance can never buy, age-restricted items, category budgets per week or month, the care restock list | FOYU Magister's policy engine, on the cart lines (Pay never sees lines; it sees the signed cart hash) |
| The family mandate and its cart are signed, not revoked, active, and the amount, merchant and cart match | Pay, as for every order |
| The payer's own mandate: found, signed by the payer, not revoked, active, not paused (kill switch); the family mandate was set up by the payer and names this payer's mandate; a family mandate cannot pay for another one | Pay (`checkFamilyMandate` in `src/mandates.ts`, called from the kernel's checks) |
| The payer's per-order cap, allowed merchants and exclusions apply to the family order | Pay and Magister |
| The card or bank debit that pays is the one saved for the payer's mandate | Pay (`paymentMethods.*For(payerMandate)`) |

Every partner charge carries `mandate_id` (the family mandate), `foyu_payer_mandate` and `foyu_family_kind`. That lets the payer's statement and Magister's per-member spend be read from the partner and the ledger. Refunds go back to the payer's card, like any refund.

No new API field: Pay looks up both mandates by id, as it already does for every order (`mandateCheck.intent`). `src/contracts.ts` is unchanged.

---
Source: https://foyu.ai/docs/pay/family-payments/
