"""Offline tests with synthetic logs. Run: python3 -m unittest discover -s tests"""

import json
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "codex_token_report.py"


def call(total, context, cached, output):
    usage = {"input_tokens": context, "cached_input_tokens": cached, "output_tokens": output}
    info = {"total_token_usage": {"total_tokens": total}, "last_token_usage": usage}
    return {"type": "event_msg", "payload": {"type": "token_count", "info": info}}


def write_session(root, month, name, source, calls):
    folder = Path(root, *month.split("-"), "01")
    folder.mkdir(parents=True, exist_ok=True)
    records = [{"type": "session_meta", "payload": {"source": source}}, *calls]
    lines = [json.dumps(record, separators=(",", ":")) for record in records]
    (folder / f"rollout-{name}.jsonl").write_text("\n".join(lines) + "\n")


def report(root, *args):
    command = [sys.executable, str(SCRIPT), "--root", str(root), *args]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout


def cells(output, label):
    line = next(line for line in output.splitlines() if line.startswith(label))
    return line[len(label):].split()


class TokenReport(unittest.TestCase):
    def test_counts_calls_and_skips_repeated_events(self):
        with tempfile.TemporaryDirectory() as root:
            first = call(1100, 1000, 600, 100)
            write_session(root, "2026-07", "a", "cli", [first, first, call(3300, 2000, 1800, 200)])
            self.assertEqual(
                cells(report(root), "2026-07 main"),
                ["1", "2", "80.0", "1,500", "300", "150"],
            )

    def test_separates_session_kinds(self):
        with tempfile.TemporaryDirectory() as root:
            calls = [call(110, 100, 0, 10)]
            write_session(root, "2026-07", "a", "cli", calls)
            write_session(root, "2026-07", "b", {"subagent": "guardian"}, calls)
            write_session(root, "2026-07", "c", {"subagent": "thread_spawn"}, calls)
            output = report(root)
            for kind in ("main", "review", "sub"):
                self.assertEqual(cells(output, f"2026-07 {kind}")[0], "1")

    def test_compare_adds_months_of_main_sessions(self):
        with tempfile.TemporaryDirectory() as root:
            write_session(root, "2026-07", "a", "cli", [call(110, 100, 0, 10)])
            write_session(root, "2026-08", "b", "cli", [call(330, 300, 0, 30)])
            write_session(root, "2026-11", "c", "cli", [call(210, 200, 150, 10)])
            output = report(root, "--compare", "2026-07,2026-08", "2026-11")
            self.assertEqual(cells(output, "2026-07,2026-08"), ["2", "2", "0.0", "200", "200", "20"])


class Templates(unittest.TestCase):
    def test_heartbeat_template_is_valid_toml_and_checks_the_gate(self):
        data = tomllib.loads((ROOT / "templates" / "heartbeat-automation.toml").read_text())
        self.assertIn("owner gate", data["prompt"])

    def test_readme_links_point_to_existing_files(self):
        links = re.findall(r"\]\((?!https?://|#)([^)#]+)", (ROOT / "README.md").read_text())
        self.assertTrue(links)
        for link in links:
            self.assertTrue((ROOT / link).exists(), link)


if __name__ == "__main__":
    unittest.main()
