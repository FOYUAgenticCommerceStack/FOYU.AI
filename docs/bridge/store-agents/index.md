# Self-hosted store agents

Some stores run their own agent. FOYU Bridge lets them plug it into FOYU, so every assistant that reaches FOYU can
find their products, while every order still goes through FOYU: FOYU Magister's policy engine decides against the
shopper's signed limits and FOYU Pay pays, with FOYU's take rate. Test mode only.

Stores build the agent with the store-agent SDK (FOYU-POC `surfaces/store-agent-sdk`, profile `foyu-store-agent/0.1`).
Bridge never trusts the SDK: it runs the seven profile checks itself.

## What Bridge does

1. **Register** (`POST /bridge/v1/store-agents` with `{ cardUrl }`). Bridge reads the card, checks its EdDSA signature
   against the store's key set on the same origin, and probes the agent: an unnamed caller is refused (G4), a search
   returns well-formed offers, a cart and `CancelTask` are refused and pointed to FOYU Commerce, planted instructions
   change nothing (G6), and a retry gets the same answer. A failing agent is `refused`; a passing new one is `sandbox`.
2. **Review** (owner only, console token: `POST /bridge/v1/store-agents/{id}/review`). The owner lists it (`live`,
   which needs a passing check from the last 24 hours), pauses it or returns it to sandbox, and may link the FOYU
   merchant it is. Without a merchant link nothing it offers is orderable.
3. **Ask** (`POST /bridge/v1/store-agents/{id}/ask`, OAuth bearer with `commerce.read`). Bridge re-reads the card first:
   a changed card sends the agent back to sandbox and nothing is asked. Bridge passes on identifiers, integer prices,
   plain titles and https links only.

## Safety

- Bridge calls only public https addresses: no private, loopback, link-local or carrier-grade NAT addresses, no
  redirects, an 8 second limit and 256 KB per answer. `BRIDGE_STORE_AGENTS_ALLOW_LOCAL=true` also allows
  `http://localhost` and private https addresses. It is for local runs and tests only, and Bridge refuses to start with it on an https `BRIDGE_PUBLIC_URL`.
- A store agent never decides and never moves money. Prices for an order come from the merchant's catalogue in Bridge
  (Trust Profile TP-5), never from a store agent's answer.
- Every registration, review and ask writes an event with an idempotency key. Records are kept in Postgres
  (`bridge.store_agents`) when `DATABASE_URL` is set.

Not yet: Bridge's own search does not fan out to live store agents; an agent asks one store agent at a time.

---
Source: https://foyu.ai/docs/bridge/store-agents/
