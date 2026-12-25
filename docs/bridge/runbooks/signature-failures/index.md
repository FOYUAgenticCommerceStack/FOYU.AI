# BridgeSignatureFailures / BridgeRateLimited: many refused credentials or rate-limited agents

**Means:** more than one request a second on a route gets 401 (bad or missing credential) or 429 (rate limit). Usually one broken agent integration; sometimes someone probing.

**Check first**
1. Grafana "Errors and refusals" and "Busiest routes": which door?
2. Logs: the error code in the answer (`invalid_signature`, `signature_required`, `invalid_token`, `nonce_reused`).
3. `bridge_messages_total{verified="false"}` going up together means unverified agents keep trying.

**Fix**
- A known partner agent broke: contact the partner with the error code. Do not relax a check for them: agents identify themselves (G4).
- Replayed nonces or many different keys from one source: block it at the network edge and keep the logs.
- Never present an unverified agent as verified to get orders through.

---
Source: https://foyu.ai/docs/bridge/runbooks/signature-failures/
