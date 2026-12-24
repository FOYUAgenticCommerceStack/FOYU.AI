# BridgeNoPlacedOrders: orders arrive but none is placed

**Means:** for 30 minutes orders came in but every one ended waiting for the shopper or cancelled.

**Check first**
1. Grafana "Agent messages by door": if every message is `verified=false`, agent identity checks are failing and every order is held for the shopper (by design). See `signature-failures.md`.
2. "Policy decisions": all ask or deny points at Magister (`policy-deny-spike.md`).
3. Payment step: `bridge_downstream_errors_total{target="pay"}` points at FOYU Pay (`downstream-errors.md`).

**Fix:** follow the runbook the checks point to. Bridge keeps the held orders; they can still be approved by the shopper.

---
Source: https://foyu.ai/docs/bridge/runbooks/no-placed-orders/
