# TESTING.md: foyu.ai

How to run every check in this repository, what CI runs, and how to add a test.

## Before you start

Node 22. Any static file server works for a local look.

## Suites

| Suite | Where | How to run |
|---|---|---|
| Site checks | `scripts/check-site.mjs` | `node scripts/check-site.mjs`; `site-check.yml` |
| Prerender snapshots | `scripts/prerender.mjs` | `prerender.yml` |

## What CI runs

`site-check.yml` checks the static files on pull requests and the live site on a schedule; `prerender.yml` fails when the crawler snapshots are out of date (`node scripts/prerender.mjs` draws them).

Every pull request must pass the required checks before it merges. `scorecard.yml` scores the repository's supply-chain practices weekly (OpenSSF Scorecard).

## Coverage

This repository has no unit-test runner; the checks above are its gate.

## Adding a test

- Put it next to the suite it belongs to and name it for the behaviour, not the ticket.
- A bug fix starts with a test that fails without the fix.
- A safety rule (mandates only narrow, a model never sets `allow`, one decision funds one instruction, exactly once) gets a test that tries to break it.
- Tests never call live services or use live keys. Fixtures and simulators stand in.
