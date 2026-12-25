# Trust

**The FOYU Agent Spec and the engine that runs it.** Every FOYU agent, whether it works for a shopper, a store, a
partner programme or a developer, obeys the same rules: one setup, the owner's mandate and limits, deterministic
approvals, staged rollout, proof records and kill switches. The model does the agent's work. Deterministic code
decides what it may do.

## Why Trust

People will only let agents act for them if the limits hold every time. Trust makes that a property of the engine,
not of a prompt.

- **The model works, the guard decides.** The model understands what the owner wants, searches and compares,
  negotiates quotes and writes replies. It acts only through tools that pass the **guard**, deterministic code that
  alone says `allow`, `ask`, `deny` or `simulate`. The model never approves, never widens a limit and never moves
  money.
- **Limits only narrow.** An agent's limits only narrow its owner's mandate. Any change sends a Live agent back to
  Sandbox.
- **Every run leaves proof.** Runs keep signed records and a flight record of every tool call, its answer and the
  guard's verdict, so a run can be replayed from recorded model outputs.
- **One Stop.** Kill switches at five levels (agent, owner, store or programme, group, everything) are checked before
  every run and every action that changes something.
- **Orders still go through Magister and Pay.** Trust never decides an order and never moves money. A money action
  without a policy decision id from FOYU Magister is refused.

## Start here

-   **[From first run to Live](https://foyu.ai/docs/trust/guide/)**

    Walk one agent from Sandbox to Live, with the rule, the code and the check for each step.

-   **[Agent Spec](https://foyu.ai/docs/trust/spec/)**

    The setup, mandate and limits, approval rules, staged rollout, proof records and what an engine must pass.

-   **[Examples](https://foyu.ai/docs/trust/examples/)**

    One guarded agent against a hostile model: the guard blocks every forbidden action.

-   **[Formal model of the guard](https://foyu.ai/docs/trust/formal-model/)**

    The guard's safety properties, written in Quint and checked on every pull request.

## Run it from source

The Trust repository is open by invitation:
[join the waiting list](https://foyu.ai/business/developers/register-interest) and we email you when it is your turn.
The engine runs v0.3 of the agent spec, the version [these pages show](https://foyu.ai/docs/trust/spec/). Version 0.2, the setup schema and a proof
checker are public: [foyu-agent-spec](https://github.com/FOYUAgenticCommerceStack/foyu-agent-spec). The setup and proof
formats are the same in both.

With access, you need Node 22 and pnpm 10:

```bash
git clone https://github.com/FOYUAgenticCommerceStack/foyu-trust.git
cd foyu-trust
corepack enable
pnpm install
pnpm verify                            # lint, types, build, tests with coverage, spec conformance, safety evaluations
pnpm build && node examples/guarded-agent/run.mjs
make specs                             # the Quint model of the guard
```

The open edges stay open: agents connect over MCP, A2A and the agent payment protocols through FOYU Bridge. Every
example runs in test mode, and no real money moves.

---
Source: https://foyu.ai/docs/trust/
