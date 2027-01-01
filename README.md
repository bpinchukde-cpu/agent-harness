# agent-harness

[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Codex](https://img.shields.io/badge/Codex-412991)](README.md)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-D97757?logo=claude&logoColor=white)](README.md)

How I run several coding agents on one research codebase: shared rules,
roles, handovers without context loss, scheduled runs with owner gates,
isolated execution and measured token costs.

The codebase is FOBS, a private trading research and infrastructure repository
(Python and Rust, about 6,000 commits since June 2026). This repository holds
the parts that are not specific to trading: the setup, templates, the
measurement script and the numbers.

## Setup at a glance

```mermaid
flowchart LR
    O[Owner] -->|plan, gates, approvals| H[AGENTS.md<br/>shared rules and routing]
    H --> C1[Codex sessions]
    H --> C2[Claude Code sessions]
    C1 -->|spawn| S[Subagents<br/>parallel worktrees]
    C1 --> G[Review agent<br/>checks actions before approval]
    A[Heartbeat automations<br/>every 30 min] --> C1
    C1 <-->|handoff documents| C2
    C1 --- K[(Code graph<br/>MCP + hooks)]
    C2 --- K
    C1 --> PR[Pull requests]
    C2 --> PR
    PR -->|integrator session,<br/>on the owner's word| M[main]
    C1 --> D[Docker<br/>isolated research runs]
```

| Part | What it does |
|---|---|
| `AGENTS.md` | One entry point for Codex, Claude Code and Grok Build. It holds scope, permissions and invariants, and routes each task type to the policy files it must read. |
| Working agents | Codex and Claude Code sessions, each in its own git worktree, so parallel work never shares a checkout. |
| Subagents | Spawned for independent parts of a task; results return to the parent session. |
| Review agent | Codex approval review (guardian): checks a proposed action before it runs. |
| Heartbeat automations | Scheduled runs every 30 minutes that continue a written plan. An owner gate pauses them until the owner says to start. |
| Handoff documents | Written state when work moves between Codex and Claude Code: what is done, the evidence, what is open and what is not allowed. |
| Code graph | A prebuilt graph of symbols, file:line spans and call edges, served over MCP and kept fresh by hooks. Agents ask it instead of reading whole files. |
| Pull requests | Agents open small PRs. One integrator session at a time merges them on the owner's instruction, often in batches, after a trial merge and the tests. |
| Docker | A runner for research tasks: pinned image, no network. |

## Numbers (June to December 2026)

- 2,095 merged PRs in the repository. 1,450 of them came from agent branches
  between August and October (codex/ 678, claude/ 772).
- 108 spawned subagents and 1,649 automatic approval reviews in Codex.
- 2 heartbeat automations since October, with owner gates. One of them has been
  paused since the end of October.

Until 31 December 2026 this page said 1,879 and 753 pull requests. Those were
merge commits in git, not pull requests on GitHub. It also said that agents
open drafts and that research runs execute in Docker. From August to October
only 73 of the 1,450 pull requests started as a draft, and the Docker runner is
an option, not the rule.

### Token costs: July–August against November–December

Main Codex sessions, per model call, measured from the local session logs with
[`scripts/codex_token_report.py`](scripts/codex_token_report.py):

| Period | Model calls | Cache hit rate | Context per call | Uncached input per call |
|---|---:|---:|---:|---:|
| July–August 2026 | 4,609 | 93.6 % | 132,592 | 8,547 |
| November–December 2026 (to 29.12) | 10,973 | 98.2 % | 228,586 | 4,068 |

Uncached input per call fell by 52 %, while the context per call grew by 72 %.
This page said 64 % until 31 December 2026. The script had two mistakes, see the
[correction](docs/token-measurement.md#correction-31-december-2026).
What changed in between (13 to 17 September 2026):

1. **Rule routing instead of loading every rule.** The project rule set that one
   agent loaded at each session start went from 155,611 to 11,887 bytes
   (−92.4 % of text). Agents now read only the policy files their task needs.
2. **Code graph first.** Agents query the graph for symbols and call edges and
   open source files only at the exact span they need.
3. **Spend analysis before style rules.** An analysis of the Claude Code sessions
   of 18 September to 2 October showed output was only about 10 % of weighted
   spend, so the effort went into input. A light terse output mode was kept; a hard one was dropped
   because follow-up questions re-read the whole context.

Caveats: models changed between the periods, the tasks differ, and the figure
is per model call, not per task. The numbers do not show that these changes
caused the fall. Details and the full monthly table:
[docs/token-measurement.md](docs/token-measurement.md).

## Security and permissions

- Agents work in sandboxes and separate worktrees.
- Research tasks can run in Docker with a pinned image: no network, read-only
  root filesystem and inputs, all capabilities dropped, no new privileges,
  PID and `/tmp` limits, no Docker socket or home folder mounted
  ([docker/eval](docker/eval)).
- Live actions need explicit owner authorization: credentials, exchange
  accounts, signed requests, orders and emergency controls. Research documents
  never authorize a live action.
- Tests stay offline. gitleaks is set up as a commit hook and in CI, so that
  keys do not enter Git.
- Agents open PRs. They are merged only on the owner's instruction.
- Scheduled runs stop at owner gates and notify on failed runs.

## Contents

- [templates/AGENTS.md](templates/AGENTS.md): shared rules and task routing for several agent tools.
- [templates/handoff.md](templates/handoff.md): handover between agents.
- [templates/heartbeat-automation.toml](templates/heartbeat-automation.toml): a scheduled run with an owner gate.
- [docker/eval](docker/eval): isolated runner for research tasks.
- [scripts/codex_token_report.py](scripts/codex_token_report.py): token report from local Codex logs.
- [docs/token-measurement.md](docs/token-measurement.md): method, monthly table, caveats.

## Kurzfassung (DE)

Ich betreibe Codex und Claude Code gemeinsam auf einer privaten Research-Codebasis.
Eine gemeinsame AGENTS.md legt Regeln und Zuständigkeiten fest. Agents arbeiten
parallel in eigenen Worktrees, starten Subagents und übergeben Arbeit mit
Handoff-Dokumenten. Ein Code-Graph über MCP dient als gemeinsames Gedächtnis.
Geplante Läufe alle 30 Minuten setzen einen Plan fort und halten an Freigaben
des Owners an. Agents öffnen Pull Requests, eine Integrator-Session testet und
merged sie auf Anweisung des Owners. Für Research-Aufgaben gibt es einen
Docker-Runner ohne Netz.
Ergebnis beim Token-Verbrauch: Der ungecachte Input je Modellaufruf sank von
8.547 (Juli–August 2026) auf 4.068 Tokens (November bis 29. Dezember 2026), also um
52 %. Die Cache-Trefferquote stieg von 93,6 % auf 98,2 %. Bis zum 31.12.2026 stand
hier 64 %, das Skript hatte zwei Fehler.

## License

MIT
