# FOYU Policy Language (FPL) v0.1

FPL is a small declarative format for what a shopper, a business or a store lets an agent do. A policy is a JSON
or YAML document, validated against a JSON Schema, and compiled to the deterministic guard Magister already runs.
No model reads it, writes it or decides with it (CLAUDE.md rule 2).

Code: `src/fpl.ts`. Proofs: `test/fpl.test.ts` (which also compiles the three examples in section 1). Schema: `FPL_SCHEMA` in `src/fpl.ts` (JSON Schema 2020-12,
`$id` `https://foyu.ai/schemas/fpl/0.1`).

**Status.** FPL v0.1 is a library with proofs. The service still calls the hand-written `evaluatePolicy`
(`src/policy.ts`) directly; FPL compiles *to* the same `Limit[]` and `MandateScope`, and its own rule evaluator
is proven equivalent (below). Switching the service to read FPL documents is a later, separate step.

## 1. Two kinds of document

### A mandate policy (shopper or business, and their agents)

```yaml
fpl: "0.1"
kind: mandate
id: alice-groceries
owner: did:foyu:shopper:alice
currency: SGD                 # every amount below is minor units of this currency
limits:
  perOrder: 15000             # ask above SGD 150.00
  autoApproveBelow: 5000      # allow only strictly below SGD 50.00; without it, every order asks
  budgets:                    # one per period; Singapore-time periods (src/periods.ts)
    - { period: week, max: 40000 }
  incomeShare: { ratio: 0.2, incomePerPeriod: 500000, period: month }
stores:
  allow: any_certified        # or a list of store ids
  exclude: [did:foyu:store:noisy]
categories:
  allow: [coffee, pantry]     # deny anything else
  ask: [pantry]               # always ask for these, whatever the amount (must be inside allow)
checks:
  authenticity: true          # deny on a failed check, ask when unverified
  promiseAtLeast: 0.9         # ask when the delivery promise lower bound is under 90%
  returnsDaysAtLeast: 14      # ask when the returns window is shorter
  notAlreadyOwned: true       # ask when the shopper already owns the item
negotiation: { maxRounds: 5 } # the loop brake: 1 to 5, never more
```

### A store policy (a merchant, and the store agent acting for it)

```yaml
fpl: "0.1"
kind: store
id: kopi-corner
owner: did:foyu:store:kopi-corner
currency: SGD
floors: { COF-PODS-50: 2200 }  # never agree a unit price below this
maxDiscountBps: 1000            # never agree more than 10% off the list price
negotiation: { maxRounds: 3 }
```

### A delegated (agent) policy

Any document may name the policy it narrows with `delegates`. It is compiled together with that policy, and
compilation fails unless it only narrows (section 4):

```yaml
fpl: "0.1"
kind: mandate
id: alice-groceries-agent
owner: did:foyu:shopper:alice
delegates: alice-groceries
currency: SGD
limits:
  perOrder: 8000
  autoApproveBelow: 3000
  budgets: [{ period: week, max: 20000 }]
  incomeShare: { ratio: 0.1, incomePerPeriod: 500000, period: month }
stores: { allow: any_certified, exclude: [did:foyu:store:noisy] }
categories: { allow: [coffee] }   # pantry dropped entirely, so its ask-first rule may go too
checks: { authenticity: true, promiseAtLeast: 0.95, returnsDaysAtLeast: 14, notAlreadyOwned: true }
negotiation: { maxRounds: 3 }
```

## 2. Schema rules (beyond types)

- Unknown fields are refused everywhere (`additionalProperties: false`).
- Amounts are whole minor units, 0 to 10^12. One currency per document.
- Lists (`stores.allow`, `stores.exclude`, `categories.*`) have at least one entry and no repeats. An empty list is
  refused because the engine reads a missing category scope as "everything".
`negotiation.maxRounds` is 1 to 5 (`FPL_MAX_ROUNDS`): the loop brake cannot be configured away.
- At most one budget per period; every `categories.ask` entry must also be in `categories.allow` when that is set.
- YAML aliases are refused (no alias expansion).

`parseFpl(text)` and `validateFpl(doc)` throw `FplCompileError` whose `problems` name the field, e.g.
`/negotiation/maxRounds must be <= 5`.

## 3. Semantics: what each field compiles to

| FPL | `Limit` / `MandateScope` (src/policy.ts) | Rule id in the trace | Effect |
|---|---|---|---|
| `limits.perOrder` | `per_order` | `limits.perOrder` | ask when total > perOrder |
| `limits.budgets[]` | `per_period` | `limits.budgets.<period>` | ask when spent in period + total > max |
| `limits.incomeShare` | `share_of_income` | `limits.incomeShare` | ask when spent + total > floor(income x ratio) |
| `limits.autoApproveBelow` | `auto_approve_below` | `limits.autoApproveBelow` | ask at or above it; ask always when absent |
| `stores.allow` | `scope.merchants` | `stores.allow` | deny a store outside the list, or uncertified |
| `stores.exclude` | `exclude` | `stores.exclude` | deny |
| `categories.allow` | `scope.categories` | `categories.allow` | deny a line outside |
| `categories.ask` | `ask_categories` | `categories.ask` | ask |
| `checks.*` | `require` | `checks.<name>` | ask (authenticity: deny when it failed) |
| `negotiation.maxRounds` | `NegotiationRules.maxRounds` | – | at most that many counter-offers |
| `floors.<sku>` (store) | `floorMinor` checked by `checkRules` | `floors.<sku>` | deny a price below |
| `maxDiscountBps` (store) | – (new) | `maxDiscountBps` | deny a deeper discount |

Fixed rules that hold whatever a policy says, also named in the trace: `system.kill_switch`,
`system.mandate_revoked`, `system.mandate_validity`, `system.no_lines`, `system.line_sum`,
`system.line_currency`, `system.line_amount`, `system.prescription` (deny); `system.price_rose`,
`system.substitution`, `system.new_merchant` (ask). A money limit in the policy's currency met by a proposal in
another currency denies.

Outcome: deny if any deny rule fired, else ask if any ask rule fired, else allow. `reasons` are the fired rules'
reasons for the winning effect, in rule order, without repeats.

## 4. Narrowing: a delegated policy may only narrow

`checkNarrowing(owner, delegated)` is a static check over the two documents. Every widening is an error naming the
field; `compileFpl(delegated, owner)` throws `FplCompileError` with all of them. A delegated policy narrows when:

| Field | Rule |
|---|---|
| `delegates`, `kind`, `currency` | name the owner's id; same kind; same currency |
| `limits.perOrder` | present and not higher, when the owner has one |
| `limits.autoApproveBelow` | absent (ask every time), or not higher than the owner's; never present when the owner has none |
| `limits.budgets` | a budget for each of the owner's periods, not higher |
| `limits.incomeShare` | same period, cap floor(income x ratio) not higher |
| money limits | at least one, when the owner has one (a money limit is what denies a proposal in another currency) |
| `stores.allow` | owner `any_certified`: also `any_certified`. Owner list: a sub-list |
| `stores.exclude` | every store the owner excludes |
| `categories.allow` | a subset, when the owner sets one |
| `categories.ask` | every owner ask category, unless the delegated policy no longer allows that category at all |
| `checks` | every owner check, each at least as strict |
| `negotiation.maxRounds` | not more |
| `floors` (store) | every owner floor, none lower |
| `maxDiscountBps` (store) | present and not higher, when the owner has one |

Example messages:

```
limits.perOrder: SGD 200.00 is wider than the owner's SGD 150.00
limits.budgets.week: no budget is wider than the owner's SGD 400.00 a week
stores.allow: the owner allows only certified stores; a list of stores would admit uncertified ones
floors.A: SGD 20.00 is below the owner's floor of SGD 22.00
```

## 5. Explanations come from the rule trace

`evaluateFpl(compiled, facts)` returns `{ outcome, reasons, trace }`, where `trace` lists every rule that fired with
its effect and reason. `explainFromTrace(decision)` builds the explanation from the trace alone, e.g.
`ask by rule limits.perOrder: over the per-order limit of SGD 10.00`. A model may rephrase it for a person; it can
neither add a rule nor change the outcome.

## 6. What is proven (test/fpl.test.ts)

| Claim | Test | Size |
|---|---|---|
| The compiled rule evaluator and the hand-written `evaluatePolicy`, run on the compiled `Limit[]`/scope, return the same outcome and the same reasons in the same order | "compiled rules and evaluatePolicy give the same outcome..." | 25,000 random policies x proposals per run (fast-check 4.10.3, pinned) |
| Every reason in a decision comes from a named rule in the trace | "every reason comes from a named rule..." | 2,000 runs |
| Each of 31 single edits is classified correctly: 13 narrowings compile, 18 widenings are compile errors | "each widening alone is a compile error..." | 5,000 runs |
| Soundness: whenever the narrowing check passes, the delegated policy's decision is at least as strict as the owner's (on the hand-written engine) | "soundness: when the check passes..." | 5,000 policy pairs x 10 proposals |
| Compiled store floors refuse exactly the deals the hand-written `checkRules` refuses | "the compiled floors refuse exactly..." | 5,000 random catalogues x deals |
| No compiled policy lets a negotiation run past 5 counter-offers | "no compiled policy lets a negotiation run past 5..." | 2,000 runs |

The soundness property found one real gap while this was written: dropping the delegated policy's last money limit
also dropped the currency check, so an owner's deny could become an ask. The check now refuses that, and a fixed
regression case keeps it refused.

## 7. Not in v0.1

Family mandates (`Mandate.family`, src/policy.ts) are not expressible in FPL v0.1; they keep their hand-written
checks. Merchant bundles, stock and delivery rules stay in the store's `StoreRules`. Signing a policy document is
done the same way as a mandate (`signBody`, src/authority.ts); FPL adds no new signature format.

---
Source: https://foyu.ai/docs/magister/policy-language/
