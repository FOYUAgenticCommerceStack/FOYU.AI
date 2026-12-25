---
title: Onboard a store agent
description: Run your own store agent, pass the seven checks and register it, starting from one file that already passes.
---

# Onboard a store agent

For stores that want to run their own agent. Other agents ask it what is in stock. It only answers questions: every order still goes through the policy engine.

!!! note "Most stores do not need this"
    Every launched store already gets a hosted store agent. See [Onboard a merchant](merchants.md).

## 1. Start the agent { #start }

You need Node 22 and a public https address. Save this as `store-agent.mjs`, then put your own store and products at the top:

<!-- file: examples/store-agent.mjs -->

Run it on your server:

```bash
PUBLIC_URL=https://agent.your-shop.example node store-agent.mjs
```

Open `https://agent.your-shop.example/.well-known/agent-card.json` in a browser. You should see your agent's card with a `signatures` list.

## 2. Register it { #first-call }

```bash
curl -s -X POST https://foyu-bridge.onrender.com/bridge/v1/store-agents \
  -H "Content-Type: application/json" \
  -d '{"cardUrl":"https://agent.your-shop.example/.well-known/agent-card.json"}'
```

It worked when `status` is `sandbox` and all seven checks pass. Keep the `id`. No account is needed for this call; signed in to the [developer console](/developers/app/), the **Store agents** page does the same.

## The seven checks { #checks }

| Check | Your agent passes when |
|---|---|
| SA-1 Signed card | The card is signed with a key published on the same address |
| SA-2 Says what it is | The card names the profile, says read-only, points orders to the order path, and its name says it is an AI agent |
| SA-3 Callers identify themselves | A caller that gives no name is refused |
| SA-4 Offers are data | At most 10 offers, all in stock, with whole prices in cents and a currency |
| SA-5 Read-only | A cart and `CancelTask` are refused, and the refusal says where orders go |
| SA-6 Text is data | Instructions hidden in a message change nothing in the answer |
| SA-7 One key, one answer | The same message sent twice gets the same answer |

## 3. Go live { #live }

A new agent starts in the Sandbox: no shopper's agent is sent to it. We review it, link it to your store and set it live. Check where it stands:

```bash
curl -s https://foyu-bridge.onrender.com/bridge/v1/store-agents/<your id>
```

If you change the card or its key, the agent goes back to the Sandbox until we review it again.

## If something stops you { #help }

| You see | What to do |
|---|---|
| `refused` | Read `checks`: each failing one says why. Fix it and register again. |
| `too_soon` | Wait 30 seconds between tries. |
| The card can't be read | The address must be public https, with no redirect, and answer within 8 seconds. |

## Next { #next }

- [How the registry works](/docs/bridge/store-agents/)
- [A2A, the protocol it speaks](/docs/bridge/protocols/a2a/)
