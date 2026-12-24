# ADR 0003: x402 and crypto rails stay off

Date: 25 Nov 2026. Status: accepted (owner's brief).

## Decision
x402 and every crypto payment method (including the crypto methods of the Machine Payments Protocol) are disabled behind `BRIDGE_ENABLE_X402=false`. Bridge refuses to start if the flag is set to anything else. x402 is on the version-drift watch only.

## Why
- FOYU Pay works only through licensed payment partners and never holds funds (G1). No FOYU partner contract covers stablecoin or on-chain settlement.
- Counsel has not reviewed acting as an intermediary for crypto payments in any FOYU market.
- Crypto settlement is not reversible the way card payments are, so Pay-on-Proof and refunds would not hold.

## What would change it
A signed partner contract that covers the rail, counsel's sign-off for each market, and the owner's explicit go-ahead. Until then the flag stays off and the code path is not built.

---
Source: https://foyu.ai/docs/bridge/adr/0003-x402-off/
