# Examples

Assistants buy through FOYU Bridge, each over its own protocol. Each example starts its own Bridge, with built-in stand-ins for FOYU Magister and FOYU Pay, and prints `ok` or `FAIL` for what it proves.
Fictional demo stores; no real money moves. To run Bridge with the real Magister and Pay, see
[`stack/README.md`](https://foyu.ai/docs/bridge/quickstart/).

```bash
pnpm install && pnpm build
pnpm tsx examples/mcp-client.ts   # MCP: create_cart, place_order, retry with the same key
pnpm tsx examples/a2a-client.ts   # A2A: SendMessage with a cart and FOYU's extension
pnpm tsx examples/acp-client.ts   # ACP: checkout session, then complete with a payment token
node examples/own-assistant.mjs   # your own key, over real HTTP: sign in, then order over ACP and A2A
```

## Your own assistant on your own Bridge

`own-assistant.mjs` is the one to copy from: plain Node, no imports from this repository, and every request, header and
body written out. It starts a Bridge on port 7110 (`BRIDGE_PORT` changes it) and registers its own key there with
`BRIDGE_TEST_AGENTS`, a JSON list:

```json
[{
  "clientId": "test_my_assistant",
  "assistant": "mine",
  "displayName": "My assistant",
  "operator": "My company",
  "scopes": ["commerce.read", "commerce.order"],
  "publicKeyX": "<your Ed25519 public key, the JWK's x>"
}]
```

An id starts with `test_`, and Bridge refuses an entry that holds a private key.

| On this Bridge | Value |
|---|---|
| Store | `m_demo_grocer` |
| Products | `sku-oat-1l`, `sku-coffee-250` |
| Demo mandate | `mdt_demo_1`: up to 100.00 USD an order |

The demo mandate belongs to the stand-in, so no shopper has to link anything. With the real FOYU Magister a person links
your assistant first and signs the limits: [Connect an assistant](https://foyu.ai/docs/bridge/connected-assistants/).

## What each one proves

| Example | What it proves |
|---|---|
| `mcp-client.ts` | Bridge prices the cart from the store's catalogue; the order is placed only after the policy decision; a retry with the same key returns the same order; one payment. |
| `a2a-client.ts` | The cart part becomes a placed order; the same key in a new message gives the same order; one payment. |
| `acp-client.ts` | The checkout session completes with an order; a retried complete returns the same order; one payment. |
| `own-assistant.mjs` | Your own key signs in over HTTP; one order over ACP and one over A2A are placed; a retried complete returns the same order. |
| `edge.ts` | Shared set-up: the in-process Bridge, the demo agent that signs as itself, the `ok`/`FAIL` printer. |

## Checks

CI runs all four on every pull request (`.github/workflows/examples.yml`).

---
Source: https://foyu.ai/docs/bridge/examples/
