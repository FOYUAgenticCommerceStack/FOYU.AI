---
title: Foundry
description: Foundry finds work the agents cannot do yet, and designs, builds and tests a new agent for it. A person says yes at three gates.
---

# Foundry

Foundry looks for work the agents cannot do yet. It names the problem, argues against its own idea, and only then designs, builds and tests a new agent. A person decides at three gates, with a passkey.

Foundry is built and passed its first test. It is not switched on.

## From a problem to an agent { #steps }

| Step | Who does it | What comes out |
|---|---|---|
| 1. Read the records | Code | Totals: results, failures, searches without an answer, costs |
| 2. Name a problem | Finder | The problem, and the records that show it |
| 3. Argue against it | Challenger | The strongest reason not to act |
| 4. Think of answers | Inventor | Up to three, always with "do nothing" and "plain code" |
| 5. Write the contract | Designer | One job, its abilities, its limits and its owner |
| **Gate 1: Build it?** | **A person** | A yes over that exact card |
| 6. Seal the test | Judge | Ten hidden cases, before the agent exists |
| 7. Build | Builder | An agent made from abilities on the shared list |
| 8. Test | Judge | The agent against plain code, on the hidden cases |
| **Gate 2: Put it live?** | **A person** | At most 20 people, for four weeks |
| **Gate 3: Grow it?** | **A person** | Everyone, or the end |

No answer in 14 days means no. An agent that does not beat plain code is dropped.

## What keeps it in check { #limits }

- **It only makes agents.** [Trust](/docs/trust/) runs them, starts each one in Sandbox and can stop it at any time. The agents only suggest.
- **It never gives an agent** an order, a payment, a limit, an approval, a stop switch or a secret.
- **It cannot change its own rules:** the guard, [Magister](/docs/magister/)'s policy engine, [Pay](/docs/pay/)'s ledger, or its own budget, tests and approvals.
- **It never sees a person.** It reads totals. Lines that could point at somebody are removed before a model reads them.
- **It works to a budget:** at most US$20 a month on models, and US$3 on one proposal.

## The blind trial { #trial }

Foundry may not build until its current version passes a blind trial. It reads a set of records with eight known problems and two false ones, without knowing which is which. To pass, it must find at least six and reject both false ones. A new version sits the trial again.

| Version | Date | Known problems found | False ones rejected | Result |
|---|---|---|---|---|
| 0.1.0 | 23 December 2026 | 8 of 8 | 2 of 2 | Passed |
