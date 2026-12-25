# DR 0006: x402 and stablecoin rails stay disabled

Status: accepted, 25 Nov 2026.
Source: the v1.0 brief, "x402 behind a flag, disabled, with a written reason". CLAUDE.md rule 3 (no
switch for real money without a contract, counsel and the owner). Guardrail G1 (FOYU never holds funds).

## Decision
1. FOYU Pay recognises an x402 or wallet-address credential (`classifyCredential` gives `stablecoin_x402`) and
   **refuses it** before any partner call (`assertRailAllowed`, `DISABLED_RAILS`).
2. A flag, `PAY_RAIL_X402`, exists so the decision is visible in configuration. It must be `off` (or unset).
   Any other value **stops FOYU Pay from starting** (`assertX402Off`, checked in `loadConfig`). There is no code
   path that turns the rail on. Turning it on later is a code change, reviewed like any other.

## Why (plain words)
- **No chargebacks.** An x402 payment settles on a blockchain, outside card dispute rules. Pay-on-Proof and the
  dispute desk protect shoppers through the partner's refund and chargeback process; x402 has none
  (gap analysis §2: Tech Times, 17 Jul 2026, and the reported 402bridge loss in Oct 2025).
- **Custody.** Someone must hold or route crypto-assets. FOYU must never hold funds (G1), and no licensed partner
  under contract offers this for FOYU today.
- **Licensing.** Handling digital payment tokens is regulated in Singapore (Payment Services Act), the EU (MiCA)
  and the US (state money-transmitter rules). That is counsel's question, not an engineering one (VERIFY).

## What would change it
A signed partner contract that covers stablecoin settlement, counsel's written sign-off for each market, and the
owner's explicit go-ahead. Then: a partner adapter for the rail, its own posting rules, and this record superseded.

---
Source: https://foyu.ai/docs/pay/decisions/0006-x402-disabled/
