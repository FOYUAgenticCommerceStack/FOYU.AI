<p align="center">
  <img src="docs/assets/brand/banner.png" alt="foyu.ai: the FOYU website and developer docs" width="100%">
</p>

<p align="center">
  <a href="https://github.com/FOYUAgenticCommerceStack/foyu.ai/actions/workflows/site-check.yml"><img src="https://github.com/FOYUAgenticCommerceStack/foyu.ai/actions/workflows/site-check.yml/badge.svg" alt="site-check"></a>
  <img src="https://img.shields.io/badge/hosted%20on-Netlify-5A358C" alt="Hosted on Netlify">
  <img src="https://img.shields.io/badge/crawler--ready-HTML-8A67C2" alt="Crawler-ready HTML">
</p>

<p align="center">
  <a href="https://foyu.ai"><b>foyu.ai</b></a> ·
  <a href="https://foyu.ai/docs"><b>Docs</b></a> ·
  <a href="https://foyu.ai/docs/mcp"><b>MCP setup</b></a> ·
  <a href="https://foyu.ai/docs/api"><b>API</b></a> ·
  <a href="SECURITY.md"><b>Security</b></a> ·
  <a href="CONTRIBUTING.md"><b>Contributing</b></a>
</p>

# foyu.ai

**foyu.ai is the website of FOYU, the shopping agent on your side: pages for shoppers, merchants, partners and developers, plus developer docs, published from this repository by Netlify, with the app and MCP addresses proxied to the FOYU app server.**

## What is here

| Path | What it serves |
|---|---|
| [`index.html`](index.html) | The site: Consumer, Merchant, Partner and Developer pages |
| [`docs/`](docs) | Developer docs at [foyu.ai/docs](https://foyu.ai/docs), [/docs/mcp](https://foyu.ai/docs/mcp) and [/docs/api](https://foyu.ai/docs/api) |
| [`business/`](business), `privacy.html`, `terms.html`, `cookies.html` | Policies for shoppers and for businesses |
| [`demo/`](demo) | Public demo pages, such as the demo store |
| [`gallery.html`](gallery.html) | Review gallery of the mockups |
| [`brand/`](brand), [`media/`](media) | Logos, favicons, icons, Pip, films, posters and product photos |
| [`llms.txt`](llms.txt), [`.well-known/`](.well-known) | Notes for AI agents and well-known files |
| [`netlify.toml`](netlify.toml) | Redirects, proxies and security headers |

## How search engines and AI agents read the site

The site is one page script, so crawlers that do not run JavaScript would see nothing. Netlify therefore runs a small build:

| File | What it does |
|---|---|
| [`scripts/build-pages.mjs`](scripts/build-pages.mjs) | Netlify build step. Writes `/`, `/business/merchants`, `/business/partners`, `/business/developers` with their own title, description, canonical, social card, schema.org data (FAQPage included) and the page text pre-drawn; moves the big script and styles to cached `/site/` files; writes `llms-full.txt` |
| [`prerender/snapshots.json`](prerender) | The pre-drawn text, refreshed by [`prerender.yml`](.github/workflows/prerender.yml) whenever `index.html` changes |
| [`prerender/seo.json`](prerender/seo.json) | Titles and descriptions per audience |
| [`robots.txt`](robots.txt), [`sitemap.xml`](sitemap.xml) | Search and AI crawlers welcome; apps and API left out |
| [`llms.txt`](llms.txt) | Notes for AI agents: the four MCP servers, the API, policies |
| [`.well-known/mcp/`](.well-known/mcp) | MCP server cards, served at each MCP address + `/server-card` |

## How the addresses fit together

```mermaid
flowchart LR
  U["Visitor or agent"] --> N["foyu.ai<br/>(Netlify, this repo)"]
  N -- "static pages" --> S["/, /docs, /docs/mcp, /docs/api"]
  N -- "proxy" --> A["FOYU app server<br/>/app · /merchants/app · /partners/app · /developers/app"]
  N -- "proxy" --> M["MCP servers<br/>/mcp · /merchants/mcp · /partners/mcp · /developers/mcp"]
```

`netlify.toml` proxies only to FOYU hosts.

## Run it locally

There is no build step. Serve the folder and open it in a browser:

```bash
npx serve .            # or: python3 -m http.server 8080
node scripts/check-site.mjs
```

## Deploy

Netlify publishes the repository root:

- Branch: `main`
- Build command: leave empty
- Publish directory: `.`

Every push to `main` redeploys foyu.ai. Pull requests get their own preview link.

## Checks

`node scripts/check-site.mjs` runs on every pull request (workflow `site-check`). It checks that every page parses, every local link has a file or a redirect, `netlify.toml` proxies only to FOYU hosts and keeps its security headers, nothing looks like a secret key, and no page claims live money. Every Monday the same workflow asks foyu.ai for each page and opens a `site-check` issue if one does not answer.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md), [GOVERNANCE.md](GOVERNANCE.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Help: [SUPPORT.md](SUPPORT.md).

## Security

Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md). Never in an issue.

---

<p align="center"><sub>Part of the <a href="https://github.com/FOYUAgenticCommerceStack">FOYU Agentic Commerce Stack</a></sub></p>

## Related repositories

| Repository | What it is |
|---|---|
| [foyu-openapi](https://github.com/FOYUAgenticCommerceStack/foyu-openapi) | The FOYU API in OpenAPI 3.1 |
| [foyu-typescript](https://github.com/FOYUAgenticCommerceStack/foyu-typescript), [foyu-python](https://github.com/FOYUAgenticCommerceStack/foyu-python) | API clients |
| [foyu-schemas](https://github.com/FOYUAgenticCommerceStack/foyu-schemas) | Data contracts |
| [foyu-agent-spec](https://github.com/FOYUAgenticCommerceStack/foyu-agent-spec) | Rules for FOYU agents and a run-record verifier |
| [foyu-examples](https://github.com/FOYUAgenticCommerceStack/foyu-examples) | MCP setup and code samples |
| [foyu-claude-plugin](https://github.com/FOYUAgenticCommerceStack/foyu-claude-plugin) | FOYU skills for Claude Code |
