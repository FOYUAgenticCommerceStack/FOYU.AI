# Architecture decision records

One file per decision, numbered in the order decided. A record is not edited after it is accepted; a later
record supersedes it and says so.

| ADR | Title | Status | Date | Where |
|---|---|---|---|---|
| 0001 | (title held in the PoC repository) | see the PoC repo | - | `FOYU-POC`, `docs/adr/` |
| 0002 | Magister is called only through `checkout()` in `services/integration` | see the PoC repo | - | `FOYU-POC`, `docs/adr/` (cited in `README.md`, "How it fits") |
| [0003](https://foyu.ai/docs/magister/adr/0003-durable-workflow-engine/) | The order saga runs on a journalled Postgres engine, not Temporal | accepted | 25 November 2026 | this repository |
| 0004 | One decision pays for one order | accepted | 25 November 2026 | this repository |
| 0005 | A mandate with a term Magister does not know is refused | accepted | 26 December 2026 | this repository |
| 0006 | The last good shopper keys count for five minutes | accepted | 28 December 2026 | this repository |

ADRs 0001 and 0002 live in the PoC repository, which holds the project facts (`CLAUDE.md`); they are listed
here so the numbering has no unexplained gap. This repository has no copy of them, so their titles and
dates are not repeated here beyond what `README.md` and `CLAUDE.md` say.

## Adding one
Copy the header of ADR 0003 (Status, Date, Milestone, Repository), then Context, Decision, Consequences.
Take the next free number and add a row above.

---
Source: https://foyu.ai/docs/magister/adr/
