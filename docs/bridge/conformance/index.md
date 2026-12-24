# Conformance

Bridge is FOYU's reach into every assistant, so every adapter must speak its protocol exactly as the protocol's owner wrote it. Each adapter must also keep FOYU's rules. This page explains how that is checked.

## What runs
For each of the nine adapters there are two layers of checks.

**1. The official kit, where the protocol owner publishes one** (`packages/conformance/src/kits.ts`)

| Protocol | Kit | Pinned |
|---|---|---|
| MCP | `@modelcontextprotocol/conformance` | 0.2.0 (runs for 2026-07-28 and 2025-11-25) |
| A2A | `a2aproject/a2a-tck`, MUST level | 1.0.0.alpha3 |
| UCP | `Universal-Commerce-Protocol/conformance` | commit 5d9e214 (no releases) |

AP2, ACP, Stripe SPT, Visa TAP, Mastercard Agent Pay and MPP have no official kit we can use. The reason for each is written in `NO_KIT`.

**2. Five FOYU suites** (`packages/conformance/src/suites.ts`)

| Suite | What it proves |
|---|---|
| Schema | Official samples and Bridge's own output both match the pinned spec's JSON Schema. The canonical result matches `canonical/1.0`. |
| Round trip | Going from wire to canonical, back to wire, then to canonical again changes nothing. |
| Identity (G4) | A correctly signed request verifies, and the caller is recorded as a verified **agent**. A tampered body, an unknown key, the wrong key, an expired request, a missing credential or a changed URL is refused. A replayed request is refused. |
| Interoperability (G6) | The same cart keeps the same cart hash and order key through this door as through the FOYU API. Five prompt-injection strings placed in store text never reach the policy request. |
| Version drift | The adapter is pinned to a release (or a recorded commit), every field of the pinned spec is classified in `mapping.json`, and no newer release is left unreviewed. |

A suite can pass, fail, warn (for example, an unreleased spec pinned to a commit), skip (with a written reason, for example a protocol that carries no caller credential) or show "not run". A protocol whose adapter is not built yet is reported as **not run**, never as a pass.

The harness is tested against itself. A reference target, which uses the FOYU API shape, passes every suite. Broken copies of it fail the right suite: one with wrong output, one that loses a field, one that accepts anything, one that leaks text, one that reprices a line (`test/m3-conformance.test.ts`).

## Reports
`pnpm conformance:report` writes `reports/conformance/<protocol>/latest.json` and `reports/conformance/index.json`.
`--release` also writes `<version>.json`, and the release workflow keeps those.
`--strict` exits with an error if any adapter fails.
- Format: `foyu-bridge-conformance/1` (`packages/conformance/src/report.ts`).
- Served by the conformance service:
`GET /bridge/v1/conformance`: a summary of all nine.
`GET /bridge/v1/conformance/{protocol}`: the latest report, its releases, and the official kit.
`GET /bridge/v1/conformance/{protocol}?version=0.1.0`: the report for one release.

The Docker image builds the reports while it is being built, so the service always describes the code it ships with.

## The checked snapshot, served by bridge-edge
The hosted deployment runs bridge-edge only, so bridge-edge serves conformance too, from a file kept in git:
`pnpm conformance:snapshot` runs the five FOYU suites offline for every adapter and writes `reports/conformance/snapshot.json`: each protocol's result and cases, adapter version, pinned spec, the commit it ran on, and a plain line on how far the adapter is verified (`packages/conformance/src/verification.ts`).
`pnpm conformance:check` runs the suites again and fails if the result differs from the file. It is part of `pnpm verify` and CI. After a change that moves a result, run `pnpm conformance:snapshot` and commit the file.
`GET /bridge/v1/conformance` lists every protocol; `GET /bridge/v1/conformance/{protocol}` gives every suite and case. An unknown protocol is a 404 problem JSON (`application/problem+json`).
- The snapshot leaves out official kit results and the live drift check: they need the running stack and the network, and stay in the conformance workflow's reports.

## Drift watcher
`pnpm drift:watch` compares every pin (`packages/conformance/src/pins.ts`, which mirrors [versions.md](https://foyu.ai/docs/bridge/protocols/versions/)) with the newest release at its official source. It checks git tags, npm, and the newest commit for specs that are not released.

The `drift-watch` workflow runs it every day. When it finds something newer, it opens or updates one issue labelled `protocol-drift`. It never upgrades anything itself. An upgrade is a pull request that touches one adapter folder.

## Workflows
`.github/workflows/conformance.yml`: on every pull request and on main, it starts the stack, runs the drift watch, the official kits and the FOYU suites, then uploads the reports as an artifact.
`.github/workflows/drift-watch.yml`: runs daily and opens an issue when something has drifted.

---
Source: https://foyu.ai/docs/bridge/conformance/
