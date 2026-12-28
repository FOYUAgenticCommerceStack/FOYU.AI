# Formal specs

Small [Quint](https://quint-lang.org) models of the safety rules the agent guard is built on. Each model is about a
hundred lines: it states the rule as an invariant, describes every step that could break it (retries, crashes,
a hostile model, a late tap), and Quint checks the invariant after every step of thousands of random runs.
CI runs them on every pull request (`.github/workflows/formal-specs.yml`).

A model checks the design. To tie the code to it, Quint also writes down random walks through each model
(`spec/quint/traces.mjs`), and `test/model-traces.test.ts` takes the same steps in the real code: after every step both
must agree. 60 walks are kept in `test/model-traces/` and run with the other tests; CI adds 200 fresh ones on every pull
request. `test/conformance.test.ts` proves the same rules against the real engine.

## What `guard.qnt` proves

| Rule | Invariant | Mirrors |
|---|---|---|
| Sandbox changes nothing (conformance rule 1) | `sandboxChangesNothing` | `src/engine/`, `src/agent/guard.ts` |
| Outside Sandbox the agent runs the version promotion reviewed, with a clean run on it (rule 2) | `promotedVersionOnly` | `src/engine/`, `src/agent/guard.ts` |
| The same slot never runs twice (rule 3) | `slotRunsOnce` | `src/engine/`, `src/agent/guard.ts` |
| An agent limit stops an action before Magister is called; Magister's answer is never widened (rule 4) | `limitsBeforeMagister`, `magisterNeverWidened` | `src/engine/`, `src/agent/guard.ts` |
| No money action without a policy decision id (rule 5) | `moneyNeedsDecisionId` | `src/engine/`, `src/agent/guard.ts` |
| In the Owner stage every change is the owner's yes, and a card acts at most once (rules 6, 11) | `ownerStageAsksEveryTime`, `cardActsOnce` | `src/engine/`, `src/agent/guard.ts` |

`allInvariants` is all of them together. The `...Test` runs are fixed scenarios that must pass.

## Run it

```bash
pnpm vitest run test/model-traces.test.ts #  the code against the walks kept here
pnpm model:walks                          # new walks, after a change to a model
make specs                                # or: spec/quint/check-specs.sh
SAMPLES=20000 STEPS=25 make specs         # a longer search
```

It needs Node 22 and fetches Quint 0.35.0 with npx. To see a model catch a bug, break a rule in a copy of
`guard.qnt` (for example, remove one condition from an action) and run `quint run --backend=typescript
<copy> --invariant=allInvariants`: it prints the steps that lead to the violation.

---
Source: https://foyu.ai/docs/trust/formal-model/
