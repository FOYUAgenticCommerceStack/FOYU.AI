# RELEASING.md: foyu.ai

Netlify deploys `main` to foyu.ai. There are no versions; the CHANGELOG groups changes by date.

## Steps

1. Merge a pull request when `site-check.yml` is green.
2. Netlify runs `scripts/build-pages.mjs` and publishes.
3. Check the live pages; the scheduled `site-check.yml` run checks them again.

## Deprecation

A page that moves keeps a 301 redirect in `netlify.toml`.

## Who can release

Only the owner publishes releases. Coding agents prepare the pull request and the release notes.
