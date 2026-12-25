---
title: Onboard an outside assistant
description: Connect your own assistant or agent with its own key, find products, price a cart, and order inside the limits a person signs.
---

# Onboard an outside assistant

For teams whose assistant or agent shops for its own users. It signs in as itself, never as a person, and can order only after that person links it and sets limits.

!!! note "Using Claude, Claude Code or another MCP client yourself?"
    You do not need this page. [Connect your assistant](../mcp/index.md) takes one address.

## How it works { #how }

1. Your assistant signs in with its own key.
2. It finds products and prices a cart. No person is needed for this.
3. The first time it asks to order for someone, the answer holds a link. That person opens it, sees who is asking, sets limits and confirms with their passkey.
4. After that, the policy engine decides each order against those limits: placed, waiting for the person's yes, or refused.

## 1. Make your key { #key }

You need Node 22. Save this as `first-call.mjs`:

<!-- file: examples/first-call.mjs -->

Run it once with no settings. It makes your private key in `assistant-key.json` and prints the public half:

```bash
node first-call.mjs
```

## 2. Get your id { #id }

[Register your interest](/business/developers/register-interest) and include your assistant's name and the public key it printed. We answer with your assistant's id. Never send the private key.

## 3. Make your first call { #first-call }

```bash
ASSISTANT_ID=<your id> node first-call.mjs "oat milk"
```

It worked when you see a product, a cart with a total, and an answer that asks for a link:

```text
Found: Oat milk 1 litre, 5.2 SGD, sku MILK-OAT-1L
Cart: cart_8b9ec79d1bb444d2e9d9, total 5.2 SGD
Order: this assistant is not linked to a FOYU shopper yet: ask the shopper to open https://foyu.ai/app/connect?code=KZ3Q9ADH in the FOYU app and confirm (code KZ3Q9ADH, valid until 2026-12-24T02:26:30.165Z)
```

## 4. Link a person { #link }

Show the link from the answer to your user. The code works once and lasts 15 minutes. When they have confirmed, ask to order again with the same `foyu-end-user` value: your own name for that person, such as an internal id. Do not put an email or a real name in it.

| The order's answer | What to do |
|---|---|
| Placed | Tell the person. Use `get_order` for its status. |
| Waiting for the person | Show them the approval link in the answer. You can never approve for them. |
| Refused | Show the reason. Do not try to work around it. |

## 5. Send the same key when you retry { #retry }

`idempotency_key` names one order. If a call fails on the network, send it again with the same key and the order is placed once.

## Other ways in { #doors }

| Your agent speaks | Read |
|---|---|
| MCP, as above | [MCP](/docs/bridge/protocols/mcp/) |
| A2A | [A2A](/docs/bridge/protocols/a2a/) |
| UCP or ACP | [UCP](/docs/bridge/protocols/ucp/), [ACP](/docs/bridge/protocols/acp/) |
| Signed web requests | [Prove who your agent is](/docs/bridge/outside-agents/): publish your keys on your own domain, with nothing to send us |

## If something stops you { #help }

| You see | What to do |
|---|---|
| `invalid_client` | The id is wrong, or the public key we hold is not the one in `assistant-key.json`. |
| `invalid_token` | The token lasts five minutes. Sign in again. |
| `not_allowed` with a link | Expected the first time. See [step 4](#link). |
