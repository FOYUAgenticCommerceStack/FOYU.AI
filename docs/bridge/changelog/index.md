# Changelog

Every notable change to FOYU Bridge, newest first. Entries come from merged pull requests; each links to its pull request for the detail.

Early work landed as direct commits; those entries have no pull request link.

## Unreleased

- **Buy the same basket again.** The same basket from the same shopper and store is one order, however often it is sent. An agent can now buy it once more on purpose by naming the finished order, by its id or its confirmation number: the `FOYU-Repeat-Of` header at every door, `repeat_of` in the MCP tool, `repeatOf` in the A2A metadata. Retries of the repeat are still one order. An agent that sends the same basket under a new key gets its order back with a notice that says how.
- **A payment token FOYU Pay cannot charge is refused.** ACP and UCP checkout accepted tokens other than Stripe shared payment tokens, and MPP offered a `card` method; FOYU Pay left those tokens aside and charged the shopper's saved method. They are now refused with a reason, MPP offers `stripe` and `foyu` only, and the UCP and ACP pages list only the token that works. UCP checkout also refuses a credential it cannot read and a second token; it used to look at the first instrument only. A token sent before the checkout is completed is refused too, not lost. To pay with the saved method, send no token.
- **A payment token survives the wait for the shopper's yes.** When an order was held for approval, the agent's token was lost and FOYU Pay charged the shopper's saved method after the yes. Bridge now keeps the token until the order is placed or cancelled, then wipes it. A new token from the same agent while the order waits replaces the old one; another agent's token never pays it.
- ACP and UCP checkout: a Stripe shared payment token reaches FOYU Pay named as one, so FOYU Pay charges that token. It used to arrive without its kind, and FOYU Pay charged the shopper's saved method.
- The one-command stack (`node stack/quickstart.mjs`) now takes an order all the way: a shopper signs limits, an assistant orders, Magister decides, FOYU Pay's sandbox holds and takes the money, and the ledger adds up. It also tries what must fail: forged limits, a yes to another price, an order after the shopper's stop. Each run starts afresh, so `--no-start` is gone.
- The one-command stack (`node stack/quickstart.mjs`) runs FOYU Magister 1.0.0-rc.4 and FOYU Pay 1.1.0; it ran 1.0.0-rc.2 and 1.0.2.
- When FOYU ID cannot be reached, Bridge trusts the shopper keys it read last for five minutes, not without end. After that it takes no new link, limit or approval until FOYU ID answers. Orders inside limits signed before go on. What only stops something keeps working on the last keys Bridge read: disconnect, pause and decline.
- A slow database no longer holds up orders. The event log is written in batches, one statement each, and an order waits only for the events before its own.

- One version number: `BRIDGE_VERSION`, the discovery document, the agent card and `/metrics` say the released version, 0.3.0 (they said 0.8.0). A test holds it to `package.json`.
- New example `examples/own-assistant.mjs`: your own key signs in to your own Bridge over HTTP, then orders over ACP and A2A. The ACP, UCP and A2A pages show each request with its body and headers.
`docker compose up` takes other ports when 8080 and the rest are in use (`BRIDGE_PORT_HOST`, `MCP_PORT_HOST`, `CONFORMANCE_PORT_HOST` and the dashboards' own).
- Docs: every page is also plain Markdown, at the page's address plus `index.md`, for AI tools.
- Docs say how to ask for access to the repository, and the clone address is the organisation's current one.

## 0.3.0 (23 Dec 2026)

- Outside agents prove who they are. An agent gives its domain (`POST /bridge/v1/outside-agents`); Bridge reads its Web Bot Auth key directory and accepts only keys that signed the answer. A proven agent may look at products; it may bring orders only after FOYU's owner sets it `live`, and each order still goes to FOYU Magister. Proofs are renewed every day ([docs](https://foyu.ai/docs/bridge/outside-agents/)).
- The signed order file covers orders an outside assistant brings: `GET /bridge/v1/orders/{id}/file` and `POST /bridge/v1/orders/{id}/parts`. The assistant signs its own part with its own key, listed at `/.well-known/foyu-assistant-keys.json`; Bridge carries FOYU Pay's signed part to FOYU Magister. Contracts resynced with FOYU-POC.
- MPP door: two new payment methods next to `card`. `stripe` (draft-stripe-charge-00) takes a Stripe Shared Payment Token and hands it to FOYU Pay as `stripe_spt`, offered only with a `profile_test_` Stripe profile (`BRIDGE_MPP_STRIPE_PROFILE`). `foyu` is FOYU's own method for FOYU agents: no payment data, only the owner's passkey-signed mandate; Magister decides and FOYU Pay charges the method on file (`docs/protocols/mpp-foyu-method.md`).
- Releases ship an image: `release.yml` builds, smoke-tests and pushes `ghcr.io/foyuagenticcommercestack/foyu-bridge:<version>` with signed build provenance; the SBOM job no longer fails on a release; Scorecard reads a private repository.

## 0.2.0 (19 Dec 2026)

- Freeze sweep: the `@foyu/schemas` contracts copy resynced with FOYU-POC main 4ca4de3 (adds the Commerce Tools write request, payment cancel and Agent Store usage types; new pin `531b3f91…`, the same as FOYU-MAGISTER and FOYU-PAY); dependencies updated (Dependabot's minor and patch group; GitHub Actions checkout 7, setup-node 7, upload-artifact 7; one set of pins in every workflow); README screens from the live apps.
- Formal exactly-once model in Quint, client examples and a whole-stack quickstart (`node stack/quickstart.mjs`) (#39)
- Repo shell: agent, testing and release guides, bots, pinned actions, Buzz-layout README; clears the cross-spawn and minimatch alerts (#32)
- staging-smoke: skip the nightly order until its secret is set (#31)

## 0.1.0 (11 Dec 2026)

- Bring the repository to A2A-level presentation (#30)
- Key assistant links by (client, end user) (#29)
- Durable sessions and replay caches, delegation tokens at every door, order events to FOYU, honest platforms (#28)
- Link/pause on every mandate, no self-approval, PAN detector, no cross-agent viewers (#27)
- One check command, coverage floors, supply-chain scans, reviewer docs, status routes (#23)
- Secret scan: a made-up Stripe SPT id in a test tripped gitleaks; use the repo's test id
- Sbom workflow: CycloneDX SBOM on main and on every release
- Returns, exchanges and refunds over UCP (and ACP adjustments) through FOYU Pay
- Replay: rebuild an order's state from the event log alone
- Proof:exactly-once reports the approval path's counts and invariants I9, I10
- Pnpm verify runs every check and prints a pass/fail table; Makefile shortcuts
- Pnpm replay: replay equals live, from Postgres, a file or a fault schedule
- Pnpm proof:exactly-once: many seeded fault schedules over worker processes
- Pay status callback route: POST /bridge/v1/pay/status, signed by Pay's key
- Order path: exactly once under crashes, lost answers and races (6 bugs, failing tests first)
- MCP: _meta parsing runs inside the inbound guard (bug 8, found at 3,000 fuzz runs)
- Layout check: stop requiring codeql.yml (CodeQL runs through default setup)
- Fuzz every adapter's inbound parser; guard them so malformed input is a typed refusal
- Exactly-once harness drives the shopper-approval path; three approval bugs fixed
- Docs for outside review: AUDIT, ARCHITECTURE, SECURITY, CODEOWNERS, ADR index
- Coverage ratchet: vitest v8 coverage with thresholds in CI
- Conformance snapshot: a checked file of the FOYU suite results per adapter
- Conformance snapshot rewritten on 9a9f08b (clean tree): UCP order-returns cases
- Conformance snapshot rewritten on 1f3212b (clean tree)
- Codeql workflow: javascript-typescript analysis in git
- Bridge-edge: read-only conformance, version and readiness routes
- Agent risk signal to networks: Magister's signed risk claim on Visa TAP, Mastercard and Stripe SPT
- Resync contracts with FOYU-POC 06ff010 and pin the shared hash (#22)
- Use GitHub's CodeQL default setup, already on for this repo
- Load test: time the new order-store calls as database time, not adapter time
- Load test: count the wait for the event outbox as database time
- Docs: CodeQL runs through GitHub's default setup
- Listing feeds for Google and ChatGPT (#20)
- Outside agent to Magister and the Trust Profile 1.0 claim on every door (#19)
- Self-hosted store agents: registry, profile checks, owner review and ask
- Every assistant, one FOYU: platform connectors, checkout permissions, one weekly budget, pause all and history
- Hosted test setup for the first linked order: SGD sandbox stores and one test assistant (#17)
- Connected Assistants: link an outside assistant to a FOYU shopper once (#14)
- Staging smoke: report a missing value instead of crashing (#13)
- Host Bridge on Render in: blueprint, Magister key from its JWKS, generated keys, link check, staging smoke (#12)
- Trust gateway: the test double verifies its own tokens, so a second instance sharing it is not refused
- Trust Profile gateway v0.1 at the edge, evidence packs, and per-assistant weekly spend
- Tell Magister which carts were paid, and which mandate replaces one on new limits
- Staging smoke: print a failed check whose value is missing instead of crashing
- Magister client: send Bridge's catalogue category (a slug) per line, so a linked shopper's category scope can be checked
- Hosted test setup for the first linked order: SGD sandbox stores and one test assistant (public key only)
- Drop duplicate approval methods brought back by merging the old branch head
- Connected Assistants: the shopper's own list of links (GET /bridge/v1/links with a shopper proof)
- Connected Assistants: new limits for a live link replace its mandate (POST /bridge/v1/links/{id}/mandate)
- Connected Assistants: link an outside assistant to a FOYU shopper once; orders under the shopper's mandate
- Code scanning: unbiased link codes (randomInt) and no regex on the app address
- Code scanning: refuse a repeated proof header; only plain mandate ids reach Magister's URL
- Approval link: point at the app's assistant-order screen (not /approve, which expo-router mangles under /app)
- Host Bridge on Render in: blueprint, Magister key from its JWKS, generated keys, link check, staging smoke
- Trim trailing slashes without a regex (CodeQL polynomial regex)
- Remove local run reports committed by mistake
- Hardening: fuzzing, 540 injections, forgery and replay, rate limits, STRIDE, scans
- Operability: metrics, traces, alerts, dashboard, runbooks
- Six order doors, FOYU Pay UCP handler, attribution, A2A kit
- Postgres storage and real Magister and FOYU Pay clients
- Proof workflow, load test drains every intent and separates database time, vitest 4.1.12
- Final report with the full load result; load summary prints storage and database time
- Final report draft (load numbers come from the proof workflow)
- Load test, version drill, adapter owns A2A versions
- Six-door log, one-hour onboarding, what only the owner can do
- Image: apply Debian security updates in the runtime stage
- Drill probe signs in
- Drill probe script
- CI: raise rate limits for the official kits; drop npm and corepack from the runtime image
- Merchant reach: Shopify, WooCommerce and CSV onboarding, console, ACP feed
- Gate-1 adapters and the ACP and Visa TAP doors
- ACP, Stripe SPT, Visa TAP adapters and Verifiable Intent verifier
- Gate-0 adapters (MCP, A2A, UCP, AP2), the Universal Cart path and the order path
- Conformance harness, drift watcher, report endpoint
- Canonical model, shared primitives and mapping matrix
- Repository, rules, CI, Docker and guard
- Fix three CodeQL findings: encode npm package names fully, escape backslashes in the mapping matrix, drop a no-op replace in a test
- Fix CodeQL: linear HTML-to-text and id trimming in merchant importers
- CI: allow example tokens in vendored public specifications for gitleaks
- Bring M2-M4 to main and fix the two failing checks

---
Source: https://foyu.ai/docs/bridge/changelog/
