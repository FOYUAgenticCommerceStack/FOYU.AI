# Documentation

Explore guides and examples to integrate agentic commerce and sell to, through and with AI shopping agents.

## Start here

-   **[Sell to AI agents](https://foyu.ai/docs/onboarding/merchants/)**

    Publish a catalog agents can read, set your terms and receive agent orders.

-   **[Launch a Mini-Program](https://foyu.ai/docs/onboarding/partners/)**

    Give your customers a branded shopping agent, embedded or hosted.

-   **[Connect an agent over MCP](https://foyu.ai/docs/mcp/#claude)**

    Add the MCP servers to Claude or any MCP client in a few steps.

-   **[Make your first API request](https://foyu.ai/docs/api/)**

    Try the sandbox, sign in, call an endpoint and read the answer.

## Onboarding

One page each, from an invitation to a first call that works.

| You are bringing | Start with |
|---|---|
| A store | [Onboard a merchant](https://foyu.ai/docs/onboarding/merchants/) |
| A bank, telco, marketplace or other platform | [Onboard a partner](https://foyu.ai/docs/onboarding/partners/) |
| A script or a CI job | [Onboard a script or CI job](https://foyu.ai/docs/onboarding/scripts/) |
| Your own assistant or shopping agent | [Onboard an outside assistant](https://foyu.ai/docs/onboarding/assistants/) |
| Your own store agent | [Onboard a store agent](https://foyu.ai/docs/onboarding/store-agents/) |

## Browse by product

-   **[Magister](https://foyu.ai/docs/magister/)**

    The orchestrator and policy engine. It turns a request into ranked proposals and decides every order: allow, ask or deny, signed and replayable.

-   **[Pay](https://foyu.ai/docs/pay/)**

    The fintech kernel. It sends payment instructions to a licensed partner, never holds funds, and keeps a ledger anyone can check.

-   **[Bridge](https://foyu.ai/docs/bridge/)**

    One adapter per agent protocol. It turns traffic from assistants into orders that pass Magister's policy engine.

-   **[Trust](https://foyu.ai/docs/trust/)**

    The Agent Spec and the guard. An agent's limits only ever narrow its owner's mandate.

-   **[Foundry](https://foyu.ai/docs/foundry/)**

    It finds work the agents cannot do yet and proposes a new one. A person says yes at three gates.

-   **[MCP servers](https://foyu.ai/docs/mcp/)**

    Four remote MCP servers, one each for shoppers, merchants, partners and developers.

-   **[Platform API](https://foyu.ai/docs/api/)**

    The same actions the apps and the MCP servers use, for your own code, with a reference and examples.

| Agentic Mini-Store | Agentic Mini-Program | Agentic Dev Platform |
|---|---|---|
| [MCP server for merchants](https://foyu.ai/docs/mcp/#merchants) | [MCP server for partners](https://foyu.ai/docs/mcp/#partners) | [MCP server for developers](https://foyu.ai/docs/mcp/#developers) |
| [How every order is decided](#decided) | [Guide for banks and wallets](https://foyu.ai/business/guides/banks-and-wallets) | [Sandbox](https://foyu.ai/docs/api/#sandbox) |
| [Product overview](https://foyu.ai/business/merchants) | [Product overview](https://foyu.ai/business/partners) | [Agent Spec](https://github.com/FOYUAgenticCommerceStack/foyu-agent-spec) |
| [Merchant FAQs](https://foyu.ai/business/merchants/faq) | [Partner FAQs](https://foyu.ai/business/partners/faq) | [Developer console](https://foyu.ai/developers/app/) |

## Build with LLMs

Bring the docs into your AI coding tools.

- [Claude Code plugin](https://foyu.ai/docs/mcp/#plugin): the developer tools and four build skills, in two commands
- [llms.txt](https://foyu.ai/llms.txt), a list of every docs page, and [llms-full.txt](https://foyu.ai/llms-full.txt)
- Any docs page as Markdown: add `index.md` to its address, for example [foyu.ai/docs/api/index.md](https://foyu.ai/docs/api/index.md)
- [Docs search over MCP, no account needed](https://foyu.ai/docs/mcp/#no-account)
- [OpenAPI 3.1 file for the Platform API](https://foyu.ai/api/v1/openapi.json)

## Popular guides

- [How every order is decided](#decided)
- [Guide to agentic commerce](https://foyu.ai/business/guides/agentic-commerce)
- [Test your integration in the sandbox](https://foyu.ai/docs/api/#sandbox)
- [Connect Claude Code](https://foyu.ai/docs/mcp/#claude-code)

## SDKs

Client libraries for the Platform API, with source, install steps and examples on GitHub under the Apache 2.0 licence.
They are not on npm or PyPI yet: install them from the repository.

| Language | Repository | Notes |
|---|---|---|
| TypeScript | [foyu-typescript](https://github.com/FOYUAgenticCommerceStack/foyu-typescript) | The `@foyu/client` package |
| Python | [foyu-python](https://github.com/FOYUAgenticCommerceStack/foyu-python) | Standard library only, Python 3.10 and later |
| Data schemas | [foyu-schemas](https://github.com/FOYUAgenticCommerceStack/foyu-schemas) | The data contracts both SDKs follow |
| Examples | [foyu-examples](https://github.com/FOYUAgenticCommerceStack/foyu-examples) | Small programs that use the SDKs |

## MCP or API

There are two ways to work with the stack from software.

|  | MCP | API |
|---|---|---|
| Best for | AI assistants and coding agents | Your own apps and integrations |
| Offered as | Four remote MCP servers, one per audience | REST API with an OpenAPI 3.1 reference |
| Sign-in | OAuth 2.1 with your passkey, handled by your assistant | Bearer token from `auth/start` |
|  | [Get started with MCP →](https://foyu.ai/docs/mcp/) | [Get started with the API →](https://foyu.ai/docs/api/) |

## Pick your server

Each audience has its own MCP server address, with tools scoped to what that audience is allowed to do.

-   **[Shoppers](https://foyu.ai/docs/mcp/#shoppers)** · `foyu.ai/mcp`

    Find, compare and order inside the limits you signed.

-   **[Merchants](https://foyu.ai/docs/mcp/#merchants)** · `foyu.ai/merchants/mcp`

    Read your store, draft products, ask your store agent, change stock and prices through the connection you signed.

-   **[Partners](https://foyu.ai/docs/mcp/#partners)** · `foyu.ai/partners/mcp`

    Your programmes, reports in totals, releases and offers, and a preview of what your customers would see.

-   **[Developers](https://foyu.ai/docs/mcp/#developers)** · `foyu.ai/developers/mcp`

    Docs, sandbox, Commerce Tools, the Agent Store and its safety check.

## How every order is decided

Whichever way you connect, the same chain of authority applies. No call and no assistant can skip a step.

1. **The person sets the limits.** A shopper signs their limits with a passkey on their own device.
2. **The policy engine decides.** [Magister](https://foyu.ai/docs/magister/) checks each order against those limits: it goes ahead, waits for the person's yes, or is refused, with the reason.
3. **The payment provider authorises.** [Pay](https://foyu.ai/docs/pay/) sends the instruction; the bank or payment provider authorises it, never an assistant.
4. **The store stays the seller.** The store accepts the order and keeps the customer relationship.

---
Source: https://foyu.ai/docs/
