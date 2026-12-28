# Bridge

**FOYU's reach into every assistant.** Every agent surface, from ChatGPT, Gemini, Claude and Copilot to bank and
telco assistants and developer agents, speaks a different protocol. Bridge keeps one canonical commerce model and one
adapter per protocol, so traffic from any assistant becomes an order that passes FOYU Magister's policy engine and is
paid through FOYU Pay with FOYU's take rate. A merchant integrates once and is reachable from every assistant. A new
protocol version is one adapter's change.

## Why Bridge

- **Bridge never decides.** Every inbound order goes to Magister's policy engine. Nothing reaches FOYU Pay or a
  checkout without a signed policy decision id.
- **Agents identify themselves.** Bridge verifies each protocol's credentials and never presents an agent as a
  human. A Trust Profile gateway runs eight checks at every door before Magister and Pay.
- **Text is data.** A field with no canonical home is carried as a typed extension, never as free text that could
  reach policy.
- **Exactly once.** Every message writes an event with an idempotency key. A retry returns the first answer and never
  creates a second order. The property is checked by tests and by a formal model.

## Start here

-   **[Quickstart](https://foyu.ai/docs/bridge/quickstart/)**

    Run Bridge with the released Magister and Pay on one machine and take one paid test order through them, with one command.

-   **[Examples](https://foyu.ai/docs/bridge/examples/)**

    Three assistants buy over MCP, A2A and ACP. Each example prints what it proves.

-   **[Connect an assistant](https://foyu.ai/docs/bridge/connected-assistants/)**

    A shopper links an assistant once with a signed link mandate and shops within their limits.

-   **[Onboard a store](https://foyu.ai/docs/bridge/merchants/)**

    Import a catalogue from Shopify, WooCommerce or CSV, or use the console, and every adapter can read it.

## Protocols

Each adapter is pinned to a released version read from the protocol owner's official source, or to a dated
revision where the owner publishes no releases.
[Pinned versions](https://foyu.ai/docs/bridge/protocols/versions/) lists them, with anything that could not be verified.

| Protocol | What it carries | Page |
|---|---|---|
| MCP | Tools an assistant calls to search, build a cart and place an order | [MCP](https://foyu.ai/docs/bridge/protocols/mcp/) |
| A2A | Agent-to-agent messages, agent cards and store agents | [A2A](https://foyu.ai/docs/bridge/protocols/a2a/) |
| UCP | Checkout sessions, payment handlers, returns | [UCP](https://foyu.ai/docs/bridge/protocols/ucp/) |
| AP2 | Intent and cart mandates, Universal Cart | [AP2](https://foyu.ai/docs/bridge/protocols/ap2/) |
| ACP | Agentic checkout, delegated payment tokens | [ACP](https://foyu.ai/docs/bridge/protocols/acp/) |
| Card and wallet rails | Stripe shared payment tokens, Visa Trusted Agent Protocol, Mastercard Agent Pay, MPP | [Payment protocols](https://foyu.ai/docs/bridge/protocols/payments/) |

x402 and every crypto rail stay off. [ADR 0003](https://foyu.ai/docs/bridge/adr/0003-x402-off/) gives the reason.

## Run it from source

The Bridge repository is open by invitation:
[join the waiting list](https://foyu.ai/business/developers/register-interest) and we email you when it is your turn. To
connect an assistant or an agent without it, see [MCP servers](https://foyu.ai/docs/mcp/) and
[Prove who your agent is](https://foyu.ai/docs/bridge/outside-agents/).

With access, you need Node 22, pnpm 10 and Docker:

```bash
git clone https://github.com/FOYUAgenticCommerceStack/foyu-bridge.git
cd foyu-bridge
corepack enable
pnpm install
pnpm verify                  # lint, types, build, tests with coverage, layout, secret scan, conformance
node stack/quickstart.mjs    # Bridge with the released Magister and Pay, with one paid test order
pnpm tsx examples/mcp-client.ts
```

Bridge describes itself at `GET /bridge/v1/version`, readiness at `GET /readyz` and which protocols conform at
`GET /bridge/v1/conformance`. [Your first hour in the code](https://foyu.ai/docs/bridge/onboarding/) walks through the repository.

## What works today

| Works today | Next |
|---|---|
| Canonical model and adapters for MCP, A2A, AP2, ACP and UCP | Each assistant goes live as its owner and FOYU sign |
| Conformance suites and the exactly-once proof | x402 and crypto rails stay off |
| Bridge on Render with Postgres, calling Magister and Pay | |

No assistant is live with FOYU until a partner agreement is signed. Every example runs in test mode with fictional
stores, and no real money moves.

---
Source: https://foyu.ai/docs/bridge/
