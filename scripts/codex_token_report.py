#!/usr/bin/env python3
"""Monthly token report from local Codex session logs.

Reads ~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl[.zst] and prints, per month
and session kind, the number of model calls, the cache hit rate of the input,
the average context per call and the uncached input per call.

Session kinds:
  main   - sessions started by the user (desktop, CLI or IDE)
  sub    - subagents spawned by another session
  review - automatic approval reviews (guardian)

A subagent's log starts with its own session_meta and repeats the one of its
parent after it, so the first one decides the kind. A session can run for weeks,
so every call counts in the month (UTC) in which it was made.

Only token_count, session_meta and turn_context records are parsed, so the
script stays fast on large log folders. Compressed logs need the zstd binary.

Usage:
  python3 codex_token_report.py [--root ~/.codex/sessions] [--jobs 8]
         [--compare 2026-07,2026-08 2026-11,2026-12]
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import glob
import json
import os
import subprocess

PATTERN = '"type":"(token_count|session_meta|turn_context)"'


def read_records(path: str) -> list[dict]:
    if path.endswith(".zst"):
        cmd = ["sh", "-c", 'zstd -dc "$1" | grep -E "$2"', "sh", path, PATTERN]
    else:
        cmd = ["grep", "-E", PATTERN, path]
    out = subprocess.run(cmd, capture_output=True, text=True, errors="replace").stdout
    records = []
    for line in out.splitlines():
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return records


def session_kind(meta: dict) -> str:
    source = str(meta.get("source", ""))
    if "guardian" in source:
        return "review"
    if "thread_spawn" in source:
        return "sub"
    return "main"


def summarize(path: str) -> tuple[str, dict[str, collections.Counter]]:
    """Return the kind of one session and its sums per month of the call."""
    meta: dict = {}
    months: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    parts = path.split(os.sep)
    started = f"{parts[-4]}-{parts[-3]}"
    last_total = None
    for rec in read_records(path):
        payload = rec.get("payload", {})
        if rec.get("type") == "session_meta":
            meta = meta or payload
            continue
        if payload.get("type") != "token_count" or not payload.get("info"):
            continue
        info = payload["info"]
        total = info.get("total_token_usage", {}).get("total_tokens")
        if total == last_total:  # repeated event without a new model call
            continue
        last_total = total
        usage = info.get("last_token_usage", {})
        c = months[(rec.get("timestamp") or started)[:7]]
        c["calls"] += 1
        c["input"] += usage.get("input_tokens", 0)
        c["cached"] += usage.get("cached_input_tokens", 0)
        c["output"] += usage.get("output_tokens", 0)
    return session_kind(meta), months


def row(label: str, c: collections.Counter) -> str:
    calls = max(c["calls"], 1)
    uncached = c["input"] - c["cached"]
    hit = 100 * c["cached"] / max(c["input"], 1)
    return (f"{label:<22}{c['sessions']:>9}{c['calls']:>9}{hit:>9.1f}"
            f"{c['input'] / calls:>12,.0f}{uncached / calls:>12,.0f}{c['output'] / calls:>9,.0f}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.expanduser("~/.codex/sessions"))
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--compare", nargs=2, metavar=("BEFORE", "AFTER"),
                    help="two comma-separated month lists, e.g. 2026-07,2026-08 2026-11,2026-12")
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(args.root, "*", "*", "*", "rollout-*.jsonl*")))
    totals: dict[tuple[str, str], collections.Counter] = collections.defaultdict(collections.Counter)
    with cf.ThreadPoolExecutor(args.jobs) as pool:
        for kind, months in pool.map(summarize, files):
            for month, c in months.items():
                totals[(month, kind)].update(c, sessions=1)

    header = f"{'month / kind':<22}{'sessions':>9}{'calls':>9}{'cache %':>9}{'ctx/call':>12}{'uncached':>12}{'out':>9}"
    print(header)
    for key in sorted(totals):
        print(row(f"{key[0]} {key[1]}", totals[key]))

    if args.compare:
        print("\nmain sessions, per model call")
        print(header)
        for label in args.compare:
            months = label.split(",")
            c = collections.Counter()
            for m in months:
                c.update(totals.get((m, "main"), collections.Counter()))
            print(row(label, c))


if __name__ == "__main__":
    main()
