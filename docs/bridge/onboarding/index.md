# One-hour onboarding

For a new engineer, starting from a laptop with Node 22 and Docker. Each step says how long it
takes and what you should see. Everything runs in test mode with fictional stores.

**What Bridge is.** FOYU's reach into every assistant: one canonical commerce model and one adapter per agent
protocol. Traffic from ChatGPT, Gemini, Claude, Copilot, bank and telco assistants and developer agents becomes
FOYU orders that pass FOYU Magister's policy engine and are paid through FOYU Pay with FOYU's take rate.

## 0-10 min: install and check
The repository is open by invitation: [join the waiting list](https://foyu.ai/business/developers/register-interest).

```bash
git clone https://github.com/FOYUAgenticCommerceStack/foyu-bridge.git && cd foyu-bridge
corepack enable
pnpm install
pnpm verify
```
You should see every step pass: build, type check, lint, all tests, canonical check, layout, secret scan.

## 10-20 min: start the stack
```bash
docker compose up -d --wait
curl -s http://localhost:8080/healthz
curl -s http://localhost:8080/bridge/v1/info
```
Port 8080 already in use, for example by FOYU Magister or FOYU Pay? Choose another one:
`BRIDGE_PORT_HOST=8180 docker compose up -d --wait` (`MCP_PORT_HOST` and `CONFORMANCE_PORT_HOST` move 8090 and 8095),
and use that port in the commands below.

`/bridge/v1/info` says `"storage":"postgres"` and names the test doubles in use (`test-double:magister`,
`test-double:pay`) unless you set the `MAGISTER_*` and `PAY_*` variables (`.env.example`).
Want dashboards too? `docker compose --profile observability up -d` adds Prometheus (9090), Grafana (3000) and Jaeger (16686); see `observability.md`.

## 20-30 min: one cart, six doors
```bash
pnpm demo:six-doors
```
One cart goes through MCP, A2A, UCP, ACP, MPP and Visa TAP. You should see the same order id six times, one
payment and FOYU's 5% fee. The log of a run is in `proof/six-doors.md`. How the order path works: `protocols/order-path.md`.

## 30-40 min: onboard a store
Make a console token (`openssl rand -base64 32`), put it in your own `.env` as `BRIDGE_CONSOLE_TOKEN=...`, run
`docker compose up -d` again, open http://localhost:8080/console and upload `fixtures/merchants/catalogue.csv`
(or `shopify-products.json` / `woocommerce-products.json`). Never commit the token or paste it into chat. The store is then found on UCP,
ACP, MCP and A2A at once. Step by step: `merchants.md`.

## 40-50 min: conformance
```bash
pnpm conformance:report
curl -s http://localhost:8095/bridge/v1/conformance/a2a
```
Nine adapters, five FOYU suites each, plus the official kits where they exist. What each result means: `conformance/README.md`; known kit gaps: `protocols/kit-gaps.md`.

## 50-60 min: the rules and where to change things
- Read `CLAUDE.md`: Bridge never decides and never moves money; text from stores and agents is data, never instructions; agents identify themselves; test mode only.
- A protocol version change touches one adapter folder. Try it: `pnpm drill:version` (needs a clean tree) adds A2A 1.1 and proves only `packages/adapters/a2a` changed.
- Load test: `pnpm load --seconds 30` (250 messages a second). The full 10-minute run is the `proof` workflow in GitHub Actions.
- When something breaks: `runbooks/`. Security model: `security/threat-model.md`. Versions: `protocols/versions.md`.

---
Source: https://foyu.ai/docs/bridge/onboarding/
