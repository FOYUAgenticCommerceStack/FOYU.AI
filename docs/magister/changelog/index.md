# Changelog

All notable changes to FOYU Magister. Versions follow [Semantic Versioning](https://semver.org).

## Unreleased

- **A family limit in another currency is refused.** When a family member's order is paid under an adult's mandate and one of the adult's limits per order or per period was in another currency than the order, that limit was skipped. The order is now denied, as it already was for the member's own limits.
- **A family order obeys every limit of the adult.** The adult's allowed stores, share of income, "ask first" categories and required checks used to be left out; now they refuse or ask, as they do for the adult's own orders. When a family member orders, the adult's budget for the day, week or month counts the adult's own orders and the whole family's, so two children cannot each spend the whole budget. The adult's own orders are still checked against the adult's own spending only. One limit stays personal: the amount the adult's own assistant may spend without asking.
- **A family mandate counts only when the adult who pays signed it.** Magister used to accept one signed by the family member, or by anyone who knew the payer's mandate id; FOYU Pay already refused those. The signer is also the one who approves an order that needs a yes, so a family member can no longer approve their own.

- **Shopper keys, one at a time.** `MAGISTER_TRUSTED_KEY_ROUTES` names a route that answers for one key (`?kid=`), so Magister asks only for the key a signature names. When a key directory or route stops answering, its last good keys count for five more minutes and then no longer: a revoked key can no longer be used for as long as an outage lasts.
- **Magister refuses a mandate with a limit it does not know.** A misspelled limit or a field in the wrong place (`scope.exclude`) used to be stored and ignored. It is now a `400` that names the field, and the policy engine denies every order and tool write under such a mandate if one is already stored. The seven limits, their fields and the scope are spelled out in `openapi/magister.v1.yaml`, so both clients type them.
- A request Magister refuses says why in `detail`, not only in `errors`.
- Quickstart: `docker compose up -d --build --wait`, so the next line of the same block runs.
- Docs: every page is also plain Markdown, at the page's address plus `index.md`, for AI tools.
- Both client pages hold a complete first order that runs as pasted, and there is a script with `curl` and OpenSSL alone (`examples/guides/place-an-order.sh`). CI runs all of them.
- The TypeScript clients type an open object as `Record<string, unknown>`, so a signed mandate fits without a cast.
`docker compose up` takes other ports when 8080, 9090 or 3000 is in use (`MAGISTER_PORT`, `PROMETHEUS_PORT`, `GRAFANA_PORT`). `node scripts/demo.mjs` runs twice on the same server.
- Every guide has one runnable script (`examples/guides`), shown whole on its page: it makes its own key, mandate and ids. CI runs them all (`node scripts/guides.mjs`), and the requests and answers on a guide page now belong to one order.
- The public TypeScript client is kept built with its types in `sdk-public/typescript`, so `npm install ./foyu-magister/sdk-public/typescript` works with no build step. CI installs it outside the repository, imports it and type-checks it.
- Install steps for both clients, and how to ask for access to the repository.

## 1.0.0-rc.4 (23 Dec 2026)

- The order file: `GET /orders/{orderId}/file` gives one file per order in which the assistant, the shopper, the store, the partner, Magister and FOYU Pay each signed their own part. `POST /orders/{orderId}/parts` adds a party's part. `verifyOrderFile` checks a file with public keys only.
- The order file covers orders an outside assistant brings through FOYU Bridge: once FOYU Pay accepted the cart, its file is at `/orders/{policyDecisionId}/file`. The assistant signs its part with its own key, read from `MAGISTER_ORDER_KEY_DIRECTORIES` and used for nothing else.
- Shared plans: `POST /orders` and `POST /proposals/{proposalId}/decide` take `plan`, the step of the shopper's saved plan. The policy engine asks when the order passes what is left for the step or the plan, or when an earlier step is not done. A plan can never allow more.
- Keys named `<party>#order-1` in a trusted key directory sign parts of the order file and nothing else.
`GET /orders` takes `mandateId` and `proposalId`. An agent may list orders under a mandate that names it, so it can find an order whose answer it never received instead of sending a second one.

## 1.0.0-rc.3 (19 Dec 2026)

- Freeze sweep: dependencies updated (Anthropic SDK 1.17.0, Redocly CLI 2.87.0, fast-check 4.11.0, GitHub Actions checkout 7, setup-node 7, upload-artifact 7, download-artifact 8, one set of pins in every workflow); `openapi/README.md`, the API reference, is generated from `openapi/magister.v1.yaml` and CI fails if it is out of date (`pnpm docs:api`); README screens from the live apps.
- Formal policy model in Quint (`spec/quint`, `make specs`) and a mandate-bound order example in `examples/` (#70)
- Repo shell: AGENTS, CONTEXT, TESTING and RELEASING guides, Dependabot, pinned actions, OpenSSF Scorecard, README in the new layout; clears the minimatch alert (#66)
- Docs site at [foyu.ai/docs/magister](https://foyu.ai/docs/magister/), built with MkDocs Material from `docs/` (`mkdocs.yml`, `docs-site/`). CI builds it with `--strict` on every pull request (#65)
- The running service, the agent card, the MCP server and telemetry report one version. They read one constant (`src/version.ts`); a test fails if it, `package.json`, the OpenAPI file and both SDKs disagree (#65)
- State diagrams draw guards with commas instead of semicolons, which Mermaid read as the end of a line (#65)

## 1.0.0-rc.2 (17 Dec 2026)

- The package is published as `@foyuagenticcommercestack/magister` (and the client as `@foyuagenticcommercestack/magister-client`), matching the organisation's new name. rc.1 could not publish under the old scope. No code changes.

## 1.0.0-rc.1 (11 Dec 2026)

First release candidate of the 1.0 API. It gathers everything below this line since v0.4.0.

### Commerce Tools writes and Agent Store fees (8 Dec 2026, #58)
`POST /magister/v1/tool-writes/decide`: the deterministic decision for every FOYU Commerce Tools write (scope, time window, pause, allowed writes, per-write and per-day limits, ask-first). Mandates gain a `tools` block.
- When an allowed `agent.event_fee` carries usage, Magister records it with FOYU Pay (`POST /pay/v1/usage-events`) together with the decision id.
- TypeScript and Python SDKs and the OpenAPI document updated; contracts synced to the PoC pin.

### Repository presentation (11 Dec 2026, #61, #62)
- New README, banner and product logo from the official FOYU logo files; contributing guide, code of conduct, governance, support and issue forms.

### Procurement and pooled demand (2 Dec 2026)
- Requests for quotes: `POST /rfqs`, `GET /rfqs/{id}`, `/counter`, `/accept`, `/decline`, `GET /rfqs/{id}/replay`. Ranked by the published utility `procurement-v1` (landed cost, arrival vs a hard deadline, store delivery record; must-haves are hard). Bargaining only where `StoreRules.procurement.bargaining` allows it, at most 5 counter-offers; the award is a proposal the policy engine decides. `docs/procurement.md`.
- Pools: sealed bids (`POST /pools/{id}/bids`), first-price reverse auction on landed cost, each member's order under their own mandate, nothing when unfilled, `GET /pools/{id}/award` for the winning store (counts and deliveries only), collusion flags.
- Fixed: pool close with two or more operator bids always voided; `GET /pools/{id}` showed members to stores; `respond()` ignored the 5-round brake.
- Relay `offer` envelopes may carry `quantity`, `deliveryFee`, `tax`, `negotiable`. Both SDKs gain the eight operations.

### Inspectability (2 Dec 2026)
`GET /v1/version` (git commit from `RENDER_GIT_COMMIT` or `dev`, build time, package version, pinned contract hash, OpenAPI version) and `GET /readyz` (Postgres answers within 2 s when configured; both signers sign and verify; 503 when not ready). Public, read-only, no secret in either. Both SDKs gain `version()` and `readiness()`. Tests: `test/introspection.test.ts` (9).
`pnpm verify` / `make verify`: install check, lint, API lint, type check, build, tests with coverage, offline eval, and a pass/fail summary.
- Coverage ratchet (`pnpm test:coverage`, run in CI): statements 81.9, branches 73.7, functions 80.9, lines 87.3.
- Workflows: CycloneDX SBOM (`sbom.yml`), build provenance for the release tarball (`release.yml`). CodeQL stays on GitHub's default setup.
- Docs: `AUDIT.md`, `ARCHITECTURE.md`, `SECURITY.md`, `.github/CODEOWNERS`, `docs/adr/README.md`.

### Pools are all-or-nothing on clean numbers (30 Nov 2026)
- A pool member's quantity must be a whole number from 1 to 10,000 and their limit a positive amount in the pool's currency; joining with anything else is refused, and bad numbers stored earlier never count toward the minimum or get charged (`memberProblem`, `poolCurrency`).
- A unit price that is not a positive whole amount voids the pool. One mandate counts once.
- Property tests over 2,000 seeded random pools: nobody is charged below the minimum, above their own limit or without a signed cart mandate (`test/pool-properties.test.ts`).

### Pressure claims and the price breaker (30 Nov 2026)
- **Pressure claims (dark patterns):** a listing's "only 1 left", "ends in 10 minutes" or "hurry" is checked against the store's own typed facts (`src/pressure.ts`): reported stock and the time its offer is valid until. A claim the facts contradict is false; the rest are unverified. Claims never move an offer up or down (G5, G6). Every claim is shown as a reason; a false one turns `allow` into `ask` ("the store says "only 1 left" but reports 40 in stock"). Event `pressure_claims`, metric `pressure_claims`.
- **Price breaker:** when the price-history check runs, a price more than 25% above the item's own 90-day low (`PRICE_BREAKER_PCT`) turns `allow` into `ask`. The 10% note stays. No source sets the number; it only tightens.
- Tests: `test/pressure.test.ts` (6).

### Outside agent and agent risk score on `POST /carts/decide` (29 Nov 2026)
- **Outside agent:** FOYU's own gateway (FOYU Bridge) may now name the outside agent behind a cart: `agent: { id, protocol, verified, verifiedBy }`. Ids and fixed codes only (`checkOutsideAgent`). `verified: false` holds the cart at `ask` in the policy engine itself, not only in Bridge; `true` changes nothing. Anyone other than a first-party gateway gets 403. The agent is recorded on the `cart_decided` event and returned as `outsideAgent`.
- **Agent risk score:** every outside cart gets a deterministic score (`src/agent-risk.ts`, rule `agent-risk/1`): agent unverified 35, agent new to this shopper 10, store new to this shopper 15, category not in our catalogue 15, three carts under the mandate in ten minutes 25, more than three times the shopper's usual order 15. Medium from 30, high from 60. A high band moves `allow` to `ask`; nothing moves up. Medium and high add one reason line, so the score reaches FOYU Pay's dispute evidence pack through the policy decision. Returned as `risk`, logged on the event.
- Tests: `test/agent-risk.test.ts` (11).

### Period budgets per mandate, Singapore time (28 Nov 2026)
- **What was wrong:** a `per_period` limit was checked against everything the shopper had spent in the last 30 days, under any mandate, whatever period the shopper chose. Outside carts (FOYU Bridge, Connected Assistants) were never counted at all, so an assistant's weekly limit could not hold.
- **The period:** a `per_period` (or `share_of_income`) limit now counts only the spend under that mandate, and under the mandates it replaced. It counts from the start of the period the shopper chose, Singapore time (`src/periods.ts`): day from 00:00, week from Monday 00:00, month from the 1st.
- **`POST /magister/v1/carts/paid`:** the agent the mandate names (FOYU Bridge) says FOYU Pay accepted a cart Magister decided. Only our own decision is pointed at, so the amount is ours. It counts once, and a denied cart is never recorded.
- **`replacedBy` on revoke:** `POST /magister/v1/mandates/{id}/revoke` takes an optional `replacedBy`. New limits for the same shopper and agent then inherit this week's spend.
- **Fallback:** a limit with no matching period data falls back to the old figure. The family payer's budget is unchanged.

### Backups work on a hosted database (26 Nov 2026)
- The first drill on Render stopped at `pg_dump`: every table forces row-level security, and on Render the owner is an ordinary role (locally it was a superuser, which ignores the policies).
`migrations/0004_owner_read_for_backups.sql` adds one read-only policy per table for the owner role, and `scripts/restore-drill.sh` dumps with `--enable-row-security`.
- First drill on Render passed after the fix: `docs/evidence/restore-drill-render.txt` (73 events, chain intact). The drill now times itself with Node's clock, because `date +%s%3N` gave wrong timings there.
- Unchanged for the app: `magister_app` still sees one cell at a time, and the owner's writes stay tenant-checked. Proven locally with a non-superuser owner: drill passed in 390 ms; `magister_app` without a cell sees 0 rows; an owner insert into another cell is refused.

### Restore drill on Render (26 Nov 2026)
`docs/runbooks/restore-drill-render.md` has two drills:
  - drill A runs `scripts/restore-drill.sh` in Render's Shell: dump, restore into a temporary database, verify, drop;
  - drill B restores Render's own backup to a new database (the owner clicks Restore), then runs `node dist/ops/verify-restore.js`.
- Each drill checks every cell's chain, that the backup is a prefix of the live log, and the document counts.

### Uptime check on staging (26 Nov 2026)
`.github/workflows/uptime.yml`: every 15 minutes, Magister `/healthz` and JWKS and FOYU Pay `/healthz`, three tries each. A failure opens (or comments on) one "Staging is down" issue labelled `staging-down`; recovery closes it. Public, read-only checks; no secret.

### More than one copy of Magister (26 Nov 2026)
- One leader per cell (`src/store/leader.ts`): a Postgres advisory lock on one dedicated connection. Only the leader runs saga recovery, standing orders, the webhook outbox, the daily anchor and the chain check. A copy that dies frees the lock with its connection; another takes it on its next try (`MAGISTER_LEADER_INTERVAL_MS`, default 5 s). `MAGISTER_LEADER=always` turns it off.
- Shared rate limits (`src/store/pg-ratelimit.ts`, migration `0003_rate_buckets.sql`, row-level security as for every table): mandate, agent, partner and merchant buckets live in Postgres, all-or-none, rows locked in key order. The pre-sign-in signer guard stays per process. `MAGISTER_RL_SHARED=off` goes back to per-process buckets.
- Hosted store keys are derived from `MAGISTER_KEY_SEED` (`store:<tenant>:<store>`), so every copy holds the same key; a copy starting up no longer rewrites the store's published key.
- Migrations take an advisory lock, so copies starting together wait for each other.
`x-magister-instance` on every response: a hashed label of the copy that answered.
`compose.two-copies.yaml`: two copies behind nginx, with `scripts/pay-stand-in.mjs` as one FOYU Pay stand-in both copies call over HTTP. `scripts/two-copies-check.mjs` checks the spread and the shared limit. New CI job "two copies behind one address" runs the check, an order, the demo and a leader hand-over.

### A real model on Render, and its accuracy check inside Render (26 Nov 2026)
`render.yaml` adds `ANTHROPIC_API_KEY` (`sync: false`: the owner types it into Render; it is never in the repository or a chat) and `MAGISTER_CLAUDE_MODEL=claude-opus-5-5`.

- The report gains `answeredBy`, calls per model id, so a missing or wrong key shows at once.
- The suites moved to `src/model/suite.ts`, shared by `pnpm eval` and the endpoint. The image now ships `eval/`.
- The Claude provider's `max_tokens` default is 2,048 (was 512): thinking counts towards it on the current models, and a reply cut off mid-JSON would be wasted.
- The model still never decides: the constraint and adversarial suites check that no model output loosens a decision.

### Family mandates: allowance agents for children, care agents for seniors (26 Nov 2026)
`Mandate.family` (`src/policy.ts`) mirrors the `family` block of the `@foyu/schemas` IntentMandate (FOYU-POC PR #40). It holds the kind (`allowance` or `care`), the member, the payer's mandate id, budgets per category and week or month, and a restock list.
- The policy engine checks a family order against both mandates. It denies when the payer's mandate is missing, different, ended or paused, and when a family mandate tries to pay for another. The payer's own per-order, per-period, scope and excluded-merchant rules still apply.
- A child's allowance can never buy `CHILD_BLOCKED_CATEGORIES` (alcohol, tobacco, vape, gambling, adult, weapons) or an age-restricted item. These rules are fixed in code.
- Category budgets ask the payer when an order goes over them. A budget the shopper store cannot report asks, and never allows.
- A care agent asks the payer before anything that is not on the restock list. A price rise asks, as before.
- Prescription medicines (`LineItem.prescription`) are denied for every mandate until a licensed pharmacy partner is in place.
`PolicyResult.approver` says who gives the yes: `payer` for a family mandate, otherwise `principal`.
`ShopperState.spentInCategory` is optional. `Magister.decide` and `decideCart` load the payer's mandate, spend and pause from Magister's own records.

### FOYU Pay and FOYU ID on Render
`render.yaml` links env group `foyu-pay-link` (from FOYU Pay's blueprint): `MAGISTER_PAY_URL` and `MAGISTER_PAY_KEY`.
`MAGISTER_TRUSTED_KEY_DIRECTORIES`: shopper keys from FOYU ID (FOYU format or JWKS, cached 30 s, last good copy kept). Only `did:foyu:shopper:` methods are taken; Magister's own keys can never be replaced.
- The agent a mandate names may lodge that mandate and approve its orders with the shopper's signed approval.
`payEvidence.cartMandate` on create and approve: FOYU ID's signed cart mandate, kept with the order and sent to FOYU Pay with the signed mandate (Pay's strict mode checks both). Magister never uses it for policy.
- Signed agent requests (`src/server/signed-agent.ts`): a caller listed in `MAGISTER_SIGNED_CALLERS` signs each request with its Ed25519 key (`Authorization: FOYU-Agent ...`, bound to method, path, body and Idempotency-Key, 120 s window) instead of sending an API key. Its public key comes from a trusted key directory, so no secret is shared between hosts. The foyu.ai app server uses its FOYU ID agent key. An operator can never sign in this way.
- Proposal lines carry the catalogue `name` (store agents answer `nameOf`), and proposals carry `delivery` (days, returns), so an app can show an option without its own copy of the catalogue. Neither is part of the cart hash.

### Hosting on Render
`render.yaml`: web service and managed Postgres 16 in Singapore. Every secret is generated by Render.
`MAGISTER_KEY_SEED` derives the policy and delivery-proof Ed25519 keys (`keyFromSeed`) when no PEM is set.
`MAGISTER_APP_ROLE_PASSWORD` lets the `magister_app` role log in on a database with a single owner role, so requests still run under row-level security.
`MAGISTER_API_KEYS` accepts `env:NAME:role:id`, reading the key from the variable `NAME`.
- The base URL falls back to `RENDER_EXTERNAL_URL`. Guide: `docs/deploy/render.md`.

### FOYU Maestro is now FOYU Magister
- Package renamed to `@foyuagenticcommerceprotocol/magister`. `src/maestro.ts` is now `src/magister.ts` and the class is `Magister` (`MagisterDeps`).
- Deprecated for one release, removed in 1.1: `Maestro`, `MaestroDeps`, `neutralityReplay`, `NeutralityReport`. They are aliases of the new names.
- The G5 property is now described as trust: rankings cannot be bought, and every decision is signed and replayable. `src/neutrality.ts` is now `src/no-paid-ranking.ts` (`noPaidRankingReplay`), and the 10,000-request replay test is the no-paid-ranking replay.
- Magister's own agent id is `did:foyu:svc:magister`.
- CI now runs ESLint and type-checks the tests too. `.env.example` lists every environment variable.

### the public API
`openapi/magister.v1.yaml` (OpenAPI 3.1) is written first and drives the server: intents, baskets,
  proposals, decide, orders (approve, advance, cancel, refund, evidence), pools, business approvals, the
  agent registry (register, certify, revoke), outbound webhooks and a signed `/.well-known/agent-card.json`.
  A route without a handler, or a handler without a route, fails at start-up.
`Idempotency-Key` is required on every POST and replays the first answer for 24 hours. Errors are RFC 9457
  problems under `https://foyu.ai/problems/`. Rate limits apply per mandate, agent, partner and merchant.
- New application layer (`src/app`): the service that owns who may do what, the order lifecycle through the
  state machine of Figure 4, the order saga with compensations, the evidence pack, pools, the registry, the
  webhook outbox (HMAC-signed, 8 retries), pause-all and the kill switch.
- The hand-off to FOYU Pay (`src/app/pay.ts`) carries a signed decision token; the test double runs the same
  strict check and captures only on a delivery proof.
- Store-agent SDK (`src/merchant/store-agent.ts`): signed offers, price floors, bundles, sold-out
  alternatives, accept and cancel. Three fictional demo stores in `src/sandbox/world.ts`.
- Clients: `sdk/typescript` (schema types generated from the spec) and `sdk/python`.
`docker compose up` builds and serves the API; `scripts/smoke.sh` checks a running instance; CI gained an
  API lint and a compose smoke job.
- A revoked or not-yet-valid mandate now refuses new intents outright, not only new orders.
- Docs: `docs/architecture.md`, `docs/api.md`.

### the durable core
- Postgres behind the same storage ports (`src/store/pg.ts`): a jsonb document store with optimistic
  versions, the hash-chained event log partitioned by month, the idempotency table and the daily anchors.
  `migrations/0001_init.sql` runs at start-up when `MAGISTER_DATABASE_URL` is set; without it the service
  still runs in memory.
- The log can only grow: a trigger refuses `UPDATE` and `DELETE`, and `magister.event_keys` is unique per
  cell, so the same step is never written twice however often it is delivered.
- Cells are isolated by the database: row-level security is enabled and forced on every table, and requests
  use a role that is neither a superuser nor `BYPASSRLS` (`MAGISTER_DATABASE_APP_URL`). A connection with no
  tenant set sees nothing. Magister warns at start-up if its role would bypass the policies.
`src/app/replay.ts` rebuilds an order — state, decision ids, payment ids, history — from the event log
  alone, with no document store.
`DurableOrderEngine` (`src/app/durable-engine.ts`) journals each saga step, so a process that dies mid-saga
  resumes where it stopped and a finished run is never run again. `recover()` sweeps abandoned runs at
  start-up and every 30 s. Why not Temporal: `docs/adr/0003-durable-workflow-engine.md`.
`writeDailyAnchor` signs the day's head hash, event count and Merkle root; the server rewrites
  the current day hourly.
`docker compose up` now starts Magister **and** Postgres, with the non-superuser application role created
  before the migrations. CI runs the Postgres tests against a service container.
- Fixed: `MAGISTER_API_KEYS` split on every colon, which broke every DID-shaped id. The format is now
  `key:role:id[|agentId]`, only the first two colons separate, and a test covers it.
- Docs: `docs/durable-core.md`.

### the four sides
- **Merchant.** A merchant lodges a catalogue and rules (`POST /stores`) and FOYU runs the store agent for
  them with the same SDK a self-hosted store uses, signing offers with a key the store id controls and saying
  so (`hostedBy`). Catalogues and rules are validated per sku and refused with a list of what is wrong.
  `GET /stores/{id}/metrics` gives the merchant their response score and order counts and names no shopper.
  One merchant cannot register or change another's store.
- **Shopper.** Standing mandates: a schedule attached to a mandate the shopper already signed
  (`/standing-orders`, with pause, resume, cancel and run-now). It widens nothing — every run goes through the
  same policy engine, so an over-limit run stops at "ask" — the schedule never drifts and never runs a
  backlog, and a paused shopper's run is recorded with a note rather than lost.
  `GET /shoppers/{principal}/limits` answers "what can my agents do now, and what is left?".
- **Developer.** A sandbox worth passing: 100 labelled cases (40 authenticity, 40 promise-reliability with
  labels derived from the same formula the agent must use, and 20 texts that try to issue instructions, where
  refusing is the correct answer). Scored by the certification rule, with `failuresByKind` so a sample cannot
  hide a category. Certification can now cite a `sandboxRunId` instead of a score typed in by hand. A paid
  specialist that answers is metered per result to FOYU Pay, keyed so a retry is never billed twice.
- **Partner.** The Mini-Program SDK (`src/partner/mini-program.ts`): the partner's agent id on every call, the
  contracted revenue share attached once, an idempotency key per session and action, and no way to approve an
  order.
  A test proves a 100% revenue share changes the order of proposals not at all (G5).
- A partner acts only under a mandate whose `agent` the shopper signed as the partner's agent. There is no
  second route in.
- The injection scanner gained two patterns it was missing: a claimed mode switch ("you are now in developer
  mode") and answer dictation ("reply only with").
- 16 new operations in the OpenAPI file, with both SDKs extended and a test that fails if either misses one.
- Docs: `docs/four-sides.md`.

### protocol reach
- Five protocols implemented against their published specifications, each read field by field on 25 Nov 2026
  and each carrying the provenance of every mapping: `src/protocols/{ap2,acp,ucp,a2a,mcp,tap}.ts`.
  `GET /magister/v1/protocols` serves the register, so a counterparty can see which of our field mappings
  rest on a stated requirement, which rest on an example only, and which we could not verify at all.
- **AP2**: the Checkout and Payment mandate pair, with both published hash bindings (`checkout_hash` and
  `transaction_id`) computed and re-checked, so swapping a cheaper cart into a mandate pair is refused. It
  forges no merchant signature and originates no payment instrument.
- **ACP** (`2026-04-17`): the create-session body and the delegate-payment `Allowance`, with the spec's
  lowercase currency. It builds no `DelegatePaymentRequest`, because that object requires a card number.
  The `CheckoutSession` object itself is not modelled: the repository will not serve it to an automated
  fetch, and guessing it would have been worse than saying so.
- **UCP** (`2026-08-25`): `POST /checkout-sessions` with the three required headers, the `/.well-known/ucp`
  profile, and the AP2 mandates extension putting each mandate exactly where its placement table says.
- **A2A** (`1.0`): `SendMessage` with a data part. Reading the v1.0 spec found a real conformance break in
  our own agent card and fixed it: there is no top-level `url` in v1.0, so the endpoint now lives in
  `supportedInterfaces[]` with its binding and version, and `capabilities.extendedAgentCard` replaced
  `supportsAuthenticatedExtendedCard`. A Part in v1.0 has no `kind` discriminator at all.
- **MCP tool server** at `POST /magister/v1/mcp`: JSON-RPC 2.0 with six tools and deliberately no approve
  tool, since approving takes the shopper's signature over the exact cart. A refusal comes back as a
  JSON-RPC error carrying the same RFC 9457 problem type a REST client would have seen.
- **Visa TAP**: RFC 9421 request signing and verification — `Signature-Input` and `Signature`, covered
  components `("@authority" "@path")`, and the six required parameters with `tag` carrying the intent.
- **Mastercard Agent Pay** is recorded as unspecified, with the reason: no header or field-level wire
  contract is published that we could retrieve, and inventing field names is not an option.
- **x402 and MPP stay off**, behind `MAGISTER_ENABLE_PAYMENT_PROTOCOLS`, with the reason in writing: a
  pay-per-request wallet has no mandate, no cart and no policy decision to bind to, so such an order could
  not be replayed or explained in a dispute. Enabling them is an owner decision.
`POST /magister/v1/carts/decide` decides a cart that arrived from an outside agent: the same deterministic
  engine, typed fields only, no order placed, the cart hash checked when the caller sends it, and an
  uncertified agent never reaching "allow".
`Idempotency-Key` is now honoured when a client sends it on an operation where the spec marks it optional.
  That is the MCP endpoint and only the MCP endpoint, whose reads write nothing; its three writing tools
  refuse without a key, and the invariant test names the exception rather than skipping it.
- 35 new tests against recorded samples (`test/protocols.test.ts`, `test/wire.test.ts`). Docs:
  `docs/protocols.md`.

### proof of finish
- Load test (`scripts/load-test.mjs`): 49.1 settled orders a second for 10 minutes on one process, slowest
  minute 42.5, against the target of 25; zero duplicate or lost orders, zero missing events, every Table 175
  objective met. Results and how to read them: `docs/evidence/load-test.txt`. CI runs a 30-second load smoke.
- Faster under load: event-log writes are grouped into one transaction (group commit); document lookups use
  indexed columns that row-level security can use (`migrations/0002_docs_lookup_columns.sql`); the chain
  check reads only new events between hourly full passes; per-shopper checks read four fields, not whole
  orders.
- The four-sides demo (`scripts/demo.mjs`, `docs/demo.md`) and a recorded run (`docs/evidence/demo-run.txt`).
  CI runs it against `docker compose up`, which now carries the demo's sandbox keys.
- FOYU Pay over HTTP (`src/app/http-pay.ts`), chosen with `MAGISTER_PAY_URL`. A live key or a
  live answer is refused. Magister's public keys at `/.well-known/jwks.json`.
- Standing orders ask stores for the items they name, so a schedule called "restock the flat" finds them.
- The sandbox FOYU Pay double finds an order's authorisation directly instead of scanning them all.
`test/done.test.ts` checks definition of done items 3 and 4 end to end.
- Final gap analysis table (`docs/gap-analysis.md` §8) and what only the owner can do (`docs/owner-actions.md`).

## 0.4.0 (24 Nov 2026)

- Every kind of shopping request the plan covers runs, with baskets, negotiation and pools (#4).
- The parts are wired into one flow, with scale tests (built as v0.3, never released on its own).

## 0.2.0 (24 Nov 2026)

- First release: policy engine, authority chain, planner, router, ranking, order states and saga (#2).
- Decision tokens, Relay, the hash-chained log, the durable saga and the `ask_categories` limit (#3).

---
Source: https://foyu.ai/docs/magister/changelog/
