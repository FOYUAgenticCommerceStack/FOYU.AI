# CONTEXT.md: the words FOYU uses

A short glossary for people and coding agents reading foyu.ai. Use these words, with these meanings, in code, docs and pull requests.

## This repository

| Word | Meaning |
|---|---|
| **Prerender snapshot** | The HTML a crawler or AI agent reads, built from `prerender/snapshots.json`. |
| **Server card** | A JSON file under `.well-known/mcp/` that tells an assistant how to connect to a FOYU MCP server. |

## The whole stack

| Word | Meaning |
|---|---|
| **Shopper app** | The consumer app at foyu.ai/app and on iPhone. Its agent works for the shopper. |
| **Mini-Store** | A merchant's agent-readable store on FOYU, with a store agent. foyu.ai/merchants/app. |
| **Mini-Program** | A partner's embedded FOYU shelf and programme (banks, telcos, super-apps). foyu.ai/partners/app. |
| **Developer Platform** | Where developers build agents and tools on FOYU. foyu.ai/developers/app. |
| **FOYU Magister** | The multi-agent commerce orchestrator and the deterministic policy engine. Called FOYU Maestro until 1.0.0-rc.1. |
| **FOYU Pay** | The fintech kernel: instructions to a licensed partner and the ledger. Never holds funds. |
| **FOYU Bridge** | FOYU's reach into every assistant: one canonical model, one adapter per agent protocol. |
| **FOYU Trust** | The FOYU Agent Spec and the engine that runs FOYU agents. |
| **Principal** | The person or business an agent acts for. |
| **Mandate** | The limits a principal signs with a passkey: what an agent may buy, from whom, up to how much. A delegated mandate can only narrow its parent. |
| **Policy engine** | Deterministic code in Magister that answers every order with `allow`, `ask` or `deny`. A model never sets `allow`. |
| **allow, ask, deny** | The three answers. `ask` waits for the principal to say yes with a passkey. |
| **Policy decision id, decision token** | The signed proof of a policy decision, bound to mandate, merchant, amount and cart hash. Nothing reaches FOYU Pay or a checkout without one. |
| **Idempotency key** | A key on every write, so a retry never creates a second order or a second instruction. |
| **Event log** | The append-only, hash-chained record of every step, with a mandate id and an idempotency key. |
| **Store agent** | A merchant's agent. It answers shoppers' agents with signed offers and drafts changes the merchant approves. |
| **Licensed partner** | The regulated payments company that actually moves money. FOYU Pay only instructs it. |
| **Take rate** | FOYU's fee on an order, collected through FOYU Pay. |
| **Pay-on-Proof** | A held charge is captured only on a signed delivery proof. |
| **Kill switch** | Stops an agent, a mandate or a store at once. |
| **MCP, A2A, AP2, ACP, UCP** | Agent protocols FOYU speaks: Model Context Protocol, Agent2Agent, Agent Payments Protocol, Agentic Commerce Protocol, Universal Commerce Protocol. |
| **Guardrails G1-G8** | G1 licensed partners only, FOYU holds no funds. G2 no raw credentials. G3 signed limits. G4 agents identify themselves. G5 no paid ranking. G6 external text is data, never instructions. G7 no inventory or logistics. G8 claims must match the status table. |

Product names are written in full: FOYU Magister, FOYU Pay, FOYU Bridge, FOYU Trust. In page copy and designs the FOYU name appears as the logo, not as typed text.
