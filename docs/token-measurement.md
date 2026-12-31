# Token measurement

## Source

Codex writes one log per session to `~/.codex/sessions/YYYY/MM/DD/`. After each
model call it records a `token_count` event with the input tokens, the cached
part of the input and the output tokens of that call.
[`scripts/codex_token_report.py`](../scripts/codex_token_report.py) reads these
events, drops repeated events without a new call and sums them per month of the
call and session kind.

- **main**: sessions I start (desktop, CLI, IDE).
- **sub**: subagents spawned by another session.
- **review**: automatic approval reviews.

Uncached input is the expensive part of a call: in API pricing, cached input
costs a fraction of it. So the main metric is uncached input per model call.

## Monthly table, main sessions

| Month | Sessions | Model calls | Cache hit rate | Context per call | Uncached input per call | Output per call |
|---|---:|---:|---:|---:|---:|---:|
| 2026-07 | 10 | 3,164 | 93.8 % | 130,595 | 8,139 | 493 |
| 2026-08 | 6 | 1,445 | 93.1 % | 136,965 | 9,439 | 521 |
| 2026-09 | 16 | 12,498 | 96.8 % | 152,856 | 4,848 | 741 |
| 2026-10 | 15 | 25,699 | 97.2 % | 179,663 | 5,000 | 911 |
| 2026-11 | 10 | 7,989 | 98.3 % | 236,080 | 3,972 | 857 |
| 2026-12 (to 29.12) | 11 | 2,984 | 97.9 % | 208,523 | 4,326 | 198 |

A session counts in every month in which it made a call.

## Before and after

| Period | Model calls | Cache hit rate | Context per call | Uncached input per call |
|---|---:|---:|---:|---:|
| July–August 2026 | 4,609 | 93.6 % | 132,592 | 8,547 |
| November–December 2026 (to 29.12) | 10,973 | 98.2 % | 228,586 | 4,068 |

Uncached input per call: −52 %. Context per call: +72 %.

## Correction, 31 December 2026

Until this date the page said −64 % (from 8,584 to 3,069 tokens). Two mistakes
in the script were behind that number:

1. **Subagents counted as main sessions.** Since September most
   subagent logs repeat the session header of the parent after their own. The
   script used the last header, so 33 of them were counted as main sessions.
2. **Calls counted in the wrong month.** The script put every call of a session
   into the month in which the session started. Some sessions ran for weeks, so
   calls made in November stood under October.

The two mistakes pull in opposite directions. With only the first one fixed, the
same period shows −72 %. With both fixed it shows −56 % up to 10 December and
−52 % up to 29 December. The direction is the same in every version, the size is
not. Tests now cover both cases.

## What changed (13 to 17 September 2026)

1. One shared `AGENTS.md` with a routing table instead of loading every rule at
   session start. One agent's project rule set went from 155,611 to 11,887
   bytes (−92.4 % of text; this is a text size, not a token measurement).
2. A code graph over MCP, refreshed by hooks after edits. Agents ask it for
   symbols, spans and callers and open files only at the exact span.
3. A spend analysis of the Claude Code sessions (18 September to 2 October):
   output was about 10 % of weighted spend. A light terse output mode was kept; a
   hard one was dropped, because follow-up questions re-read the whole context.
   Weights: input 1, cache write 1.25, cache read 0.1, output 5. This page first
   said 5 %. Claude Code logs one reply in several lines, and the analysis took
   the first one. In subagent logs that line holds an unfinished output count.

## Caveats

- Models changed between the periods, and so did the tasks and most of the
  projects. This is an observational comparison, not an A/B test.
- The timing fits the changes, but it proves nothing. From 1 to 12 September
  the value was 7,411 (only 372 calls), from 18 September to 31 October 5,011
  and in November and December 4,068. In the same week the logs move from
  one set of project folders to another.
- The figure is per model call, not per finished task.
- Review sessions are excluded from the comparison; their volume depends on
  how many actions needed approval.
- Output per call rose, mostly with longer reasoning settings; output is a small
  share of spend.

## Reproduce

```bash
python3 scripts/codex_token_report.py --compare 2026-07,2026-08 2026-11,2026-12
```

Compressed logs (`.jsonl.zst`) need the `zstd` binary.
