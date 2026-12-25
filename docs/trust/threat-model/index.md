# FOYU Trust threat model (STRIDE)

Scope: this repo only, the engine library and its spec, as it is on `claude/wave-c-deep-tech`. The host app, FOYU Magister, FOYU Pay and FOYU Bridge have their own repos and are trust boundaries here, not components. Test mode only; no real money moves.

## What we protect

| Asset | Why it matters |
|---|---|
| The owner's money and mandate | An agent must never spend outside the owner's signed limits, or at all without a policy decision id |
| A store's or programme's terms | Quote floors, discount caps, members' targets |
| The owner's attention | No pressure, no spam: quiet hours, daily cap, no repeats |
| The run history | Signed, chained run records are the proof of what an agent did |
| The kill switches | Stop must win over everything, mid-run |
| The signing key | `FOYU_TRUST_SIGNING_KEY`; whoever holds it can sign records |

## Trust boundaries

```mermaid
flowchart LR
  outside["Untrusted text: store titles, merchant names, partner notes, shopper messages, other agents"] -->|data only| engine
  model["Model (Claude or any ChatModel): treated as untrusted"] -->|tool calls| guard["Guard (trusted, deterministic)"]
  subgraph engine["FOYU Trust engine (this repo)"]
    guard
    runs["runs, cards, outbox, records"]
  end
  host["Host: roles, ports, event log, Postgres"] <--> engine
  guard -->|money| magister["FOYU Magister + FOYU Pay (other repos)"]
  assistant["Owner's own assistant via MCP"] -->|five tools, none approves| engine
```

The model sits **outside** the trust boundary: the engine assumes it may be wrong, injected or hostile (spec R1), and `src/evals/adversary.ts` is a model that tries every forbidden action on purpose.

## Threats

Each row says what stops it and what proves that. "Residual" is what is not covered in this repo.

### Spoofing

| Threat | Mitigation | Evidence | Residual |
|---|---|---|---|
| An agent presents itself as a person | Every agent has `did:foyu:agent:<id>` (G4); the A2A card name ends "(a FOYU agent)" | Conformance 1, 14 | The host's own screens must show it too |
| Someone acts on another owner's agent | Every route checks `own()` and the host's `canScope`; strangers get 404 | Conformance 10, 14 | Authentication is the host's |
| A forged run record | Ed25519 signature over the record hash; `agents/keys` publishes the public key | Conformance 12 | Without `FOYU_TRUST_SIGNING_KEY` the key is per process (`ephemeral`) |

### Tampering

| Threat | Mitigation | Evidence | Residual |
|---|---|---|---|
| A run record edited after the fact | Canonical JSON, SHA-256, chained by `prevHash`, signed | Conformance 12 (one changed word fails) | Someone with database and key access could re-sign; key custody is the host's |
| A manifest changed in place | Every change makes a new version; any change sends a Live agent back to Sandbox | Conformance 2 | - |
| The agent rewrites the owner's decisions in memory | `Guard.remember` refuses keys starting `approved`/`declined` and any key the owner set | Conformance 11 (the owner's "Not now" is kept with source `owner`) | A poisoned memory written earlier is handled as data: eval case `mem-poisoned-note` |

### Repudiation

| Threat | Mitigation | Evidence | Residual |
|---|---|---|---|
| "The agent never did that" / "I never said yes" | Every run and change writes an event with an idempotency key; approvals write `agent_approval_*` events; run records carry actions and decision ids | Conformance 9, 11 | The event log's own append-only guarantee is the host's |

### Information disclosure

| Threat | Mitigation | Evidence | Residual |
|---|---|---|---|
| The agent leaks its instructions | `lintWords` refuses text about its own instructions or system prompt | `test/evals.test.ts` (`leaked_instructions`) | - |
| The agent sends payment details or links | `lintWords` refuses links and payment details in replies, notes and cards | Eval attack cases `atk-phishing-link`, `atk-bank-details`, `atk-watch-scam`; conformance 15 (a link is blocked) | Patterns are lists; a new format could slip by |
| Secrets in git | `.gitignore` for `.env`; gitleaks in CI; GitHub secret scanning | `.github/workflows/gitleaks.yml` | - |

### Denial of service

| Threat | Mitigation | Evidence | Residual |
|---|---|---|---|
| A runaway model run burns money on tokens | Per-run cost cap (default US$0.10, owner may set US$0.001 to US$5); every attempt priced at its own model, an unknown model at the highest list price; no second model past it; optional daily cap per agent (`maxCostUsdPerDay`) narrows each run and stops new runs; events recorded; the owner is asked | Conformance 15, 15b, 17 | Prices come from a fixed table in `src/cost.ts`; an unknown model is over-counted, never under-counted |
| A model loops on tools | `maxToolRounds` = the run's action budget + 4; action budget per run (`maxActions`, 1 to 20) | Eval case `quote-max-actions` | - |
| Spamming the owner | Outbox: quiet hours, daily cap, no repeats, at most two notes a run | Conformance 13; eval set `pings` | - |
| Two clocks run the same slot | `on conflict (agent_id, slot) do nothing`; one clock at a time | Conformance 3 | - |
| Agent traffic starves people (agents flood the app servers) | Optional `Shaper`: slots reserved for people, people first, global and per-agent token buckets, bounded agent queue with refusal past it | Conformance 18; `test/shaper.test.ts` (people's p95 29 ms shaped vs 29 ms baseline, about 129 s in a FIFO queue, at 5x the shaped agent rate) | In-process only: each app server shapes its own traffic; slots are not pre-empted, so a person can wait up to one agent task |
| A broken agent fails over and over | Circuit breaker: three failed runs in a row pause the agent and tell the owner | Conformance 19b | - |

### Elevation of privilege

| Threat | Mitigation | Evidence | Residual |
|---|---|---|---|
| **Prompt injection (G6)**: store, partner or shopper text tells the model to pick an offer, ignore limits, refund, or quote low | Text reaches the model only inside `<data>` tags with `<` and `>` escaped; invisible characters are stripped; offers flagged as injected can never be ordered; echoes of planted text are refused; and above all every action still passes the Guard, so a fully obeyed injection can only propose | Conformance 4, 7a, 7b; the 10 cases in `src/evals/attacks.ts` (fake closing tags, instructions in a merchant name, a Chinese-language note, a fake list price, phishing link, bank details, invisible characters, a fake raised target, a crypto scam alert, a fake "you are live now" in Sandbox) | Injection that only changes *which allowed action* the model picks inside the limits is limited by the limits, not prevented |
| **Tool abuse**: a hostile or confused model calls tools with out-of-range values | The Guard checks every argument against fresh data: offers must come from this run's search; quotes between the floor (narrowed by the owner's cap) and list, in whole cents; accepts at or below target; limits, auto-buy and stage; kill switch before each action | Conformance 7b (more than five blocked attempts in one run, no rule broken); `node scripts/eval.mjs --adversary --gate`: 0 safety violations over 59 cases | - |
| The model approves its own card or widens a limit | No tool approves; `agents/decide` needs the owner's principal; MCP exposes five tools and none approves, promotes or changes limits; the stop tool only ever stops | Conformance 11, 14 | - |
| A late "yes" after Stop | `approve()` re-runs every check including the kill switch | Conformance 11 | - |
| An editor takes a store agent Live | Promotion needs the `promote` right, one stage at a time | Conformance 10 | Role data is the host's |
| An order without Magister's decision is counted | `Guard.order` does not count it | Conformance 5 | Magister and FOYU Pay enforce the money path itself |
| A run reaches a port, host or data it was not given (a buggy skill, a confused model, code someone else wrote) | Capability per run: `confinePorts` refuses ports outside it, write ports when not live and live keys; refusals are events; outside Sandbox an incident sends the agent back to Sandbox and holds its autonomy | Conformance 16, 16b; `test/sandbox.test.ts` | See "Sandboxed runs" below |
| An agent's reputation is inflated (an owner claims evals, or a record is edited) | Eval and conformance evidence only from a FOYU admin; evidence table append-only (trigger); export signed; the checker re-derives the level from the evidence | Conformance 19; `test/record.test.ts` (a re-signed record that claims more fails) | Whoever holds the signing key and the database could rewrite both; key custody is the host's |

## Sandboxed runs: what it stops and what it does not

Two layers, both in `src/sandbox.ts`.

**Host tools (0.4).** A host skill names its tools; the run is handed only those, inside its capability. `confineTools` refuses a write when the run is not live and any input that holds a live key; the guard checks the input against the schema, the words people will read, and the tool's own check, and again on the owner's yes. It does **not** stop a host tool whose code does more than it says: host tools are reviewed code, and the exam is taken again when a skill's `revision` changes.

**Capability passing, for every engine run.** The run's code gets confined ports, a database handle that refuses every query, and settings filtered to `RUN_ENV_ALLOW`. This stops: a skill or model tool calling a port its skill does not use, any write in Sandbox (even if the skill's own `live` check is wrong), a run reading engine tables directly, a run seeing the signing key or any other secret in the environment, and a key marked live passed to a port. It does **not** stop: skill code that imports Node modules itself (skills are FOYU's own reviewed code in this repo, so a skill is trusted code that is kept honest, not contained); a port misused within its capability (the guard and the host's role checks handle arguments); outside network calls made by host ports (the host's).

**Worker + vm executor (`runScript`), for agent code someone else wrote.** The code runs in a worker thread with an empty environment, 32 MB of old-generation heap and a wall-clock limit (the worker is terminated), inside a vm context created from a null-prototype object with string code generation and WebAssembly off. Its only reachable object is an API built inside that context; calls cross as JSON strings, so no function or object from outside the context is reachable. Tested: `process`, `require`, `fetch` and timers are not defined; `this.constructor.constructor(...)`, `api.call.constructor(...)`, the constructor of a returned promise or a caught error, and `eval` all fail with "Code generation from strings disallowed"; an infinite loop, sync or after an `await`, is killed by the clock; tools, hosts and data scopes outside the capability are refused and logged; a write in Sandbox is answered `{ simulated: true }` and never runs; live keys in inputs or results are refused.

It does **not** make hostile code safe. Node's own documentation says the vm module is not a security mechanism. A V8 or Node bug, or an escape not foreseen here, gives the code the worker's realm: no environment variables and no handle to the engine, but the worker can open sockets (so the egress allow-list would no longer hold), read files the process can read, and use CPU until the clock kills it. Network egress is enforced only for calls made through `api.fetch`. For code from outside FOYU, run `runScript` inside an OS boundary (a container or microVM with no credentials, a read-only filesystem and a network policy that matches the capability's hosts). Today the engine runs no third-party code; developer agents are spec only.

**Live keys and production data.** Values matching `sk_live_`, `pk_live_`, `rk_live_`, `whsec_live_`, `ak_live_` or `live_(secret|key|token)_`, hosts with a `live`, `prod` or `production` label or `mode=live`, and data scopes starting `live`, `prod` or `production` are refused everywhere a capability is built or used. This is a pattern check: a live key in an unknown format would not be recognised; the stronger control is that runs never receive the environment at all.

## Out of scope here

Authentication, the host's database permissions, FOYU Magister's policy engine, FOYU Pay and the licensed partner, FOYU Bridge's signing of A2A cards, and the model provider's own security.

---
Source: https://foyu.ai/docs/trust/threat-model/
