# Examples

| Example | What it shows | Run |
|---|---|---|
| guarded-agent | A shopper's restock agent meets a hidden instruction in an offer and a hostile model. The guard blocks every forbidden action; the agent orders inside its limits; in Sandbox it changes nothing | `pnpm build && node examples/guarded-agent/run.mjs` |

The examples use this repo's build. In your own project, install `@foyuagenticcommercestack/trust` from GitHub
Packages and import from it instead of `../../dist/index.js`. CI runs every example (`.github/workflows/examples.yml`).

---
Source: https://foyu.ai/docs/trust/examples/
