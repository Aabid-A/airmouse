# Worker brief for {repo}

Issue #{issue} is already claimed for you. Work on that issue in its own
worktree and stay within its Files. {instruction} Record assumptions in the PR and follow the Stuck rule
if you cannot proceed.

Use `scripts/check.sh --quick` when the project supports it. Run full checks for proof.

{routing}

Set the worker model and effort when launching the session. For Claude Code
use `--model`, `--effort` and `--max-budget-usd` with the routed step values above.
For another CLI use its model and effort flags and enforce the same spend cap.
Use each review model in a fresh context and record any harness fallback in
the PR. End with the PR URL or the reason you stopped.
