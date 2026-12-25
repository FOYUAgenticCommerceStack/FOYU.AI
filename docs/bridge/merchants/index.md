# Merchant reach: onboard a store once

FOYU Bridge is FOYU's reach into every assistant. A FOYU merchant uploads its catalogue one time. After that, agents can find the store through UCP, ACP, MCP and A2A. Every order still passes FOYU Magister's policy engine and is paid through FOYU Pay with FOYU's take rate.

**Test mode.** Nothing here is live with any assistant. An onboarded store gets a FOYU Pay *test* account reference (`acct_test_<id>`). It never takes a real payment until partners sign, counsel signs off and the owner gives the go-ahead.

## What you can upload
| Source | File | What is read |
|---|---|---|
| Shopify | The Admin REST `products.json` export (`{ "products": [...] }`) | Active products only. Each variant becomes an offer. `compare_at_price` becomes the list price. Stock is tracked only when Shopify manages it and does not sell past zero. |
| WooCommerce | The REST v3 products array | Published `simple` and `variable` products. Variations come from `variations_data`. Other product types are skipped and listed as issues. |
| CSV | A UTF-8 file with a header row | Columns: `sku`, `title`, `price` (required) and `stock`, `category`, `tags`, `description`, `image_url`, `product_id`, `option_name`, `option_value`. Rows with the same `product_id` become one product with several offers. |

Prices are decimals in the store currency (for example `18.00`). Bridge stores them as whole minor units (`1800`).

In test mode Bridge reads exported files only. It never calls a live Shopify or WooCommerce store. Pulling a catalogue straight from a store's API needs that merchant's own credentials, which only the owner can arrange.

## Safety rules applied on import
- **Store text is data, never instructions (G6).** HTML is stripped to plain text, scripts are removed, and every description is marked `untrusted`. Search matches only titles and tags. Descriptions never reach the policy engine.
- **Spreadsheet formulas are disarmed.** A cell that starts with `=`, `+` or `@` loses that sign, so a formula cannot run when someone opens an export later.
- **Bad rows are reported, not guessed.** A duplicate sku, a missing title or a price that is not a number is skipped and listed under `issues`. If no product can be imported, the upload is refused.
- **Limits.** Files up to 8 MB and 50,000 CSV rows. An agent can order at most 20 of one item per order.

## Onboard a store, step by step
1. Switch the console on. Make a token with `openssl rand -base64 32` and put it in your own `.env` file as `BRIDGE_CONSOLE_TOKEN=...` (Docker Compose reads it from there). Never commit it and never paste it into chat. Without a token the console API answers 503 and stays off.
2. Start the stack: `docker compose up`.
3. Open http://localhost:8080/console, paste your token, fill in the store name, country, currency, choose the source and pick the file.
4. Press **Onboard**. The page shows how many products and offers were imported, any issues, and the addresses where agents can now find the store.

The same thing works from the command line:
```bash
curl -s http://localhost:8080/bridge/v1/console/merchants \
  -H "authorization: Bearer $BRIDGE_CONSOLE_TOKEN" -H "content-type: application/json" \
  -d "{\"name\":\"Harbour Clay Studio\",\"country\":\"US\",\"currency\":\"USD\",\"source\":{\"type\":\"csv\",\"data\":$(jq -Rs . < fixtures/merchants/catalogue.csv)}}"
```

## Console API
All calls need `Authorization: Bearer <console token>`.

| Call | What it does |
|---|---|
| `POST /bridge/v1/console/merchants` | Onboards a store. Body: `name`, `country` (two letters), `currency` (three letters), optional `url` (https), `categories`, `shipsTo`, `supportEmail`, `returnsPolicy`, and `source` (`{ "type": "shopify" \| "woocommerce", "data": <json> }` or `{ "type": "csv", "data": "<text>" }`). Returns 201 with the summary. |
| `PUT /bridge/v1/console/merchants/{id}/catalogue` | Replaces the whole catalogue. Body: `{ "source": ... }`. Old skus stop being sold at once. |
| `GET /bridge/v1/console/merchants/{id}` | Shows the summary again. |

Each onboarding and each catalogue replacement writes an event (`merchant.onboarded`, `merchant.catalogue_replaced`) with an idempotency key.

## Where agents find the store
| Protocol | Address |
|---|---|
| UCP | `/m/{id}/.well-known/ucp`, checkout at `/ucp/{id}` |
| ACP | `/m/{id}/.well-known/acp.json`, checkout at `/acp/{id}`, product feed at `/acp/{id}/feed` |
| MCP | `/mcp`, tool `find_products` (all FOYU merchants) |
| A2A | `/.well-known/agent-card.json`, endpoint `/a2a` |

## Sample files
`fixtures/merchants/` holds one fictional store per format. The Shopify sample contains a planted instruction in a description, so the tests can prove it never reaches policy.

## Listing on Google and ChatGPT (test mode, 29 Nov 2026)
One onboarding also gives each store two listing feeds:

| Where | Feed | What it holds |
|---|---|---|
| Google AI Mode and Gemini (UCP checkout) | `/ucp/{merchant}/merchant-center.tsv` | Merchant Center product data; each item is marked for UCP checkout and its id is the store's sku |
| ChatGPT (OpenAI merchant programme, ACP) | `/acp/{merchant}/feed` | The ACP product feed |

`/ucp/{merchant}/merchant-center.json` and the console call `GET /bridge/v1/console/listings` show, per store, how many items Google can list and which were left out and why (`no_link`, `no_image`, `no_title`, `discontinued`, `id_too_long`). Prices come from the catalogue; descriptions are plain text with markup and scripts removed (G6).

Nothing is submitted yet. To go further the owner signs up a Google Merchant Center advanced account (one sub-account per store, pointed at the TSV feed) and OpenAI's merchant programme, then a thread wires the scheduled fetch. Orders that come back still pass FOYU Magister's policy engine and FOYU Pay, in test mode.

---
Source: https://foyu.ai/docs/bridge/merchants/
