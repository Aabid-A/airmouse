#!/usr/bin/env python3
"""Check the project's speed budgets: factory.json "perf", one entry per measured number.

    "perf": [
      {"name": "frame time p95", "command": "python3 -m app.bench --clip tests/fixtures/swipe.mp4",
       "metric": "p95_ms", "max": 33},
      {"name": "frames per second", "command": "python3 -m app.bench --clip tests/fixtures/swipe.mp4",
       "metric": "fps", "min": 28, "timeout": 120}
    ]

Each command prints a JSON object as the last line of its output. The named metric must
be a number within "max" and/or "min". A command that fails, times out or prints no such
number fails the check: a budget nobody can measure protects nothing.
Run with no budgets configured, it says so and passes.
"""
import json
import math
from pathlib import Path
import shlex
import subprocess
import sys

KEYS = {"name", "command", "metric", "max", "min", "timeout"}


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def budgets(root):
    path = root / "factory.json"
    if not path.is_file():
        return []
    try:
        rows = json.loads(path.read_text(encoding="utf-8")).get("perf", [])
    except (ValueError, AttributeError):
        raise SystemExit("factory.json must be a JSON object")
    if not isinstance(rows, list):
        raise SystemExit('factory.json "perf" must be a list of budgets')
    for i, row in enumerate(rows):
        where = f'factory.json "perf"[{i}]'
        if not isinstance(row, dict) or row.keys() - KEYS:
            raise SystemExit(f"{where}: unknown keys; use {sorted(KEYS)}")
        for key in ("name", "command", "metric"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise SystemExit(f"{where}: {key} must be a non-empty string")
        if "max" not in row and "min" not in row:
            raise SystemExit(f"{where}: give a max, a min or both")
        for key in ("max", "min", "timeout"):
            if key in row and not number(row[key]):
                raise SystemExit(f"{where}: {key} must be a number")
    return rows


def measure(row, root):
    """The metric's value, or the reason there is none."""
    try:
        run = subprocess.run(shlex.split(row["command"]), cwd=root, capture_output=True, text=True,
                             timeout=row.get("timeout", 300))
    except subprocess.TimeoutExpired:
        return None, f"timed out after {row.get('timeout', 300)}s"
    except OSError as e:
        return None, f"could not start: {e}"
    if run.returncode:
        tail = (run.stderr or run.stdout).strip().splitlines()[-1:] or [""]
        return None, f"exit {run.returncode}: {tail[0]}"
    lines = run.stdout.strip().splitlines()
    try:
        value = json.loads(lines[-1])[row["metric"]] if lines else None
    except (ValueError, TypeError, KeyError):
        value = None
    if not number(value):
        return None, f'the last output line has no number "{row["metric"]}"'
    return value, None


def main():
    root = Path.cwd()
    rows = budgets(root)
    if not rows:
        print('perf: no speed budgets in factory.json "perf"')
        return 0
    failed = 0
    for row in rows:
        value, why = measure(row, root)
        limits = ", ".join(f"{k} {row[k]:g}" for k in ("min", "max") if k in row)
        if why:
            failed = 1
            print(f"FAIL  {row['name']}: {why}")
        elif ("max" in row and value > row["max"]) or ("min" in row and value < row["min"]):
            failed = 1
            print(f"FAIL  {row['name']}: {row['metric']} {value:g} ({limits})")
        else:
            print(f"ok    {row['name']}: {row['metric']} {value:g} ({limits})")
    return failed


if __name__ == "__main__":
    sys.exit(main())
