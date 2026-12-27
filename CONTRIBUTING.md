# Contributing to foyu.ai website

Thank you for helping build FOYU. This guide explains how a change gets from an idea to `main`.

Issues and pull requests from anyone are welcome. Everything here is proprietary to FOYU (see [LICENSE](LICENSE) where present); by opening a pull request you agree that FOYU may use your contribution under the repository's terms.

## Before you start

- Read the [README](README.md). 
- **Plan first.** Open an issue with the *Feature request* or *Bug report* form, or write the plan at the top of your pull request. The owner says "go" before larger work starts.
- Project facts and the status of every component live in FOYU-POC: `docs/project-knowledge.md` and `docs/stack-status.md`.

## Ground rules

These are not style preferences. A pull request that breaks one is not merged.

1. No page claims a feature or a payment flow that is not live on foyu.ai.
2. `netlify.toml` proxies only to FOYU hosts and keeps its security headers.
3. Every local link must resolve to a file or a redirect.
4. Copy is checked with the `foyu-claim-guard` skill: never claim something that is not built or not live.
5. Never commit a key or token; `scripts/check-site.mjs` fails on anything that looks like one.

## Workflow

1. Branch from `main` (`feat/<short-name>`, `fix/<short-name>`; Claude sessions use `claude/<name>`).
2. Make the change with its tests. Fix the cause, not the test: never skip or weaken a test to get green.
3. Run `node scripts/check-site.mjs` and fix what it reports.
4. Open a pull request. The template asks what changed, how you tested it and which guardrails you checked.
5. CI must be green and a code owner (see [`.github/CODEOWNERS`](.github/CODEOWNERS)) must approve, unless the owner has delegated merging.
6. Squash-merge with a clear title. Every merge to `main` deploys to foyu.ai through Netlify; pull requests get a preview link.

## Commit messages and pull request titles

Short, imperative and specific: `Refuse a refund above the captured amount`, not `fix stuff`. Reference the issue (`#123`) when there is one.

## Writing style

Plain words and short sentences. Cite FOYU volumes with the printed and the PDF page (for example *Vol II §6, p.36 / PDF 38*). State only what is built and tested; label anything else as planned.

## Security

Never report a vulnerability in an issue or a pull request: follow [SECURITY.md](SECURITY.md). Never commit a secret. Document every new variable in `.env.example` (where the repository has one); real values live in the provider's settings, typed by the owner.

## Code of conduct

Everyone who works here follows our [Code of Conduct](CODE_OF_CONDUCT.md).

Questions: see [SUPPORT.md](SUPPORT.md) or open a [discussion issue](https://github.com/FOYUAgenticCommerceStack/foyu.ai/issues/new/choose).
