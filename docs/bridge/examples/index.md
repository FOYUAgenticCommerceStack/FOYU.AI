# Examples

Three assistants buy through FOYU Bridge, each over its own protocol. Each example starts one Bridge in the same
process, with built-in stand-ins for FOYU Magister and FOYU Pay, and prints `ok` or `FAIL` for what it proves.
Fictional demo stores; no real money moves. To run Bridge with the real Magister and Pay, see
`stack/README.md`.

```bash
pnpm install && pnpm build
pnpm tsx examples/mcp-client.ts   # MCP: create_cart, place_order, retry with the same key
pnpm tsx examples/a2a-client.ts   # A2A: SendMessage with a cart and FOYU's extension
pnpm tsx examples/acp-client.ts   # ACP: checkout session, then complete with a payment token
```

| Example | What it proves |
|---|---|
| `mcp-client.ts` | Bridge prices the cart from the store's catalogue; the order is placed only after the policy decision; a retry with the same key returns the same order; one payment. |
| `a2a-client.ts` | The cart part becomes a placed order; the same key in a new message gives the same order; one payment. |
| `acp-client.ts` | The checkout session completes with an order; a retried complete returns the same order; one payment. |
| `edge.ts` | Shared set-up: the in-process Bridge, the demo agent that signs as itself, the `ok`/`FAIL` printer. |

CI runs all three on every pull request (`.github/workflows/examples.yml`).

---
Source: https://foyu.ai/docs/bridge/examples/
