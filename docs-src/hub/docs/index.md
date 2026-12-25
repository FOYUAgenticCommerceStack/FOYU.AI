---
title: Documentation
description: Guides, MCP servers for the AI assistants you already use, an OpenAPI 3.1 API with a sandbox, and the docs for Magister, Pay, Bridge and Trust.
---

# Documentation

Explore guides and examples to integrate agentic commerce and sell to, through and with AI shopping agents.

## Start here { #start }

<div class="grid cards" markdown>

-   **[Sell to AI agents](onboarding/merchants.md)**

    Publish a catalog agents can read, set your terms and receive agent orders.

-   **[Launch a Mini-Program](onboarding/partners.md)**

    Give your customers a branded shopping agent, embedded or hosted.

-   **[Connect an agent over MCP](mcp/index.md#claude)**

    Add the MCP servers to Claude or any MCP client in a few steps.

-   **[Make your first API request](api/index.md)**

    Try the sandbox, sign in, call an endpoint and read the answer.

</div>

## Onboarding { #onboarding }

One page each, from an invitation to a first call that works.

| You are bringing | Start with |
|---|---|
| A store | [Onboard a merchant](onboarding/merchants.md) |
| A bank, telco, marketplace or other platform | [Onboard a partner](onboarding/partners.md) |
| A script or a CI job | [Onboard a script or CI job](onboarding/scripts.md) |
| Your own assistant or shopping agent | [Onboard an outside assistant](onboarding/assistants.md) |
| Your own store agent | [Onboard a store agent](onboarding/store-agents.md) |

## Browse by product { #products }

<div class="grid cards" markdown>

-   **[Magister](/docs/magister/)**

    The orchestrator and policy engine. It turns a request into ranked proposals and decides every order: allow, ask or deny, signed and replayable.

-   **[Pay](/docs/pay/)**

    The fintech kernel. It sends payment instructions to a licensed partner, never holds funds, and keeps a ledger anyone can check.

-   **[Bridge](/docs/bridge/)**

    One adapter per agent protocol. It turns traffic from assistants into orders that pass Magister's policy engine.

-   **[Trust](/docs/trust/)**

    The Agent Spec and the guard. An agent's limits only ever narrow its owner's mandate.

-   **[Foundry](foundry/index.md)**

    It finds work the agents cannot do yet and proposes a new one. A person says yes at three gates.

-   **[MCP servers](mcp/index.md)**

    Four remote MCP servers, one each for shoppers, merchants, partners and developers.

-   **[Platform API](api/index.md)**

    The same actions the apps and the MCP servers use, for your own code, with a reference and examples.

</div>

| Agentic Mini-Store | Agentic Mini-Program | Agentic Dev Platform |
|---|---|---|
| [MCP server for merchants](mcp/index.md#merchants) | [MCP server for partners](mcp/index.md#partners) | [MCP server for developers](mcp/index.md#developers) |
| [How every order is decided](#decided) | [Guide for banks and wallets](/business/guides/banks-and-wallets) | [Sandbox](api/index.md#sandbox) |
| [Product overview](/business/merchants) | [Product overview](/business/partners) | [Agent Spec](https://github.com/FOYUAgenticCommerceStack/foyu-agent-spec) |
| [Merchant FAQs](/business/merchants/faq) | [Partner FAQs](/business/partners/faq) | [Developer console](/developers/app/) |

## Build with LLMs { #llms }

Bring the docs into your AI coding tools.

- [Claude Code plugin](mcp/index.md#plugin): the developer tools and four build skills, in two commands
- [llms.txt](/llms.txt), a list of every docs page, and [llms-full.txt](https://foyu.ai/llms-full.txt)
- Any docs page as Markdown: add `index.md` to its address, for example [foyu.ai/docs/api/index.md](https://foyu.ai/docs/api/index.md)
- [Docs search over MCP, no account needed](mcp/index.md#no-account)
- [OpenAPI 3.1 file for the Platform API](/api/v1/openapi.json)

## Popular guides { #popular }

- [How every order is decided](#decided)
- [Guide to agentic commerce](/business/guides/agentic-commerce)
- [Test your integration in the sandbox](api/index.md#sandbox)
- [Connect Claude Code](mcp/index.md#claude-code)

## SDKs { #sdks }

Client libraries for the Platform API, with source, install steps and examples on GitHub under the Apache 2.0 licence.
They are not on npm or PyPI yet: install them from the repository.

| Language | Repository | Notes |
|---|---|---|
| TypeScript | [foyu-typescript](https://github.com/FOYUAgenticCommerceStack/foyu-typescript) | The `@foyu/client` package |
| Python | [foyu-python](https://github.com/FOYUAgenticCommerceStack/foyu-python) | Standard library only, Python 3.10 and later |
| Data schemas | [foyu-schemas](https://github.com/FOYUAgenticCommerceStack/foyu-schemas) | The data contracts both SDKs follow |
| Examples | [foyu-examples](https://github.com/FOYUAgenticCommerceStack/foyu-examples) | Small programs that use the SDKs |

## MCP or API { #choose }

There are two ways to work with the stack from software.

|  | MCP | API |
|---|---|---|
| Best for | AI assistants and coding agents | Your own apps and integrations |
| Offered as | Four remote MCP servers, one per audience | REST API with an OpenAPI 3.1 reference |
| Sign-in | OAuth 2.1 with your passkey, handled by your assistant | Bearer token from `auth/start` |
|  | [Get started with MCP →](mcp/index.md) | [Get started with the API →](api/index.md) |

## Pick your server { #servers }

Each audience has its own MCP server address, with tools scoped to what that audience is allowed to do.

<div class="grid cards" markdown>

-   **[Shoppers](mcp/index.md#shoppers)** · `foyu.ai/mcp`

    Find, compare and order inside the limits you signed.

-   **[Merchants](mcp/index.md#merchants)** · `foyu.ai/merchants/mcp`

    Read your store, draft products, ask your store agent, change stock and prices through the connection you signed.

-   **[Partners](mcp/index.md#partners)** · `foyu.ai/partners/mcp`

    Your programmes, reports in totals, releases and offers, and a preview of what your customers would see.

-   **[Developers](mcp/index.md#developers)** · `foyu.ai/developers/mcp`

    Docs, sandbox, Commerce Tools, the Agent Store and its safety check.

</div>

## How every order is decided { #decided }

Whichever way you connect, the same chain of authority applies. No call and no assistant can skip a step.

1. **The person sets the limits.** A shopper signs their limits with a passkey on their own device.
2. **The policy engine decides.** [Magister](/docs/magister/) checks each order against those limits: it goes ahead, waits for the person's yes, or is refused, with the reason.
3. **The payment provider authorises.** [Pay](/docs/pay/) sends the instruction; the bank or payment provider authorises it, never an assistant.
4. **The store stays the seller.** The store accepts the order and keeps the customer relationship.
