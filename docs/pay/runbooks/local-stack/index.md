# Runbook: run FOYU Pay on one machine

## With Docker (recommended)
1. Install Docker Desktop.
2. In the repository folder, run `cp .env.example .env`. The defaults use the local simulators, so no keys are needed.
3. Run `docker compose up --build`.
4. Open the consoles at http://localhost:3000. There is one each for merchant, partner, developer and shopper.
5. In the shopper console, press **See fees**, then **Approve and pay (test)**.
6. Then open the merchant console to see the charge. It is held until a signed delivery proof arrives (`node examples/guides/accept-a-payment.mjs` sends one); after that it can be refunded there.
7. Check everything works: `python3 scripts/smoke.py` should end with every step passed (26 of 26 at v1.0).
8. Stop the stack with `docker compose down`. Add `-v` to delete the database as well.

A port already in use? Set another one in front of the command: `PAY_PORT` (8080), `EVIDENCE_PORT` (8090),
`CONSOLES_PORT` (3000), `POSTGRES_PORT` (5432), `SIM_CONTROL_PORT` (12111), `SIM_STRIPE_HOST_PORT` (12112),
`SIM_ADYEN_HOST_PORT` (12113) or `OTLP_PORT` (4318). For example `PAY_PORT=8180 docker compose up --build`. The smoke test
and the guides read `FOYU_PAY_URL` and `FOYU_PAY_EVIDENCE_URL`.

## Without Docker
`pnpm build && node scripts/sandbox.mjs` starts the API, the simulators and the webhook worker in memory: enough for every
guide. For the consoles as well:

Run `pnpm install && pnpm build && scripts/local-stack.sh`. This runs the same services with an in-memory store.

## Using the real Stripe and Adyen test sandboxes instead of the simulator
You (the owner) put these in `.env`. Never commit them.
- **Stripe:** set `STRIPE_TEST_SECRET_KEY` to an `sk_test_` key, and set `STRIPE_API_BASE=https://api.stripe.com/v1`.
- **Adyen:**
  - set `ADYEN_TEST_API_KEY` and `ADYEN_MERCHANT_ACCOUNT`;
  - set `ADYEN_API_BASE=https://checkout-test.adyen.com/v71`;
  - set `ADYEN_HMAC_KEY_HEX`.
- **Connected accounts:** each merchant in `config/seed.json` needs its own connected account id (`acct_...`) and its Adyen balance account id (`BA...`).
- Live keys or live hosts make every service refuse to start. That is deliberate.

## What runs
| Service | What it does |
|---|---|
| postgres | instructions, ledger (append-only, hash-chained), idempotency keys, webhook outbox, evidence |
| pay-api | the API on:8080 (strict mode) |
| pay-worker-webhooks | delivers signed webhooks with retries |
| pay-worker-reconciliation | matches FOYU's records against the partner report every minute |
| pay-worker-holds | voids expired holds, flags re-authorisation |
| pay-worker-payouts | prepares the periodic statements |
| partner-sim | local stand-in for Stripe's and Adyen's test APIs |
| trust-sim | local stand-in for FOYU ID and FOYU Magister (signs mandates and decision tokens) |
| otel-collector | receives traces (OTLP/HTTP:4318) |
| consoles | merchant, partner, developer and shopper consoles on:3000 |

---
Source: https://foyu.ai/docs/pay/runbooks/local-stack/
