# Prove who your agent is

An agent that FOYU did not build can prove which domain it belongs to, without a secret shared with FOYU and without
waiting for FOYU to type in its keys. It signs its requests with Web Bot Auth, publishes its public keys on its own
domain, and gives Bridge that domain once.

## Steps

1. **Publish your keys** at `https://your-domain/.well-known/http-message-signatures-directory`, as a JSON key set with
   the media type `application/http-message-signatures-directory+json`. Ed25519 and P-256 keys work, up to 20.
2. **Sign that answer with every key in it** (RFC 9421). Each signature covers `"@authority";req`, carries `created`,
   `expires` (at most one day later), the key's RFC 7638 thumbprint as `keyid`, and
   `tag="http-message-signatures-directory"`. This is what proves that you hold the keys.
3. **Give Bridge your domain**:

   ```bash
   curl -X POST https://foyu-bridge.onrender.com/bridge/v1/outside-agents \
     -H 'content-type: application/json' -d '{"directoryUrl":"https://your-domain"}'
   ```

   The answer names each proven key and says what is wrong with any other. `GET /bridge/v1/outside-agents/{id}` shows
   the same later. Send your domain again after you change your keys, at most once in 30 seconds.
4. **Sign your requests** with a proven key and name the directory in `Signature-Agent`, as in
   [the MPP and Visa TAP doors](https://foyu.ai/docs/bridge/protocols/mpp-and-tap-doors/).

## What each status allows

| Status | Look at products | Bring orders |
|---|---|---|
| `proven` | Yes | No, until FOYU reviews you |
| `live` | Yes | Yes, inside the shopper's own limits |
| `paused` | No | No: FOYU stopped the agent |
| `refused` | No | No: no key was proven |

## Rules

- The proof says one thing: whoever runs this domain holds these keys. It does not say the agent is good, so ordering
  needs a review by FOYU, and FOYU Magister still decides every order.
- Bridge renews the proof once a day. If the directory does not answer by then, the agent stops until it does.
- Adding a key keeps the status. If none of the known keys is left, the agent goes back to `proven`.
- A pause is FOYU's own. A new proof never lifts it.
- The agent's name at FOYU is its domain. Bridge shows and passes on no other words from the directory (G6).
- Bridge calls only public https addresses, follows no redirect, and reads at most 256 KB in at most 8 seconds. It never
  fetches a directory because of a request header alone: only an agent that registered is read.
- Every registration, check and review writes an event. Records are kept in Postgres (`bridge.outside_agents`) when
  `DATABASE_URL` is set.

FOYU's owner reviews with the console token: `GET /bridge/v1/console/outside-agents`, then
`POST /bridge/v1/outside-agents/{id}/review` with `{ "decision": "live" | "paused" | "proven", "note": "..." }`.

---
Source: https://foyu.ai/docs/bridge/outside-agents/
