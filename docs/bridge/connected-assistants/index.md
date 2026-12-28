# Connected Assistants (test mode)

The owner chose this on 28 Nov 2026 ("Link once, shop within limits").

An outside assistant (ChatGPT, Gemini, Claude, a bank's assistant) is **never a FOYU user**. The shopper is the FOYU user. The assistant is a tool the shopper uses. Bridge carries the assistant's order into FOYU. Magister decides whether the order is allowed. FOYU Pay pays only with the shopper's signed "yes". Bridge never decides and never moves money.

## The flow
1. **The assistant asks to link.** It calls `POST /bridge/v1/links` with its own OAuth credential, or it simply tries to order. Bridge answers with a code and a link to the FOYU app, `https://foyu.ai/app/connect?code=K7Q2MZ4P`. The code is valid for 15 minutes and works once.
2. **The shopper links it in the FOYU app.**
   - The app reads `GET /bridge/v1/links/{code}` and shows which assistant is asking.
   - The shopper sets limits and confirms with Face ID.
   - FOYU ID signs an intent mandate that names `did:foyu:agent:foyu-bridge` as the agent, with a per-order limit and a no-ask amount. It also signs a consent `{type: "AssistantLink", code, mandateId, at}`.
   - The app sends both to `POST /bridge/v1/links/{code}/complete`.
3. **Bridge checks both signatures** against FOYU ID's published shopper keys (`FOYU_ID_KEYS_URL`). When FOYU ID cannot be reached, the keys it read last count for five minutes; after that only a stop (disconnect, pause, decline) is accepted until FOYU ID answers. It then lodges the mandate with Magister, which checks the signature again.
4. **The assistant orders through any door.** Magister decides under the shopper's mandate. Magister lists Bridge as FOYU's own gateway (`MAGISTER_FIRST_PARTY_AGENTS`), so an order can be allowed, and every such decision says so in its reasons.
   - **Below the no-ask amount:** Bridge signs FOYU Pay's cart mandate as its agent (`did:foyu:agent:foyu-bridge#agent-1`, published in `/.well-known/jwks.json`). It sends the cart mandate to Pay together with the shopper's intent mandate and Magister's decision token.
   - **Anything else:** the order waits for the shopper. The assistant gets the link `https://foyu.ai/app/assistant-order?order={id}`.
     - The app reads it with a fresh shopper-signed proof: `GET /bridge/v1/orders/{id}/approval`, header `x-foyu-shopper-proof`.
     - The shopper approves with Face ID, which signs a `passkey_tap` cart mandate for exactly that basket.
     - The app posts it to `POST /bridge/v1/orders/{id}/approve`.
     - Magister decides again before Pay is called.
5. **New limits.** The shopper signs a new mandate and `{type: "AssistantLinkUpdate", linkId, mandateId, at}`, and the app posts them to `POST /bridge/v1/links/{id}/mandate`. Bridge lodges the new mandate and revokes the old one at Magister.
6. **Switch off.** The shopper signs `{type: "AssistantUnlink", linkId, at}` and the app posts it to `POST /bridge/v1/links/{id}/revoke`. Bridge revokes the mandate at Magister. After that, nothing more can be decided under it.

## The shopper's list
The app reads `GET /bridge/v1/links` with a fresh shopper-signed `{type: "LinkList", principal, at}` in the `x-foyu-shopper-proof` header. Bridge is the one place that holds links.

### What each assistant spent this week (mock-up 27)
Each link in the list carries `spentThisWeek`:

```
spentThisWeek: { amountMinor: number, currency: string, orders: number, weekStart: string, weekEnd: string }
```

- **The week:** Monday 00:00 to the next Monday 00:00, Singapore time. `weekStart` and `weekEnd` are UTC instants, for example `2026-11-22T16:00:00.000Z`.
- **What counts:** every order of the link that FOYU Pay accepted. That covers orders within the no-ask amount and orders the shopper approved in the app. Each order counts once (`bridge.link_spend`, keyed by order id).
- **Limit changes:** the spend belongs to the link, so new limits do not reset the week.
- **Currency:** the currency of the link's limits. The weekly cap is used first, then the per-order limit.
- **Refunds:** they do not flow back to Bridge yet, so a refunded order still counts.
- **Who enforces the cap:** Bridge only reports the spend. FOYU Magister applies the weekly limit when it decides.
- **How Magister counts:** after FOYU Pay accepts any cart under a mandate, Bridge tells Magister (`POST /magister/v1/carts/paid`, naming Magister's own decision). Magister then counts that cart toward the mandate's budget for the period the shopper chose, in Singapore time.
- **New limits:** Bridge revokes the old mandate with `replacedBy`, so Magister carries this week's spend over to the new one.

Every linked order also has an evidence pack under the Trust Profile (`docs/trust-profile.md`).

## What Bridge checks, and what it does not
- **Bridge checks:**
  - who the assistant is (its OAuth credential, G4);
  - that every signature is the shopper's;
  - that an approval is for exactly the basket being paid.
- **Bridge does not decide.** Magister's answer stands. Bridge can only hold an order for the shopper; it never relaxes one.
- Links are kept in Postgres (`bridge.assistant_links`, `bridge.link_codes`), so a restart never unlinks an assistant.

---
Source: https://foyu.ai/docs/bridge/connected-assistants/
