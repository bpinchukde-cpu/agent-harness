# <Project>: shared instructions for Codex, Claude Code and Grok Build

This file is the single entry point for every agent tool. Read it once per
session. Detailed policies live in `docs/agent-rules/policies/`. The routing
table below is mandatory, also for analysis tasks that open no code.

## Code context

The repository is indexed as a code graph (symbols, file:line spans, call
edges), served over MCP. Ask the graph before grepping or opening files.
Open a source file only at the exact span the graph points to. Never re-read
whole files. Refresh the graph after large changes.

## Scope and permissions

- Default work: research, data, analytics, documentation and offline tests.
  Work from an approved plan. The approval covers only its stated scope.
- These need explicit owner authorization, every time: credentials, live
  accounts, signed requests, orders, emergency controls, production config.
  A research document never authorizes a live action.
- Never commit keys or a real-secret `.env`. Tests stay offline.
- Keep PRs small. Open them as drafts. Merge only on the owner's decision.
- Preserve unrelated and uncommitted work. One worktree per task.

## Invariants

- Every cited result needs run evidence and its code and data identity.
- Process completion, evidence integrity and the research verdict are
  separate. A successful run grants no admission.
- Record every trial. No optional stopping after seeing results.
- Never edit code that an active run imports.

## Load the policy for the task before deciding or editing

| Task | Required reading |
|---|---|
| Any change or scope question | `docs/agent-rules/policies/scope.md` |
| New measurement code, research run, audit or report | `docs/agent-rules/research-checks.md`, then the applicable clauses of the checklist |
| Risk, sizing or drawdown | `docs/agent-rules/policies/risk-measurement.md` |
| New strategy or parameter search | `docs/agent-rules/policies/strategy-pipeline.md` |
| Code graph setup or drift | `docs/agent-rules/policies/graph-first.md` |

Reading one row does not waive other applicable rows. A missing policy is a
blocker, not permission.

## Working style

- State assumptions and tradeoffs. Ask when scope is unclear.
- Keep changes tied to the request. Report unrelated defects instead of
  changing them.
- Give a short plan with checkable outcomes for multi-step work. Verify before
  declaring success and keep the evidence.
- Keep prose short. Keep exact code, commands, errors and evidence.

## Handover

When work moves to another agent or session, write a handoff document from
`templates/handoff.md`: done, evidence, open items, not allowed, next step.
