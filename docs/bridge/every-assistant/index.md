# Every assistant, one FOYU

Added on 29 Nov 2026 (the owner's points 2 and 3). This builds on [Connected Assistants](https://foyu.ai/docs/bridge/connected-assistants/).

A shopper may use several AI assistants. FOYU Bridge turns each assistant's purchase into a FOYU order. Each order passes FOYU Magister's policy engine and is paid through FOYU Pay. This page covers the three things that make FOYU the one place that checks every assistant's purchases.

The rules stay the same. Bridge never decides and never moves money. Magister decides every purchase. The shopper's budget and pause can only make a purchase wait or stop it; they can never let one through. Test mode only. No platform is live with FOYU until a partner agreement is signed.

## 1. Platforms and their connectors

`GET /bridge/v1/platforms` lists the consumer AI shopping platforms, checked on 29 Nov 2026. `GET /bridge/v1/platforms/{id}` shows one. Each row says:
- how the platform buys today,
- which Bridge connectors it can use (MCP, ACP, UCP, AP2, checkout permission, Stripe shared payment tokens, A2A, app handoff),
- the exact addresses of those connectors,
- and how a shopper links it.

| Platform | Connectors | Status |
|---|---|---|
| ChatGPT | MCP, checkout permission, ACP | needs partner (connectors served in test mode; no ChatGPT client yet) |
| Claude | MCP | needs partner (connectors served in test mode; FOYU's own app connector foyu.ai/mcp was tested in Claude; no Claude client in Bridge yet) |
| Gemini and AI Mode | UCP, AP2, checkout permission | needs partner (connectors served in test mode; no Google UCP profile or AP2 issuer yet) |
| Copilot | checkout permission, ACP, MCP | needs partner |
| Perplexity | checkout permission, MCP | needs partner |
| Meta AI (Muse) | checkout permission, Stripe SPT | needs partner |
| Alexa for Shopping | none (Amazon blocks outside agents) | closed |
| Siri | app handoff | needs partner and the App Store release |
| Glance AI | checkout permission, A2A | needs partner |
| Bank and telco assistants | A2A, MCP, checkout permission | needs partner |
| Developer agents | MCP, A2A, UCP, ACP, checkout permission | built |

"Built" means a developer can connect today without a platform partnership: they make their own key pair, and we register its public half and send back a client id ([how to connect an assistant](https://foyu.ai/docs/onboarding/assistants/)). On your own Bridge you register it yourself with `BRIDGE_TEST_AGENTS`. "Needs partner" means Bridge serves the connectors in test mode, but the platform needs its own client, profile or listing first. Neither means the platform lists FOYU.

Each row also has `connection`, worked out when it is asked (2 Dec 2026, G8): `connected` when Bridge holds a real client for that platform (`BRIDGE_ASSISTANT_CLIENTS`, added when a platform signs), `test_client` when it holds only a test assistant (`BRIDGE_TEST_AGENTS`), and `not_connected` otherwise. Today the live Bridge has one test assistant and no real client, so ChatGPT, Claude and Gemini all show `not_connected`. Sources are given in each row (`apps/bridge-edge/src/platforms.ts`).

## 2. Checkout permission: the assistant's own checkout asks FOYU first

Some platforms pay through their own checkout: ChatGPT Wallet, Google Pay in Gemini, PayPal in Perplexity, Stripe Link in Meta AI. Before such a checkout pays, it asks the shopper's FOYU.

1. **Ask.** The linked assistant calls `POST /bridge/v1/checkout/permissions` with its own OAuth token. The body has:
`merchant`: a web domain or a FOYU store id,
`merchant_name`, `currency`, `lines` (sku, title, quantity, unitPriceMinor, category),
`rail`: how it will pay,
`idempotency_key`.
2. **Magister decides** under the mandate the shopper signed for that assistant. A SKU or category that looks like free text is refused, so text never reaches policy (G6).
3. **The answer:**
`allowed`: within the shopper's no-ask amount. It comes with a **checkout permission**: a statement signed by Bridge (`did:foyu:bridge#key-1`, published at `/.well-known/jwks.json`). It names the basket hash, the total, Magister's decision id and the payment rail. It is valid for 15 minutes.
`needs_shopper` (HTTP 202): comes with `https://foyu.ai/app/assistant-order?order=prm_...`. The shopper says yes with Face ID, with a passkey cart mandate for exactly this basket. Magister then decides again, and the permission becomes `approved` with its own signed statement. The shopper can also say no (`declined`).
`denied`: Magister refused.
4. **Report payment.** After its own checkout paid, the assistant calls `POST /bridge/v1/checkout/permissions/{id}/paid` with `payment_reference`. Bridge then:
   - counts the spend once (the order id is the key),
   - tells Magister the decided cart was paid (`POST /carts/paid`), so the weekly limits count it.
   Bridge moved no money.

Every step writes an event, `checkout_permission.*`, with the link's mandate id and an idempotency key.

## 3. All assistants together

Everything here is signed by the shopper with FOYU ID. The FOYU app signs:
- the budget, and switching back on, after Face ID;
- pause, after sign-in only, because stopping never needs Face ID.

**Weekly budget.** `POST /bridge/v1/shoppers/assistants/limit` takes `{ proof: Signed<AllAssistantsLimit> }`. This is one weekly budget (Monday to Monday, Singapore time) for every assistant together. A basket that would go over it waits for the shopper, with the reason `over_all_assistants_week`, even when Magister allowed it.

**Pause all.** `POST /bridge/v1/shoppers/assistants/pause` takes `{ proof: Signed<AllAssistantsPause> }`. While paused:
- every order and checkout permission from any of the shopper's assistants is refused,
- approving one that already waits is refused too.

**History.** `GET /bridge/v1/shoppers/assistants` needs an `x-foyu-shopper-proof` header (`AssistantActivity`). It returns:
- the budget, the pause state, and what all assistants spent this week,
- the newest 50 purchases, both through FOYU and through the assistants' own checkouts, each with the assistant's name.

Tests: `test/every-assistant.test.ts`.

---
Source: https://foyu.ai/docs/bridge/every-assistant/
