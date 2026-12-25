---
title: Connect your assistant
description: Connect Claude, Claude Code or any MCP client to the four remote MCP servers, one each for shoppers, merchants, partners and developers.
---

# Connect your assistant

Use agentic commerce from the AI assistant you already use. Pick who you are, copy one address, and you are set up in under a minute.

## Your server address { #address }

Each audience has its own remote MCP server over Streamable HTTP. Your assistant signs you in with OAuth 2.1 and your passkey, so there is no API key to manage. You only ever see your own data.

| Audience | Address | Name to use |
|---|---|---|
| [Shoppers](#shoppers) | `https://foyu.ai/mcp` | `foyu` |
| [Merchants](#merchants) | `https://foyu.ai/merchants/mcp` | `foyu-merchants` |
| [Partners](#partners) | `https://foyu.ai/partners/mcp` | `foyu-partners` |
| [Developers](#developers) | `https://foyu.ai/developers/mcp` | `foyu-developers` |

| Transport | Sign-in |
|---|---|
| Streamable HTTP | OAuth 2.1 with your passkey |

## Protocol versions { #versions }

MCP versions are dates. Your client and the server agree on one when they connect, so most clients need no setting. This is the one list; every other page points here.

| Server | Address | MCP versions | How a client starts |
|---|---|---|---|
| The four servers on this page | `foyu.ai/mcp`, `/merchants/mcp`, `/partners/mcp`, `/developers/mcp` | 2025-11-25 (newest), 2025-06-18, 2025-03-26 | `initialize` |
| [Bridge](https://foyu.ai/docs/bridge/protocols/mcp/), for an assistant that serves many shoppers | `foyu-bridge.onrender.com/mcp` | 2026-07-28 and 2025-11-25 | `server/discover` for 2026-07-28, `initialize` for 2025-11-25 |
| [Magister's reference server](https://foyu.ai/docs/magister/protocols/), for people who run Magister themselves | `/magister/v1/mcp` on your own Magister | 2025-06-18 | `initialize` |

A client that asks these four servers for a version they do not have gets 2025-11-25, their newest.

## Get access { #get-access }

Accounts are by invitation. Already invited? Your assistant asks you to approve with your passkey the first time it connects. Not invited yet? Join the waiting list for your audience: [shoppers](/join), [merchants](/business/merchants/join), [partners](/business/partners/contact) or [developers](/business/developers/register-interest).

## Claude { #claude }

Claude adds the server as a custom connector.

1. In Claude, open **Settings**, then **Connectors**.
2. Choose **Add custom connector** and paste the address for your audience:

=== "Shoppers"

    ```text
    https://foyu.ai/mcp
    ```

=== "Merchants"

    ```text
    https://foyu.ai/merchants/mcp
    ```

=== "Partners"

    ```text
    https://foyu.ai/partners/mcp
    ```

=== "Developers"

    ```text
    https://foyu.ai/developers/mcp
    ```

3. Select **Connect** and approve with your passkey.

## Claude Code { #claude-code }

1. Add the server. Run this in your terminal:

=== "Shoppers"

    ```bash
    claude mcp add --transport http foyu https://foyu.ai/mcp
    ```

=== "Merchants"

    ```bash
    claude mcp add --transport http foyu-merchants https://foyu.ai/merchants/mcp
    ```

=== "Partners"

    ```bash
    claude mcp add --transport http foyu-partners https://foyu.ai/partners/mcp
    ```

=== "Developers"

    ```bash
    claude mcp add --transport http foyu-developers https://foyu.ai/developers/mcp
    ```

2. In Claude Code, type `/mcp` and sign in with your passkey.

### The plugin for developers { #plugin }

Building with Claude Code? The plugin adds the developer server and four skills: mandates and policy, Commerce Tools, listing on the Agent Store and building a store agent. In Claude Code, type:

```text
/plugin marketplace add FOYUAgenticCommerceStack/foyu-claude-plugin
/plugin install foyu@foyu
```

Then type `/mcp` and sign in with your passkey. The source is on [GitHub](https://github.com/FOYUAgenticCommerceStack/foyu-claude-plugin).

## Other assistants { #other }

1. Add a remote MCP server with Streamable HTTP and your audience's address. Most MCP clients also read a file like this:

=== "Shoppers"

    ```json
    {
      "mcpServers": {
        "foyu": { "type": "http", "url": "https://foyu.ai/mcp" }
      }
    }
    ```

=== "Merchants"

    ```json
    {
      "mcpServers": {
        "foyu-merchants": { "type": "http", "url": "https://foyu.ai/merchants/mcp" }
      }
    }
    ```

=== "Partners"

    ```json
    {
      "mcpServers": {
        "foyu-partners": { "type": "http", "url": "https://foyu.ai/partners/mcp" }
      }
    }
    ```

=== "Developers"

    ```json
    {
      "mcpServers": {
        "foyu-developers": { "type": "http", "url": "https://foyu.ai/developers/mcp" }
      }
    }
    ```

2. Sign in when asked: OAuth 2.1 and your passkey. No API key needed.

We list an assistant by name once we have tested it ourselves.

## Tools { #tools }

Every tool carries its rules in `_meta["ai.foyu/trust"]`: what it reads, whether it can change anything, and that an assistant can never approve. **Reads** show your own data. **Tries** test or prepare without changing anything. **Changes** go through a connection you signed with your passkey, and the policy engine decides each one. **Stops** pause at once; only a person can resume.

Want fewer tools? Add `?tools=` with the names you want, for example `https://foyu.ai/developers/mcp?tools=search_docs,get_api_reference`.

### For shoppers { #shoppers }

For people who shop with an AI assistant. Your agent orders only inside the limits you sign. Address: `https://foyu.ai/mcp`. [Open the app](/app/) · [Join the waiting list](/join)

**What it can do:** Find and compare products, order inside your signed limits, show your orders and pause your agent.

| Tool | Kind | What it does |
|---|---|---|
| `find_products` | Tries | Up to three picks for a request, with reasons and checks |
| `place_order` | Orders | Orders a pick inside your signed limits; the policy engine decides |
| `get_order` | Reads | One order's status |
| `list_orders` | Reads | Your recent orders |
| `get_my_limits` | Reads | Your signed limits and what is left |
| `pause_all_orders` | Stops | Pauses your agent at once; resume only in the app |

**Try asking:** "Find me a quiet desk fan under $80" · "Order the second one" · "What are my spending limits?"

!!! note "What your assistant can and can't do"
    Your agent never spends above the limits you signed, and asks for your yes in the app when your limits say so. Your assistant can pause your agent but can't resume it or change your limits.

### For merchants { #merchants }

For merchants with a Mini-Store. Your assistant only sees the stores you can open in the app. Address: `https://foyu.ai/merchants/mcp`. [Open the app](/merchants/app/) · [Join the waiting list](/business/merchants/join)

**What it can do:** Read your store, draft products, ask your store agent, change stock and prices through the connection you signed, and pause your store.

| Tool | Kind | What it does |
|---|---|---|
| `list_my_stores` | Reads | Your stores and your role in each |
| `get_store_home` | Reads | Today: orders, sales and what needs you |
| `get_store_readiness` | Reads | What agents still need before they can buy |
| `list_listings` | Reads | Products, versions, prices and stock |
| `list_store_orders` | Reads | Orders agents placed, no shopper names |
| `list_order_approvals` | Reads | Orders waiting for your yes (you answer in the app) |
| `get_payouts` | Reads | What Pay owes and paid (owners) |
| `get_agent_visibility` | Reads | How agents see you, score out of 100, best fixes |
| `get_onboarding_status` | Reads | Set-up progress and the store agent's questions |
| `get_feed_report` | Reads | Last product-feed import |
| `draft_listings` | Tries | Turns notes into product drafts; nothing saved |
| `ask_store_agent` | Tries | Your store agent prepares changes; you press Do it in the app |
| `test_agent_rules` | Tries | Six tricky agent requests against your price rules |
| `update_stock` | Changes | In or out of stock, through your signed Store connection |
| `update_price` | Changes | A new price, through your signed Store connection |
| `pause_store` | Stops | Hides the store from every agent; resume in the app |

**Try asking:** "How is my store doing with shopping agents?" · "What stops agents from buying from my store?" · "Draft products from: olive oil 500 ml S$28, 40 in stock" · "Mark the olive oil out of stock"

!!! note "What your assistant can and can't do"
    Your assistant only sees stores you can open in the app. It can't say yes to an order, refund, charge, sign terms, publish products or resume a paused store: you do that in the app with Face ID.

### For partners { #partners }

For partners running a Mini-Program. Reports are totals only. Address: `https://foyu.ai/partners/mcp`. [Open the app](/partners/app/) · [Join the waiting list](/business/partners/contact)

**What it can do:** Read your programmes, reports in totals, releases and card-linked offers, preview the shelf and check a sign-in token.

| Tool | Kind | What it does |
|---|---|---|
| `list_programmes` | Reads | Your programmes, stage and your role |
| `get_programme_report` | Reads | One programme's report, totals only |
| `list_programme_versions` | Reads | Release history |
| `list_card_offers` | Reads | Card-linked offers and the perk cap |
| `preview_partner_shelf` | Tries | What your customers would see |
| `check_partner_sign_in` | Tries | Checks a token from your sign-in, without using it |
| `get_mini_program_setup` | Reads | Hosted or embedded, and the set-up steps |

**Try asking:** "Give me this month's report for my programme" · "What would our customers see for 'a quiet kettle'?" · "Which set-up steps does my programme still need?"

!!! note "What your assistant can and can't do"
    Reports never show a person's name, email or orders. Your assistant can't change settings, release a version, put an offer live, approve anything or move money.

### For developers { #developers }

For developers building agents and apps. The sandbox uses fictional stores. Address: `https://foyu.ai/developers/mcp`. [Open the app](/developers/app/) · [Join the waiting list](/business/developers/register-interest)

**What it can do:** Search the docs and API, try the sandbox, use your Commerce Tools connections, search the Agent Store, run the safety check and see your earnings.

| Tool | Kind | What it does |
|---|---|---|
| `search_docs` | Reads | Search the developer docs |
| `get_api_reference` | Reads | Every Platform API route |
| `sandbox_search` | Tries | The ranking with fictional stores |
| `check_agent_manifest` | Tries | Listing rules check for a manifest |
| `preview_trust_agent` | Tries | What a Trust agent would publish |
| `check_store_agent` | Tries | Seven checks on a self-hosted store agent |
| `list_commerce_tools` | Reads | Tools and your signed connections |
| `call_commerce_tool` | Changes | Read or write through a connection; writes decided by the policy engine |
| `list_tool_calls` | Reads | Your recent tool calls |
| `search_agents` | Reads | Agent Store, ranked by results, never by payment |
| `get_agent_details` | Reads | One agent and its safety report |
| `list_my_agents` | Reads | Your agents and their status |
| `certify_agent` | Changes | Runs the DP-17 safety check; no pass, no listing |
| `list_agent_installs` | Reads | Agents you switched on |
| `get_earnings` | Reads | Earnings per result |

**Try asking:** "How is an order decided?" · "Help me build an agent that restocks coffee" · "Search the Agent Store for restock agents" · "List my Commerce Tools connections"

!!! note "What your assistant can and can't do"
    Your assistant can't place orders for anyone, sign a connection or switch an agent on: those need your passkey in the app. It can't make API keys either: you make them in the [developer console](/developers/app/), signed in. It never sees other people's data.

## Who can give a refund { #refunds }

No assistant can give a real refund over MCP. A refund of a real order is given by a person at the store, in the merchant app. The Commerce Tools action `refund.create` works only in the sandbox, on a made-up payment, so you can test the flow. If you run Pay yourself, [Pay's own rule](https://foyu.ai/docs/pay/guides/refunds-and-returns/#who-can-refund) says which key may refund which charge.

## Docs without an account { #no-account }

The docs and sandbox tools of the developer server also answer without an account. Use this address; nothing personal is shown and nothing is stored.

```text
https://foyu.ai/developers/mcp?tools=search_docs,get_api_reference,sandbox_search,check_agent_manifest
```

You can try it from a terminal. This call asks the sandbox for a desk fan; the stores are fictional:

```bash
curl -s "https://foyu.ai/developers/mcp?tools=sandbox_search" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"sandbox_search","arguments":{"request":"a quiet desk fan under 80"}}}'
```

The answer, recorded on 20 Dec 2026:

```text
Sandbox picks for "a quiet desk fan under 80" (fictional stores, nothing stored):
1. Black metal desk fan from brightcart, S$59.00, score 1.2153. Seller checked; 30-day returns
2. Retro desk fan from homecircuit, S$64.00, score 0.9778. Seller checked
3. Quiet electric kettle from Brewline, S$69.00, score 0.9301. Seller checked; 30-day returns
```

## Scripts and CI { #api-key }

For a script or a CI job with no one to approve a passkey, send one of your developer API keys (Console › Keys) as the token. On this server a key opens the read and try tools only. To write from a script, use the [Platform API](../onboarding/scripts.md#writes) with a key that has `tools:write`, through a connection you signed with your passkey.

```http
Authorization: Bearer fyk_test_…
```

## If it doesn't connect { #help }

| You see | What to do |
|---|---|
| 401 or "unauthorized" before you sign in | Normal: the server waits for your assistant to sign you in. Choose Connect in your assistant. |
| "Cancelled. Nothing was connected." | Your device offered an old passkey. Delete old foyu.ai passkeys in your password manager, sign in at [foyu.ai/app](/app/) with an email code, add a new passkey, then connect again. |
| "This account isn't invited." | Accounts are by invitation. Join the waiting list for your audience (see [Get access](#get-access)). |
| A tool says it was refused | The reason follows. Most often your role can't do it, or it needs your passkey in the app. |
| 429 "slow down" | Each connection may make 60 calls a minute. Wait a minute. |

## For AI tools { #machine }

A plain-text guide to these docs for AI tools is at [foyu.ai/llms.txt](/llms.txt). The Platform API reference is [foyu.ai/api/v1/openapi.json](/api/v1/openapi.json) (OpenAPI 3.1). No real money moves.

## Try it { #try }

Once connected, ask in your own words. Each audience above lists prompts to start with.

## What your assistant can and can't do { #limits }

Every tool is scoped to what your audience may do, and no tool can approve an order, move money or change your limits for you. Those steps always need you, with your passkey, in the app.
