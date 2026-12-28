# Changelog

Every notable change to FOYU Trust, newest first. Entries come from merged pull requests; each links to its pull request for the detail.

## Unreleased

- Quote replies: without a model, the agent ignored the owner's "Never more than (%)" and could quote a bigger usual discount. The cap now binds on both paths.
- Approval cards: a yes on a card from before the agent was changed, or went back to Sandbox, still acted. It now does nothing and says why; the agent asks again.

- Docs: every page is also plain Markdown, at the page's address plus `index.md`, for AI tools.
- Docs: the first page says how to get access to the repository, and the spec calls a limit by the name the code uses (`autoBuy`).
- The spec calls what one owner's copy of an agent runs with its **setup**, so it is no longer confused with the agent manifest a developer publishes (one format everywhere: `AgentManifest` in `@foyu/schemas`). Only the word changed: the same fields, the same hash, and records keep the field `manifestHash`.

## 0.5.0 (23 Dec 2026)

Conformance rule 28. No database change.

- Outside minds: a host skill can name a developer's own agent as its mind (`skill.mind`, `host.mind`). It proposes, the same guard decides, and no FOYU model ever stands in for it.

## 0.4.0 (23 Dec 2026)

Spec v0.3, conformance rules 21 to 27. Run `sql/0005_host_skills.sql` before upgrading.

- Host skills: a host brings its own skills and tools (`createEngine(host, { skills })`, `host.tools`). A write runs only through the guard; no host tool can order or pay.
- Harder promotion: only a run that worked on something counts, and a skill that writes or orders needs 3 of them per stage (was: any one clean run).
- Exams and ceilings: a host skill stays in Sandbox until FOYU has examined its exact contract, and never passes its ceiling ("suggest only" by default).
- FOYU's own agents: scope `foyu`, for FOYU admins only.
- Events: `engine.signal` wakes the agents that wait for an event, once per event.
- One ping limit across all of an owner's agents (5 in 24 hours).
- Conversations: `engine.model` puts an assistant's model under the same switches, with caps per turn and per person per day, and a signed record without words.
- Prices: Opus 5.6, Sonnet 5.6, and Haiku 5.5's higher price for long prompts.
- Releases carry signed build provenance (Sigstore) for the package tarball, as in FOYU-MAGISTER and FOYU-PAY; Scorecard reads a private repository.

## 0.3.0 (19 Dec 2026)

- Freeze sweep: GitHub Actions updated (checkout 7, setup-node 7, upload-artifact 7; one set of pins in every workflow); README screens from the live apps.
- Formal guard model in Quint, 20 edge tests, a guided tour and a guarded-agent example (#33)
- Repo shell: agent, testing and release guides, bots, pinned actions, Buzz-layout README (#25)
- Security and naming: vitest 4.1.12; the package is published as `@foyuagenticcommercestack/trust` (#24)
- Docs: CHANGELOG for 0.1.0 to 0.2.1 (#23)
- Brand: FOYU lockup logo, new banner (#22)
- Bring the repository to A2A-level presentation (#21)
- Fix(sandbox): structured-clone boundary and no binary buffers in runScript (SEC-P2-10) (#20)
- Flight recorder: replayable agent runs and linked receipts (spec rule 16) (#17)
- One check command, coverage floors, supply-chain scans, reviewer docs, status routes (#16)
- Cost cap per agent run (spec rule and conformance test 15) (#15)
- Stop timed under 1 second, missed-eval alarm, settings list (audit 30 Nov) (#14)

## 0.2.1 and 0.2.0 (29 Nov 2026)

- Release 0.2.1: the repeat-ping fix in the package (#13)
- Live Claude run in the history; drop pings that say nothing new (#12)

## 0.1.0 (28 Nov 2026)

- Iteration 10: open edges (A2A card, MCP tools, intent mandate) and spec 0.2 (#11)
- Iteration 9: quiet hours, daily ping cap, no repeats, digests (#10)
- Iteration 8: quote negotiation inside the owner's terms (#9)
- Iteration 7: memory and adapting between runs (#8)
- Iteration 6: prompt-injection attacks and hardening (#7)
- Iteration 5: signed run records; store, programme and group kill switches (#6)
- Iteration 4: Owner stage and approval cards (agent to human) (#5)
- Iteration 3: model routing, prompt caching layout, cost on every run (#4)
- Iteration 2: Claude does the agent work, the guard decides every action (#3)
- Iteration 1: eval harness and the v0.1 baseline (#2)
- FOYU Trust 0.1.0: the FOYU Agent Spec and its first engine (#1)

---
Source: https://foyu.ai/docs/trust/changelog/
