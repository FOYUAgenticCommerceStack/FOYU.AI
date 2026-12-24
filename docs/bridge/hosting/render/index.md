# FOYU Bridge on Render (staging, test mode)

FOYU Bridge runs on Render next to FOYU Magister and FOYU Pay, in the same Singapore region. **Test mode only:**
Bridge refuses to start with `BRIDGE_MODE` other than `test`, with x402 on, or with a live Stripe key in any
variable. Bridge never decides and never moves money: every order goes to Magister's policy engine, and only a
decision Magister signed reaches FOYU Pay.

## What runs where
| Part | Render name | Address |
|---|---|---|
| Bridge edge (all six order doors, MCP, A2A, UCP, ACP, MPP, Visa TAP, console API) | web service `foyu-bridge` | https://foyu-bridge.onrender.com |
| Bridge database (event log, orders, idempotency claims) | Postgres 16 `foyu-bridge-db` | private to the Render workspace |
| FOYU Magister | `foyu-magister` | https://foyu-magister.onrender.com |
| FOYU Pay | `foyu-pay-api``foyu-pay-worker` | https://foyu-pay-api.onrender.com |

The blueprint is `render.yaml` at the top of this repository. It deploys `main` on every merge.

## How the parts trust each other (nobody copies a key)
| Link | How |
|---|---|
| Bridge -> Magister | Magister's blueprint creates env group **`foyu-bridge-magister`** with a generated `MAGISTER_KEY_BRIDGE`, and gives that key one role in `MAGISTER_API_KEYS`: partner `foyu-bridge`, agent `did:foyu:agent:foyu-bridge`. Bridge's blueprint links the same group. |
| Magister's decisions -> Bridge | Bridge reads Magister's policy key from https://foyu-magister.onrender.com/.well-known/jwks.json (`MAGISTER_KEYS_URL`) and checks every decision token against `did:foyu:svc:magister#policy-1`. When Magister rotates its key, Bridge reads the JWKS again (at most once a minute). |
| Bridge -> FOYU Pay | Pay's blueprint creates env group **`foyu-bridge-pay`** with a generated `PAY_KEY_BRIDGE`, and gives it the caller `foyu-bridge` (charges and receipts only) in `PAY_API_KEYS`. |
| Bridge's own signing key | Derived from the generated `BRIDGE_SIGNING_KEY_SEED`. Its public key is at `/.well-known/jwks.json`. |

## First deploy (owner, about 5 minutes, no typing of secrets)
1. Make sure the matching pull requests in FOYU-MAGISTER and FOYU-PAY are merged. Their blueprints then create
   the groups `foyu-bridge-magister` and `foyu-bridge-pay` (Render > Blueprints > each one > the last sync says
   "succeeded"; Render > Env Groups lists both groups).
2. Render dashboard > **New** > **Blueprint**.
3. Pick the repository **foyu-bridge**. If it is not in the list, click **Configure GitHub** (Render's GitHub
   app) and give it access to `foyu-bridge`, then come back.
4. Render shows what it will create: web service `foyu-bridge` (Starter) and database `foyu-bridge-db`
   (Basic 256 MB), with their monthly prices. Nothing asks for a value. Click **Apply**.
5. Wait for the first deploy to go green (about 5 to 8 minutes; the image build runs the conformance report).

## Check it works
`https://foyu-bridge.onrender.com/healthz` answers `{"ok":true,"service":"bridge-edge","mode":"test"}`.
`https://foyu-bridge.onrender.com/bridge/v1/info` shows `"policy":"magister:http"`,
  `"payments":"pay:http"`, `"storage":"postgres"`, `"x402":"disabled"`.
`https://foyu-bridge.onrender.com/bridge/v1/health/downstream` shows `"auth":"ok"` for Magister and Pay and
  `"policyKey":"loaded"`. This makes read-only calls only; nothing is decided or placed.
- GitHub Actions > **staging-smoke** > Run workflow runs all of the above from outside Render.

## Monitoring
- Render restarts the service when `/healthz` fails.
- FOYU-MAGISTER's `uptime` workflow checks Bridge's health and its links every 15 minutes, next to Magister and
  Pay, and opens one `staging-down` issue when a check fails.
- Logs: Render > `foyu-bridge` > Logs (JSON lines; no personal data). `/metrics` needs `BRIDGE_METRICS_TOKEN`
  (Render > foyu-bridge > Environment; read it there, never paste it in chat).
- What to do for each alert: `docs/runbooks/`.

## Roll back
- Code: Render > `foyu-bridge` > Events > the last good deploy > **Rollback**. Or revert the pull request on
  GitHub; the blueprint redeploys `main`.
- Back to the labelled test doubles (Bridge stops calling Magister and Pay): Render > `foyu-bridge` >
  Environment > delete `MAGISTER_URL` and `PAY_URL` > Save. `/bridge/v1/info` then shows `test-double:*`.

## Known limits (honest)
- **Agent carts need a linked assistant.** A shopper links an assistant once in the FOYU app (see
  `docs/connected-assistants.md`). After that, Magister decides that assistant's orders under the shopper's own
  mandate. Orders below the shopper's no-ask amount are paid, and the rest wait for a Face ID approval in the app.
  An assistant that is not linked gets a link code, and no order is placed.
- **One instance only.** Rate limits are per process (owner-actions item 9).
- The MCP server and conformance service apps are not hosted separately: the edge already serves the MCP door;
  the conformance service is added for partner readiness (L4).

---
Source: https://foyu.ai/docs/bridge/hosting/render/
