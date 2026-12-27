# The canonical model, in plain words

Bridge is FOYU's reach into every assistant. Each assistant speaks its own protocol (UCP, ACP, A2A, MCP, AP2 and others). Bridge turns all of them into one shared shape, the canonical model `canonical/1.0`, and only that shape goes further: to FOYU Magister's policy engine, then to FOYU Pay with FOYU's take rate.

## The main objects
| Object | What it is |
|---|---|
| `Merchant`, `Product`, `Offer` | Who sells what, at what price |
| `SearchQuery`, `SearchResult` | An agent looking for products |
| `Cart`, `CartLine`, `TotalLine` | What the agent wants to buy, in minor units (cents) |
| `Agent` | The software that called Bridge. Always `kind: "agent"`, never a person (G4) |
| `Mandate` | What the shopper allowed (AP2, Verifiable Intent, FOYU mandates) |
| `PaymentCredential` | An opaque token reference. Never a card number (G2) |
| `Order` | The placed order, with the policy decision id and `partnerMode: "test"` |
| `Extension` | A protocol field with no home above, from a fixed list |

## Three rules built into the shapes
1. **Money is whole numbers of minor units.** `1230` USD means $12.30.
2. **Store text is `UntrustedText`.** It is shown to people and never sent to policy (G6).
3. **Unknown fields are refused**, except registered extensions.

## Where things live
- Source: `packages/canonical/src/model.ts`, with one file per topic in `packages/canonical/src/model/`
- Generated JSON Schema files: `packages/canonical/schema/*.schema.json` (IDs under `https://schemas.foyu.ai/canonical/1.0/`)
- Generated types: `packages/canonical/schema/canonical.d.ts`
- Every protocol field and where it goes: [mapping-matrix.md](https://foyu.ai/docs/bridge/canonical/mapping-matrix/)
- Why: [ADR 0002](https://foyu.ai/docs/bridge/adr/0002-canonical-model/)

Run `pnpm canonical:generate` after changing the model, and `pnpm canonical:check` to confirm the files are up to date.

---
Source: https://foyu.ai/docs/bridge/canonical/model/
