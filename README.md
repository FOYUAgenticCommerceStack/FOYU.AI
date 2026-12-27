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
  <a href="https://foyu.ai/docs/"><b>Docs</b></a> ·
  <a href="https://foyu.ai/docs/mcp/"><b>MCP setup</b></a> ·
  <a href="https://foyu.ai/docs/api/"><b>API</b></a> ·
  <a href="AGENTS.md"><b>For agents</b></a> ·
  <a href="TESTING.md"><b>Testing</b></a> ·
  <a href="RELEASING.md"><b>Releasing</b></a> ·
  <a href="SECURITY.md"><b>Security</b></a> ·
  <a href="CONTRIBUTING.md"><b>Contributing</b></a>
</p>

# foyu.ai

**foyu.ai is the website of FOYU, the shopping agent on your side: pages for shoppers, merchants, partners and developers, plus developer docs, published from this repository by Netlify, with the app and MCP addresses proxied to the FOYU app server.**

<p align="center"><img src="docs/assets/screenshots/hero.jpg" alt="foyu.ai" width="100%"></p>
<p align="center"><sub>The home page at foyu.ai.</sub></p>

## Where to find things

FOYU is one stack spread over several repositories. This one is in **bold**.

| Product | Repository | Where to use it |
|---|---|---|
| Shopper app | FOYU-POC (`surfaces/web`, `surfaces/mobile`) | [foyu.ai/app](https://foyu.ai/app), iPhone |
| Mini-Store | FOYU-POC (`surfaces/store-console`, `surfaces/store-agent`) | [foyu.ai/merchants/app](https://foyu.ai/merchants/app) |
| Mini-Program | FOYU-POC (`surfaces/mini-program-sdk`) | [foyu.ai/partners/app](https://foyu.ai/partners/app) |
| Developer Platform | FOYU-POC (`surfaces/dev-platform`) | [foyu.ai/developers/app](https://foyu.ai/developers/app) |
| FOYU Magister | FOYU-MAGISTER | [foyu.ai/docs/magister](https://foyu.ai/docs/magister/) |
| FOYU Pay | FOYU-PAY | [foyu.ai/docs/pay](https://foyu.ai/docs/pay/) |
| FOYU Bridge | FOYU-BRIDGE | [foyu.ai/docs/bridge](https://foyu.ai/docs/bridge/) |
| FOYU Trust | FOYU-TRUST | [foyu.ai/docs/trust](https://foyu.ai/docs/trust/) |
| FOYU Foundry | [FOYU-FOUNDRY](https://github.com/FOYUAgenticCommerceStack/FOYU-FOUNDRY) | [foyu.ai/docs/foundry](https://foyu.ai/docs/foundry/) |
| Website and developer docs | **foyu.ai** | [foyu.ai](https://foyu.ai), [foyu.ai/docs](https://foyu.ai/docs/) |
| FOYU for Claude Code | [foyu-claude-plugin](https://github.com/FOYUAgenticCommerceStack/foyu-claude-plugin) | `/plugin marketplace add FOYUAgenticCommerceStack/foyu-claude-plugin` |
| Open-source clients and contracts | [foyu-schemas](https://github.com/FOYUAgenticCommerceStack/foyu-schemas), [foyu-openapi](https://github.com/FOYUAgenticCommerceStack/foyu-openapi), [foyu-typescript](https://github.com/FOYUAgenticCommerceStack/foyu-typescript), [foyu-python](https://github.com/FOYUAgenticCommerceStack/foyu-python), [foyu-agent-spec](https://github.com/FOYUAgenticCommerceStack/foyu-agent-spec), [foyu-examples](https://github.com/FOYUAgenticCommerceStack/foyu-examples) | Apache-2.0 |

## What is here

| Path | What it serves |
|---|---|
| [`index.html`](index.html) | The site: Consumer, Merchant, Partner and Developer pages |
| [`docs/`](docs) | Developer docs at [foyu.ai/docs](https://foyu.ai/docs/), [/docs/mcp](https://foyu.ai/docs/mcp/) and [/docs/api](https://foyu.ai/docs/api/) |
| [`business/`](business), `privacy.html`, `terms.html`, `cookies.html` | Policies for shoppers and for businesses |
| [`gallery.html`](gallery.html) | Review gallery of the mockups |
| [`brand/`](brand), [`media/`](media) | Logos, favicons, icons, Pip, films, posters and product photos |
| [`llms.txt`](llms.txt), [`.well-known/`](.well-known) | Notes for AI agents and well-known files |
| [`netlify.toml`](netlify.toml) | Redirects, proxies and security headers |

## A look inside

| | |
|---|---|
| <img src="docs/assets/screenshots/inside-1.jpg" width="100%"><br>**For merchants: sell to shopping agents on your terms** | <img src="docs/assets/screenshots/inside-2.jpg" width="100%"><br>**The Agentic Mini-Store product page** |
| <img src="docs/assets/screenshots/inside-3.jpg" width="100%"><br>**Guides to agentic commerce** | <img src="docs/assets/screenshots/inside-4.jpg" width="100%"><br>**The FOYU Magister docs at foyu.ai/docs/magister** |

## Three short stories

**The re-order.** A household agent notices the coffee is running low and finds the usual bag at a better price. The order fits the limits the shopper signed, so it goes through without a tap, and the receipt lands in the app. Here, the site is where the shopper first learns what FOYU will and will not do.

**The new store.** A bakery owner opens a Mini-Store by talking to its store agent: products, prices, stock, delivery and terms. Once the merchant publishes, shoppers' agents can read the store. Here, the site is where the merchant starts.

**The partner shelf.** A bank shows a FOYU shelf inside its own app. Its customers' agents buy within the limits they signed, and every order is paid through the licensed partner. Here, the site is where the partner reads the docs.

## Works today and next

| Works today | Next |
|---|---|
| Pages for shoppers, businesses and developers; developer docs |  |
| llms.txt, sitemap and MCP server cards for AI agents |  |

What changed and when: [CHANGELOG.md](CHANGELOG.md).

## Getting started

**I want to use it.** Start at [foyu.ai](https://foyu.ai) and pick shopper, merchant, partner or developer. Assistants connect through FOYU's MCP servers: [foyu.ai/docs/mcp](https://foyu.ai/docs/mcp/).

**I want to build on it.** Read [foyu.ai/docs](https://foyu.ai/docs/) and the API reference at [foyu.ai/docs/api](https://foyu.ai/docs/api/). Building with Claude Code? Install [FOYU for Claude Code](https://github.com/FOYUAgenticCommerceStack/foyu-claude-plugin).

**I want to run it from source.**

There is no build step. Serve the folder and open it in a browser:

```bash
npx serve .            # or: python3 -m http.server 8080
node scripts/check-site.mjs
```

## Under the hood

<details>
<summary><b>How search engines and AI agents read the site</b></summary>

The site is one page script, so crawlers that do not run JavaScript would see nothing. Netlify therefore runs a small build:

| File | What it does |
|---|---|
| [`scripts/build-pages.mjs`](scripts/build-pages.mjs) | Netlify build step. Writes `/`, `/business/merchants`, `/business/partners`, `/business/developers` with their own title, description, canonical, social card, schema.org data (FAQPage included) and the page text pre-drawn; moves the big script and styles to cached `/site/` files; writes `llms-full.txt` |
| [`prerender/snapshots.json`](prerender) | The pre-drawn text, drawn by `node scripts/prerender.mjs`; [`prerender.yml`](.github/workflows/prerender.yml) fails when they are not what the pages show |
| [`prerender/seo.json`](prerender/seo.json) | Titles and descriptions per audience |
| [`robots.txt`](robots.txt), [`sitemap.xml`](sitemap.xml) | Search and AI crawlers welcome; apps and API left out |
| [`llms.txt`](llms.txt) | Notes for AI agents: the four MCP servers, the API, policies |
| [`.well-known/mcp/`](.well-known/mcp) | MCP server cards, served at each MCP address + `/server-card` |

</details>

<details>
<summary><b>How the addresses fit together</b></summary>

```mermaid
flowchart LR
  U["Visitor or agent"] --> N["foyu.ai<br/>(Netlify, this repo)"]
  N -- "static pages" --> S["/, /docs, /docs/mcp, /docs/api/"]
  N -- "proxy" --> A["FOYU app server<br/>/app · /merchants/app · /partners/app · /developers/app"]
  N -- "proxy" --> M["MCP servers<br/>/mcp · /merchants/mcp · /partners/mcp · /developers/mcp"]
```

`netlify.toml` proxies only to FOYU hosts.

</details>

<details>
<summary><b>Deploy</b></summary>

Netlify publishes the repository root:

- Branch: `main`
- Build command: leave empty
- Publish directory: `.`

Every push to `main` redeploys foyu.ai. Pull requests get their own preview link.

</details>

<details>
<summary><b>Checks</b></summary>

`node scripts/check-site.mjs` runs on every pull request (workflow `site-check`). It checks that every page parses, every local link has a file or a redirect, `netlify.toml` proxies only to FOYU hosts and keeps its security headers, nothing looks like a secret key, and no page claims live money. Every Monday the same workflow asks foyu.ai for each page and opens a `site-check` issue if one does not answer.

</details>

## What it is not

- The site does not run the apps. `/app` and the MCP addresses are proxied to the FOYU app server.
- Not a wallet and not a bank. FOYU never holds funds; a licensed partner moves the money (G1).
- Not an ad network. Rankings cannot be bought (G5).
- Not a warehouse or a courier. Stores keep their stock and their delivery (G7).

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md), [GOVERNANCE.md](GOVERNANCE.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Help: [SUPPORT.md](SUPPORT.md).

Coding agents: read [AGENTS.md](AGENTS.md) first.

## Security

Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md). Never in an issue.

## Related repositories

| Repository | What it is |
|---|---|
| [foyu-openapi](https://github.com/FOYUAgenticCommerceStack/foyu-openapi) | The FOYU API in OpenAPI 3.1 |
| [foyu-typescript](https://github.com/FOYUAgenticCommerceStack/foyu-typescript), [foyu-python](https://github.com/FOYUAgenticCommerceStack/foyu-python) | API clients |
| [foyu-schemas](https://github.com/FOYUAgenticCommerceStack/foyu-schemas) | Data contracts |
| [foyu-agent-spec](https://github.com/FOYUAgenticCommerceStack/foyu-agent-spec) | Rules for FOYU agents and a run-record verifier |
| [foyu-examples](https://github.com/FOYUAgenticCommerceStack/foyu-examples) | MCP setup and code samples |
| [foyu-claude-plugin](https://github.com/FOYUAgenticCommerceStack/foyu-claude-plugin) | FOYU skills for Claude Code |

---

<p align="center"><sub>Part of the <a href="https://github.com/FOYUAgenticCommerceStack">FOYU Agentic Commerce Stack</a></sub></p>
