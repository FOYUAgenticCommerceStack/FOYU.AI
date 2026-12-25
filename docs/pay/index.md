# Pay

**The fintech kernel.** When FOYU Magister's policy engine allows an order, FOYU Pay checks the shopper's signed
mandates and Magister's signed decision, tells the licensed payments partner what to do, and records the result in
a double-entry, append-only ledger. The money moves only at the partner, from the shopper to the merchant's own
account. Pay never holds funds and never sees a card number.

## Why Pay

Agents will spend money for people. The rails they use must make it impossible to spend without permission, and
easy to prove what happened.

- **No decision, no instruction.** Every charge needs a signed cart mandate, a signed intent mandate and Magister's
  signed decision token: 60 seconds old at most, bound to the mandate, merchant, amount and cart hash. One decision
  pays for one charge.
- **Zero custody.** Charges are direct charges on the merchant's connected account, with FOYU's fee as an
  application fee. Every adapter refuses transfers and payouts that would route money through FOYU, and CI runs a
  1,000,000-sequence property test that checks it.
- **Pay-on-Proof.** A held charge is captured only on a delivery proof signed by FOYU Magister or FOYU Promise and
  bound to that order and cart. A merchant's own report is not enough.
- **Books you can check.** Amounts are integers in minor units, every posting balances to zero, and the ledger is
  hash-chained with a signed daily Merkle anchor. Each completed order has a signed receipt that anyone can verify
  with Pay's public keys.

## How it fits in the stack

```mermaid
flowchart LR
  subgraph In["Who asks"]
    A["Shopper app"]
    B["Outside assistants<br/>via FOYU Bridge"]
  end
  M["FOYU Magister<br/>policy engine"]
  subgraph P["FOYU Pay"]
    G{"Checks the mandates<br/>and the signed decision"} --> F["Fee quote<br/>shown first"] --> I["Instruction to<br/>the partner"]
  end
  A & B --> M
  M -- "allow + signed decision token" --> G
  I --> X["Licensed partner<br/>Stripe, Adyen, others"]
  X -- "money goes to the<br/>merchant's own account" --> S["Merchant"]
  P -. "every step" .-> L[("Ledger<br/>hash chain, daily anchor")]
```

## Common tasks

-   **[Accept a payment](https://foyu.ai/docs/pay/guides/accept-a-payment/)**

    Preview the fees, send the charge with its signed evidence, capture when the goods ship.

-   **[Refunds, returns and exchanges](https://foyu.ai/docs/pay/guides/refunds-and-returns/)**

    Give money back through the same partner and mandate that paid.

-   **[Listen for events with webhooks](https://foyu.ai/docs/pay/guides/webhooks/)**

    Register an endpoint and check every delivery's signature.

-   **[Verify a receipt](https://foyu.ai/docs/pay/guides/verify-a-receipt/)**

    Check a signed receipt and its ledger entries with Pay's public keys alone.

More: [Handle disputes](https://foyu.ai/docs/pay/guides/disputes/) · [Retries and errors](https://foyu.ai/docs/pay/guides/retries-and-errors/)

## Quickstart

The FOYU Pay repository is open by invitation:
[join the waiting list](https://foyu.ai/business/developers/register-interest) and we email you when it is your
turn. The tools at
[MCP servers](https://foyu.ai/docs/mcp/) and the [Platform API](https://foyu.ai/docs/api/) need no repository.

With access, you need Node 22, pnpm 10 and Docker:

```bash
git clone https://github.com/FOYUAgenticCommerceStack/foyu-pay.git
cd foyu-pay
cp .env.example .env          # local simulators, so no keys are needed
pnpm install
pnpm verify                   # lint, typecheck, build, tests and generated-file checks
docker compose up --build -d --wait   # API on http://localhost:8080, consoles on http://localhost:3000
python3 scripts/smoke.py      # every step should pass
```

The first build takes a few minutes. No Docker? `pnpm build && node scripts/sandbox.mjs` runs the API on its own, in
memory. Port already in use, for example by FOYU Magister? `PAY_PORT=8180 CONSOLES_PORT=3100 docker compose up --build -d --wait`,
then `FOYU_PAY_URL=http://localhost:8180 python3 scripts/smoke.py`.

In the shopper console, press **See fees**, then approve and pay. Open the merchant console to see the charge. It is
held until the goods ship, so the merchant cannot capture it: a signed delivery proof does. To see that happen, run
`node examples/guides/accept-a-payment.mjs` ([the guide](https://foyu.ai/docs/pay/guides/accept-a-payment/)). [Run it locally](https://foyu.ai/docs/pay/runbooks/local-stack/) has the details.

## Where to go next

| If you want to | Read |
|---|---|
| See how Pay is built | [Architecture](https://foyu.ai/docs/pay/architecture/) |
| Follow a charge from authorisation to refund | [Payment lifecycles](https://foyu.ai/docs/pay/lifecycle/) |
| Know which gateways carry a payment | [Payment gateways](https://foyu.ai/docs/pay/providers/) |
| Do a task end to end | [Guides](https://foyu.ai/docs/pay/guides/accept-a-payment/) |
| Call the API | [Using the API](https://foyu.ai/docs/pay/api/), [REST API](https://foyu.ai/docs/pay/reference/rest/) |
| Use a client library | [TypeScript SDK](https://foyu.ai/docs/pay/reference/typescript/), [Python SDK](https://foyu.ai/docs/pay/reference/python/) |
| Run it in production | [Deploy on Render](https://foyu.ai/docs/pay/deploy/render/), [Runbooks](https://foyu.ai/docs/pay/runbooks/ledger/) |
| Check how it is attacked and defended | [Threat model](https://foyu.ai/docs/pay/security/stride/), [Security policy](https://foyu.ai/docs/pay/security/) |

---
Source: https://foyu.ai/docs/pay/
