# BridgeDownstreamErrors / BridgeDownstreamSlow: Magister or FOYU Pay is failing or slow

**Means:** calls from the order path to FOYU Magister (`target="magister"`) or FOYU Pay (`target="pay"`) fail, or their p99 is over 2 s.

**What agents see:** the order is not placed. With an error the door answers 502 or 503 and the agent can retry with the same idempotency key; a retry never makes a second order.

**Check first**
1. `GET /bridge/v1/info`: is the edge talking to the real service or the test double?
2. The service's own health page and status (Magister and Pay run on Render in test mode; see the PoC repo `infra/staging.md`).
3. Logs on the edge for `DownstreamError` with the HTTP status. 401 means the API token is wrong or rotated; 5xx means the service itself is failing.

**Fix**
- Token rotated: the owner sets the new `MAGISTER_API_TOKEN` or `PAY_API_TOKEN` in the provider's settings, then restart Bridge.
- Policy key changed (`MAGISTER_POLICY_PUBLIC_KEY_PEM_B64`): Bridge refuses every decision token until it has the new key. Update it the same way.
- Service down: tell the Magister or Pay thread. Do not switch Bridge to the test doubles in an environment that shows real shoppers.

---
Source: https://foyu.ai/docs/bridge/runbooks/downstream-errors/
