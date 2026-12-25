# BridgePolicyDenySpike: Magister denies most orders

**Means:** more than half of Magister's decisions in 15 minutes were deny. Bridge never decides; this is Magister's answer.

**Check first**
1. Event log: `policy.decided` rows with outcome `deny` and their mandate ids. Many from one mandate usually means an agent keeps retrying past the shopper's limit.
2. Expired or used-up demo mandates (`mdt_demo_expired`, `mdt_demo_small`) in tests.
3. A wrong `MAGISTER_URL` pointing at another environment.

**Fix**
- One agent hammering one mandate: it is behaving badly; contact its operator.
- Many mandates at once after a Magister release: tell the Magister thread with example decision ids.
- Never change Bridge to skip or override a deny.

---
Source: https://foyu.ai/docs/bridge/runbooks/policy-deny-spike/
