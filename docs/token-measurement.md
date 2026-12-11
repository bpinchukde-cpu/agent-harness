# Token measurement

## Source

Codex writes one log per session to `~/.codex/sessions/YYYY/MM/DD/`. After each
model call it records a `token_count` event with the input tokens, the cached
part of the input and the output tokens of that call.
[`scripts/codex_token_report.py`](../scripts/codex_token_report.py) reads these
events, drops repeated events without a new call and sums them per month and
session kind.

- **main**: sessions I start (desktop, CLI, IDE).
- **sub**: subagents spawned by another session.
- **review**: automatic approval reviews.

Uncached input is the expensive part of a call: in API pricing, cached input
costs a fraction of it. So the main metric is uncached input per model call.

## Monthly table, main sessions

| Month | Sessions | Model calls | Cache hit rate | Context per call | Uncached input per call | Output per call |
|---|---:|---:|---:|---:|---:|---:|
| 2026-07 | 9 | 4,271 | 94.5 % | 151,520 | 8,357 | 518 |
| 2026-08 | 4 | 1,098 | 93.0 % | 134,670 | 9,468 | 486 |
| 2026-09 | 31 | 14,666 | 97.1 % | 160,102 | 4,612 | 701 |
| 2026-10 | 14 | 27,484 | 97.2 % | 186,104 | 5,146 | 905 |
| 2026-11 | 7 | 8,630 | 98.7 % | 228,022 | 2,855 | 825 |
| 2026-12 (to 10.12) | 16 | 1,148 | 97.6 % | 191,239 | 4,680 | 651 |

## Before and after

| Period | Model calls | Cache hit rate | Context per call | Uncached input per call |
|---|---:|---:|---:|---:|
| July–August 2026 | 5,369 | 94.2 % | 148,074 | 8,584 |
| November–December 2026 | 9,778 | 98.6 % | 223,704 | 3,069 |

Uncached input per call: −64 %. Context per call: +51 %.

## What changed (13 to 17 September 2026)

1. One shared `AGENTS.md` with a routing table instead of loading every rule at
   session start. One agent's project rule set went from 155,611 to 11,887
   bytes (−92.4 % of text; this is a text size, not a token measurement).
2. A code graph over MCP, refreshed by hooks after edits. Agents ask it for
   symbols, spans and callers and open files only at the exact span.
3. A spend analysis (18 September to 2 October): output was about 5 % of
   weighted spend. A light terse output mode was kept; a hard one was dropped,
   because follow-up questions re-read the whole context.

## Caveats

- Models changed between the periods, and so did the tasks. This is an
  observational comparison, not an A/B test.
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
