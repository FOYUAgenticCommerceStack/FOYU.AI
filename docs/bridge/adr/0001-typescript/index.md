# ADR 0001: TypeScript now, Go only if the numbers ask for it

Date: 25 Nov 2026. Status: accepted (owner's brief).

## Context
The protocol appendix sketched the adapters in Go. FOYU Magister and FOYU Pay are TypeScript on Node 22 with pnpm and vitest, and share their contracts through `@foyu/schemas`.

## Decision
Bridge is TypeScript (Node 22, pnpm, vitest), like Magister and Pay.

## Why
- One language means the three products import the same `@foyu/schemas` types. A Go port would need a second copy of every contract, which the rules forbid.
- The official SDKs Bridge leans on for testing are TypeScript first: MCP (`@modelcontextprotocol/server`), A2A (`@a2a-js/sdk`), UCP (`@ucp-js/sdk`), AG-UI (`@ag-ui/core`), Web Bot Auth (`web-bot-auth`).
- Canonical JSON, hashing and Ed25519 must be byte-identical with Magister. The same runtime makes that a test, not a hope.
- The team is one lead engineer and one contract engineer (scenario C). One language halves the review load.

## What would justify a Go port later
Port one adapter, not the whole service, when any of these is measured in production:
1. Adapter p99 above 5 ms (excluding downstream calls) at the per-cell peak, after profiling.
2. Memory per edge instance above budget at 10x the 2029 per-cell order peak.
3. A protocol owner ships only a Go reference implementation that Bridge must embed.
A port keeps the canonical model as the contract and must pass the same conformance suites.

---
Source: https://foyu.ai/docs/bridge/adr/0001-typescript/
