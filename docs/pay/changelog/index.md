# Changelog

Every notable change to FOYU Pay, newest first. Entries come from merged pull requests; each links to its pull request for the detail.

## Unreleased

- HitPay: a refund that is tried again after a lost answer is not made twice. FOYU Pay sends HitPay's `Idempotency-Key` and compares what HitPay says went back with its own books; when they differ it stops and sends nothing.
- In strict mode, the default, FOYU Pay does not start without `PAY_REVOCATIONS_URL`, the list of revoked mandates. It used to start and check none.

- Both client pages hold a complete first payment that runs as pasted, and CI runs it (`node scripts/guides.mjs`). The guides name the sandbox's two keys, say who can refund what, and show how to get an exchange's evidence.
`docker compose up` takes other ports when 8080 and the rest are in use (`PAY_PORT`, `EVIDENCE_PORT`, `CONSOLES_PORT` and more, listed in `docker-compose.yml`). `scripts/smoke.py` reads `FOYU_PAY_URL` and `FOYU_PAY_EVIDENCE_URL`, like the guides.
- Python clients: `verify_webhook` takes the raw body as bytes or text. A genuine delivery passed as bytes, which is what web frameworks hand over, was refused before.
- Docs: submitting dispute evidence needs `disputes:write`.
- Docs: every page is also plain Markdown, at the page's address plus `index.md`, for AI tools.
- Every guide has one runnable script (`examples/guides`), shown whole on its page: it makes new orders and new signed evidence on every run. CI runs them all (`node scripts/guides.mjs`). `node scripts/sandbox.mjs` starts Pay, the simulators and the webhook worker on one machine without Docker.
- The TypeScript clients are kept built with their types, so `npm install ./foyu-pay/sdk-public/typescript` works with no build step. CI installs it outside the repository, imports it and type-checks it.
- Docs say what was missing: an endpoint hears about its own key's charges, an exchange's replacement carries its own idempotency key and uses the same mandate, how to fold a ledger proof, and that a held charge is captured by a delivery proof, not in the merchant console.

## 1.1.0 (23 Dec 2026)

`GET /pay/v1/receipts/{id}/order-part`: FOYU Pay's own signed part of the order file, which says what was captured and given back for one order and one exact cart. It carries no fee lines, reasons or shopper id. A charge that names no order, such as one FOYU Bridge sends for an outside assistant, is filed under its policy decision's id.
- Docs site for foyu.ai/docs/pay: MkDocs Material from `docs/` (`mkdocs.yml`, `docs-site/`), REST reference generated from the OpenAPI file, SDK pages, CI job that builds it with `--strict`. Docs drop test-mode labels. Lifecycle diagrams draw guard semicolons as commas so Mermaid renders them.

## 1.0.3 (19 Dec 2026)

- Freeze sweep: dependencies updated (Dependabot's minor and patch groups; GitHub Actions checkout 7, setup-node 7, upload-artifact 7; one set of pins in every workflow); `openapi/README.md`, the API reference, is generated from `openapi/pay-v1.json` next to the SDKs, and CI fails if it is out of date (`pnpm docs:api`); README screens from the live apps.
- Formal ledger model in Quint and a posting-and-refund example (#61)
- Repo shell: agent, testing and release guides, bots, pinned actions, Buzz-layout README (#52)
- Docs: CHANGELOG for 0.3.0 and 1.0.0 (#49)

## 1.0.2 (17 Dec 2026)

- The release workflow publishes the packed tarball by its path (`./pack/*.tgz`). 1.0.1 was tagged but not published: npm read `pack/...tgz` as a GitHub repository. No code changes.

## 1.0.1 (17 Dec 2026)

- The package is published as `@foyuagenticcommercestack/pay` (and the SDK as `@foyuagenticcommercestack/pay-sdk`), matching the organisation's new name. 1.0.0 could not publish under the old scope. No code changes.

## 1.0.0 (11 Dec 2026)

- Brand: product logo from the official FOYU logo files (#48)
- Bring the repository to A2A-level presentation (#47)
- Record per-event Agent Store fees (#46)
- Pool member cart as a passkey ceiling; Pay pools marked unused (#45)
- Evidence after auth, tenant ledger, period budgets, revocation feed (#44)
- B2 reconciliation cases: nightly ledger vs Stripe test, one case per break (#41)
- One check command, coverage floors, supply-chain scans, reviewer docs, status routes (#40)
- Live readiness: E5 done with its evidence (#39)
- Sync contracts: Proposal.autoBuyEligible (#38)
- Contracts: resync the @foyu/schemas copy and pin its hash; test time limit (#37)
- Gateway-ready: Checkout.com, PayPal and HitPay adapters, routing by capability, gates per gateway (sandbox only) (#36)
- Mini-Store stores on Stripe TEST staging, and a dispute-drill store (refunds and disputes proof) (#35)
- Subscriptions: recurring mandates (#34)
- Agent payment tokens: Stripe shared payment token pays its one charge; network tokens wait for enrolment (#33)
- Pretend bank: agent tokens that pay only with FOYU's signed checkout permission (#32)
- Sandbox partner keeps its charges in Postgres when hosted (#31)
- Live-money readiness: go-live checklist and read-only readiness check ( stays on) (#30)
- Connected Assistants: trust FOYU Bridge's JWKS for Bridge's own agent key only (#29)
- Render: generated key for FOYU Bridge (charges and receipts only) (#28)
- Backup runbook: first real restore passed; restore without pasting a password (#27)
- Stripe cards: confirm without a return URL (found by the sandbox check) (#26)
- Step 4: family payments (child allowance, senior care) (#25)
- Step 3: staging uptime alert and the restore check (#24)
- Step 2: Stripe sandbox check (one real test order, nightly) (#23)
- New Idempotency-Key for the staging shopper (#22)
- Name alias for the Singapore test accounts (#21)
- Staging on Stripe (Pay sets up its test stores, shoppers and webhook) (#20)
- Staging merchants (Magister's demo stores) and a default sandbox customer (#19)
- Share Pay's app key with Magister (env group foyu-pay-link) (#18)
- Render blueprint for Pay staging (#17)
- Contracts: mirror PoC #26 (proof source and reference) and #22 (decideCart) (#16)
- Proof of finish (load, failover, reconciliation, Magister end to end, docs) (#15)
- Keys and hardening (signer with KMS slot and rotation, webhook secret rotation, fuzz and chaos, CI scans, STRIDE) (#14)
- Ledger at scale (partitions, retention, daily signed anchors, indexed reads, recon ageing) (#13)
- Reach: PayNow, ACH and SEPA, FX quote at 0.8%, x402 off, real-refusal failover (#12)
- Trust Score, dispute desk (#11)
- Result Dividend, Mandate Wallet, Price-Guard, Auto-Claims, Commerce Vault) (#10)
- Revenue engine (#9)
- Pay-on-Proof, merchant-initiated re-authorisation, pools (#8)
- OpenAPI 3.1 API, SDKs, four consoles and docker compose (#7)
- Zero custody (Stripe direct charges, Adyen split at authorisation, 1M-sequence property test) (#6)

## 0.3.0 (24 Nov 2026)

- FOYU Pay v0.3: first real version (durable, strict, web interface, two partners) (#5)

## 0.2.0 (24 Nov 2026)

- FOYU Pay v0.2: mandate check, decision tokens, partial refunds, disputes, payouts, receipts, webhooks, failover (#4)
- Build Pay core: splits, ledger partner adapters, reconciliation, kernel (#3)
- Add proprietary licence notice (#2)
- Starter: FOYU Pay skeleton (#1)

---
Source: https://foyu.ai/docs/pay/changelog/
