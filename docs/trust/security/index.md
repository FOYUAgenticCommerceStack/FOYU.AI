# Security policy

FOYU Trust is proprietary and runs in **test mode only**: no real money moves until a signed payments partner contract, counsel's sign-off and the owner's explicit go-ahead. FOYU Trust itself never moves money and never decides an order; orders go through FOYU Magister's policy engine and FOYU Pay.

## Reporting a vulnerability

Do not open a public issue or pull request. Report it privately to the code owner, @EdoardoFerrazzani (see `.github/CODEOWNERS`), through GitHub: a draft security advisory on this repository (Security > Advisories) if you have access, otherwise a direct message. Include the commit, the steps or test that shows the problem, and what an attacker gains. Please do not test against anything but your own local copy.

## Supported versions

Only the latest release tag and `main` get fixes. The package version is in `package.json`; releases are published to GitHub Packages by `.github/workflows/release.yml`.

## What is in scope

- The guard (`src/agent/guard.ts`): any way a model, store text, shopper text or another agent gets an action past it, widens a limit, approves, or moves money.
- Kill switches, approval cards, idempotency (the same slot running twice, a card acting twice).
- Signed run records (`src/proof.ts`): forging, editing or dropping a record so it still verifies.
- The open edges (`src/edges.ts`): an MCP tool or A2A card that lets an outsider approve, promote or widen anything.
- Secrets in the repository or its history.

The threat model is `docs/threat-model.md`.

## How the repo protects itself

| Control | Where |
|---|---|
| Secret scan of the full git history | `.github/workflows/gitleaks.yml` (gitleaks v8.30.1), plus GitHub secret scanning and push protection on the repo |
| Static analysis | CodeQL through GitHub default setup (Settings > Code security) |
| Software bill of materials | `.github/workflows/sbom.yml` (CycloneDX JSON, kept as a workflow artifact) |
| Every check in one command | `pnpm verify`, run by `.github/workflows/ci.yml` on every pull request |
| Safety evals with a hostile model | `node scripts/eval.mjs --adversary --gate`, in `pnpm verify` and `.github/workflows/evals.yml` |
| Pinned dependencies and actions | `pnpm-lock.yaml` installed with `--frozen-lockfile`; new workflow actions are pinned by commit |

## Secrets

Never commit secrets (CLAUDE.md rule 8). `.env` files are ignored by git; `.env.example` lists the names only. The engine reads its signing key from `FOYU_TRUST_SIGNING_KEY` in the host's secret settings; without it, it signs with a key made for that process and marks it `ephemeral`. The live evals read `ANTHROPIC_API_KEY` from GitHub Actions secrets.

---
Source: https://foyu.ai/docs/trust/security/
