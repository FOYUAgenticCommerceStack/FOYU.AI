# ADR 0002: One canonical model, owned by @foyu/schemas

Status: accepted (25 Nov 2026)

## Context
Bridge speaks nine agent protocols. If services spoke them directly, every protocol change would ripple through the order path. The answer is one internal model with one adapter per protocol. Magister and FOYU Pay already share contracts through `@foyu/schemas` in the PoC repo (FOYU-POC).

## Decision
1. Bridge defines the canonical commerce model `canonical/1.0` in `packages/canonical/src/model.ts` and `model/` (TypeBox). JSON Schema files and TypeScript types are generated into `packages/canonical/schema/` by `pnpm canonical:generate`.
2. The model is proposed upstream to `@foyu/schemas` by pull request to FOYU-POC. Once merged and published, Bridge imports it from there. Until then the copy here is temporary, and `pnpm canonical:check` fails if it drifts from what the generator writes.
3. `packages/canonical/src/contracts.ts` is a verbatim copy of `schemas/src/contracts.ts` (FOYU-POC main at `af251df`). A test checks its hash. It is never edited on its own.
4. Canonical JSON, SHA-256 and Ed25519 signing match Magister and FOYU Pay byte for byte. The proof is `packages/canonical/test/vectors/magister-pay.json`, generated with their own code by `scripts/vectors/gen-magister-pay.ts`.
5. Text from stores, pages and agents is `UntrustedText`. The policy engine receives only `CartDecisionRequest`: identifiers, numbers and currency codes. `assertPolicySafe` enforces that.
6. A field with no canonical home travels as a registered typed extension (`packages/canonical/src/extensions.ts`). The share of extensions is measured per protocol in `docs/canonical/mapping-matrix.md` and must stay under 5%.
7. When the real Magister or FOYU Pay packages can't be installed (they are private), Bridge uses test doubles that implement the same contract. They are labelled "test double" in every log line and report.

## Consequences
- A protocol version change touches one adapter folder. If it needs more, the canonical model is wrong and is fixed upstream first.
- A new extension needs a reason in the registry and keeps the share under 5%.

---
Source: https://foyu.ai/docs/bridge/adr/0002-canonical-model/
