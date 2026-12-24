# Formal specs

Small [Quint](https://quint-lang.org) models of the safety rules the agent guard is built on. Each model is about a
hundred lines: it states the rule as an invariant, describes every step that could break it (retries, crashes,
a hostile model, a late tap), and Quint checks the invariant after every step of thousands of random runs.
CI runs them on every pull request (`.github/workflows/formal-specs.yml`).

A model checks the design, not the code: it mirrors the files named below. `test/conformance.test.ts` proves the same rules against the real engine.

## What `guard.qnt` proves

| Rule | Invariant | Mirrors |
|---|---|---|
| Sandbox changes nothing (conformance rule 1) | `sandboxChangesNothing` | `src/engine.ts`, `src/agent/guard.ts` |
| Outside Sandbox the agent runs the version promotion reviewed, with a clean run on it (rule 2) | `promotedVersionOnly` | `src/engine.ts`, `src/agent/guard.ts` |
| The same slot never runs twice (rule 3) | `slotRunsOnce` | `src/engine.ts`, `src/agent/guard.ts` |
| An agent limit stops an action before Magister is called; Magister's answer is never widened (rule 4) | `limitsBeforeMagister`, `magisterNeverWidened` | `src/engine.ts`, `src/agent/guard.ts` |
| No money action without a policy decision id (rule 5) | `moneyNeedsDecisionId` | `src/engine.ts`, `src/agent/guard.ts` |
| In the Owner stage every change is the owner's yes, and a card acts at most once (rules 6, 11) | `ownerStageAsksEveryTime`, `cardActsOnce` | `src/engine.ts`, `src/agent/guard.ts` |

`allInvariants` is all of them together. The `...Test` runs are fixed scenarios that must pass.

## Run it

```bash
make specs                               # or: spec/quint/check-specs.sh
SAMPLES=20000 STEPS=25 make specs        # a longer search
```

It needs Node 22 and fetches Quint 0.35.0 with npx. To see a model catch a bug, break a rule in a copy of
`guard.qnt` (for example, remove one condition from an action) and run `quint run --backend=typescript
<copy> --invariant=allInvariants`: it prints the steps that lead to the violation.

---
Source: https://foyu.ai/docs/trust/formal-model/
