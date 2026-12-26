# Magister

**The multi-agent commerce orchestrator.** A shopper, a household agent or an outside assistant says what it
wants. Magister plans the task, asks store agents for signed offers, ranks them with reasons, and lets the
**policy engine** answer `allow`, `ask` or `deny` against the mandate the shopper signed. Every step is written
to a hash-chained event log, so any order can be replayed.

## Why Magister

Agents that shop need someone to say no. Magister is that someone, and it is code, not a model.

- **A model never decides.** A model may parse an intent, rank and explain. It never sets `allow` and never
  moves money.
- **Rankings cannot be bought.** The ranker reads only an allow-listed set of offer fields. CI flips every
  store's commercial status and replays 10,000 requests; any change in order fails the build.
- **Every decision is signed and replayable.** Each decision carries a signed, short-lived token bound to
  merchant, amount and cart hash, and every step is logged with a mandate id and an idempotency key.
- **Money moves on evidence.** A carrier scan or pickup confirmation becomes a signed delivery proof, and
  FOYU Pay captures, voids or refunds on that proof alone.

## How it fits in the stack

```mermaid
flowchart LR
  subgraph In["Who asks"]
    A["Shopper app"]
    B["Outside assistants<br/>via FOYU Bridge"]
    T["Agents run by<br/>FOYU Trust"]
  end
  subgraph M["FOYU Magister"]
    P["Planner"] --> O["Store agents<br/>signed offers"] --> R["Ranking<br/>no paid fields"] --> D{"Policy engine<br/>allow · ask · deny"}
  end
  A & B & T --> P
  D -- "ask" --> H["Shopper approves<br/>with a passkey"]
  D -- "allow + signed decision token" --> Pay["FOYU Pay<br/>instructs the licensed partner"]
  M -. "every step" .-> L[("Hash-chained<br/>event log")]
```

## Common tasks

-   **[Place an order within a shopper's limits](https://foyu.ai/docs/magister/guides/place-an-order/)**

    Make an agent key, sign a mandate, send an order and get the shopper's yes when the policy asks.

-   **[Check a decision](https://foyu.ai/docs/magister/guides/check-a-decision/)**

    Replay a signed decision and check the event chain that recorded it.

-   **[Listen for order events](https://foyu.ai/docs/magister/guides/webhooks/)**

    Register an endpoint and check every delivery's signature.

## Quickstart

The Magister repository is open by invitation:
[join the waiting list](https://foyu.ai/business/developers/register-interest) and we email you when it is your
turn. The tools at [MCP servers](https://foyu.ai/docs/mcp/) and the [Platform API](https://foyu.ai/docs/api/) need no repository.

With access, you need Node 22, pnpm 10 and Docker:

```bash
git clone https://github.com/FOYUAgenticCommerceStack/foyu-magister.git
cd foyu-magister
docker compose up -d --build --wait   # Magister and Postgres on http://localhost:8080, three fictional demo stores
./scripts/smoke.sh   # health, signed agent card, authentication, listing orders
```

Then place a first order with `node examples/guides/place-an-order.mjs`
([the guide](https://foyu.ai/docs/magister/guides/place-an-order/)), or walk all four sides (merchant, shopper,
partner, developer) with `docker compose exec -T magister node scripts/demo.mjs` ([Run it locally](https://foyu.ai/docs/magister/demo/)).

To change the code, install it and run every check. It takes about seven minutes, most of it tests:

```bash
corepack enable
pnpm install
pnpm verify          # lint, API lint, typecheck, build, tests and the evaluation gate
```

Magister, Pay and Bridge all use port 8080. To run two at once, give this one another port:
`MAGISTER_PORT=18080 docker compose up -d --build --wait`, then `export FOYU_MAGISTER_URL=http://localhost:18080`.

## Where to go next

| If you want to | Read |
|---|---|
| Do a task end to end | [Guides](https://foyu.ai/docs/magister/guides/place-an-order/) |
| Understand who can do what | [The four sides](https://foyu.ai/docs/magister/four-sides/) |
| See how a decision is made | [Policy language](https://foyu.ai/docs/magister/policy-language/) |
| Follow an order from intent to settlement | [State machines](https://foyu.ai/docs/magister/state-machines/) |
| Call the API | [Using the API](https://foyu.ai/docs/magister/api/), [REST API](https://foyu.ai/docs/magister/reference/rest/) |
| Use a client library | [TypeScript SDK](https://foyu.ai/docs/magister/reference/typescript/), [Python SDK](https://foyu.ai/docs/magister/reference/python/) |
| Run it in production | [Operability](https://foyu.ai/docs/magister/operability/), [Deploy on Render](https://foyu.ai/docs/magister/deploy/render/) |
| Check how it is attacked and defended | [Threat model](https://foyu.ai/docs/magister/threat-model/) |

---
Source: https://foyu.ai/docs/magister/
