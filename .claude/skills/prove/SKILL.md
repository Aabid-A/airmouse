---
name: prove
description: Use after building or fixing runtime behavior, before shipping. Records evidence of the failure before the fix and the success after it, as screenshots, command output or logs, so a reviewer doesn't have to trust the agent.
---

# Prove

A reviewer should be able to see the change work without running it.

## Steps

1. **Run the repo checks**: `scripts/check.sh`. Fix failures. Follow
   `TESTING.md`: every change in behaviour gets a test that fails without it,
   written first where there is a seam; a test is the best before/after evidence.
   If the project has a `verify-<app>` skill, launch and drive the app with it.
   If it has none and you had to improvise, suggest `create-verification-skill`.
2. **Capture BEFORE** (cheapest while the bug still exists): reproduce the
   problem and save evidence in `.artifacts/<task>/before.*`.
   - UI: screenshot with whatever the harness offers (a browser tool or computer
     use). With none, run a headless Playwright script (Node) instead; it works
     with any harness. If you can capture nothing, say so in the evidence file.
   - CLI/API: exact command and output.
   - Performance: a measured number, from the project's speed budgets in
     `factory.json` `"perf"` where it has them (`python3 scripts/perf-check.py`).
3. **Make the fix.** For a bug whose cause you have not proven, run `debug` first.
4. **Capture AFTER** the same way into `.artifacts/<task>/after.*`, same steps.
5. **Write `.artifacts/<task>/evidence.md`:** what was reproduced, what changed,
   a before/after pair per behavior, and what you could NOT verify.

## Rules

- If you can't reproduce a reported bug, say so. Don't fix a bug you haven't seen.
- Docs-only changes: verify links and runnable examples instead.
- Keep `.artifacts/` gitignored. Upload screenshots only to a host named in
  `AGENTS.md` Conventions; with none, describe them in the PR. Never a public host.
- Never claim a pass you didn't observe.
