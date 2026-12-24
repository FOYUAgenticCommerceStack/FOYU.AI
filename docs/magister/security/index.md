# Security policy

FOYU Magister is proprietary. No payment key for real money exists in this repository or in the staging service, and
`HttpPay` refuses a live key and any FOYU Pay answer that says `livemode: true`
(`src/app/http-pay.ts`). Real money needs a signed partner contract, counsel's sign-off and the owner's explicit
go-ahead (`docs/owner-actions.md`).

## Reporting a vulnerability

- Do not open a public issue, pull request or discussion about it.
- Use GitHub's private reporting for this repository (Security > Report a vulnerability) if it is offered to you.
  If it is not, contact the code owner, @EdoardoFerrazzani, through GitHub and ask for a private channel.
- Say what you found, how to reproduce it against a local `docker compose up`, and what you think it
  lets an attacker do. Do not test against https://foyu-magister.onrender.com beyond read-only public routes
  (`/healthz`, `/readyz`, `/v1/version`, `/.well-known/*`, `/magister/v1/protocols`).
- Never send real card numbers, bank details, passwords or live keys. None are needed to show a defect here.

No response time is promised yet; the owner is a single person (`.github/CODEOWNERS`).

## Supported versions

Only the latest commit on `main` and the latest `v*` tag are fixed. Older tags are not patched.

## What is already in place

| Control | Where |
|---|---|
| STRIDE threat model, each threat mapped to code and test, residual risk listed | `docs/threat-model.md` |
| Red-team suites: listing injection, decision steering, replay, runaway agents, webhook SSRF, fuzzing of every operation | `test/redteam/` |
| Known vulnerabilities in any dependency fail CI (`pnpm audit --audit-level=moderate`) | `.github/workflows/ci.yml`, job `security` |
| Copyleft or unknown licences fail CI | `scripts/licence-check.mjs` |
| Secret scan of every commit (gitleaks, pinned image) | `.github/workflows/ci.yml`, job `security` |
| CodeQL static analysis (javascript-typescript, actions, python) | GitHub default setup (Settings > Code security) |
| CycloneDX SBOM on every push to `main` and on every release | `.github/workflows/sbom.yml` |
| Build provenance attestation for the release tarball | `.github/workflows/release.yml` |
| No personal data in traces, metrics or logs | `src/telemetry/redact.ts`, `test/telemetry.test.ts` |
| Row-level security keeps one connection to one cell | `migrations/`, `test/pg.test.ts` (runs in CI with Postgres) |
| Public introspection routes return no secret | `src/app/introspection.ts`, `test/introspection.test.ts` |

## Secrets

Never commit a secret (`CLAUDE.md` rule 8). `.env` and `.env.*` are ignored except `.env.example`, which holds
names and empty values only. Signing keys come from the environment (`MAGISTER_KEY_SEED` or PEM variables);
without them each process makes throwaway keys. API keys are stored as SHA-256 hashes only (`src/server/app.ts`).
The demo API keys in `src/sandbox/world.ts` and `compose.yaml` (`test_*`) are fictional sandbox values and open
nothing outside a local or test deployment.

---
Source: https://foyu.ai/docs/magister/security/
