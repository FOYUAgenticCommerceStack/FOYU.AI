# MCP door

**Pinned:** MCP 2026-07-28, with 2025-11-25 clients still served (turn off with `BRIDGE_MCP_LEGACY_2025_11_25=false`). Adapter: `packages/adapters/mcp`. App routes: `apps/bridge-edge/src/doors/mcp.ts` (port 8080) and `apps/mcp-server` (port 8090).

FOYU's MCP server is how assistants that speak MCP reach FOYU merchants. It is test mode only: no assistant uses it live until partners sign.

## Endpoint
`POST /mcp`, Streamable HTTP with JSON responses. `GET /mcp` answers 405: the server is stateless and sends every result on the POST.

## Versions
| Client | How it starts | Notes |
|---|---|---|
| 2026-07-28 | `server/discover` (no session) | Every request carries `_meta` with `io.modelcontextprotocol/protocolVersion`, `clientCapabilities` and `clientInfo`, and the `MCP-Protocol-Version` header. A mismatch is error -32020; an unknown version -32022. `ping` is gone. |
| 2025-11-25 | `initialize` | `ping` works; results have no `resultType`. |

These are Bridge's versions. FOYU's own MCP servers at foyu.ai speak others:
[which server speaks which version](https://foyu.ai/docs/mcp/#versions).

## Identity (G4)
Agents get a five-minute bearer token from `POST /oauth/token` (client credentials with a signed client assertion, RFC 7523). `server/discover`, `initialize` and `tools/list` are public; tools need the token. Bridge records the caller as an agent, never as a person.

## Tools
| Tool | Canonical call |
|---|---|
| `find_products` | `Commerce.search` |
| `create_cart` | `Commerce.priceCart` (prices come from the merchant) |
| `place_order` | `Commerce.placeOrder` (Magister decides; Pay pays) |
| `get_order` | `Commerce.getOrder` |

The same cart is the same order, also under a new `idempotency_key`. To buy it once more, `place_order` takes `repeat_of`,
the id of the finished order ([the order path](https://foyu.ai/docs/bridge/protocols/order-path/#buying-the-same-basket-again)).

## Tasks extension
When the client declares `io.modelcontextprotocol/tasks`, an order that waits for the shopper returns `resultType: "task"`. The client polls `tasks/get` until FOYU's engine or the shopper settles it. The extension shape is unverified (see `versions.md`).

## Try it
```bash
curl -s localhost:8080/mcp -H 'content-type: application/json' -H 'mcp-protocol-version: 2026-07-28' \
  -d '{"jsonrpc":"2.0","id":1,"method":"server/discover","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{},"io.modelcontextprotocol/clientInfo":{"name":"curl","version":"1"}}}}'
```

---
Source: https://foyu.ai/docs/bridge/protocols/mcp/
