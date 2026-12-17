---
name: debug
description: Use when something behaves wrongly and the cause is not yet known - a bug report, a failing test or CI job, a crash, a flaky result, or a slowdown. Finds the root cause by reproducing, narrowing and proving it before any fix, so the PR fixes the cause and not a symptom.
---

# Debug

A fix is only as good as the cause it names. Don't edit code to "see if it
helps": each change you can't explain is a new bug.

## 1. Reproduce

- Get the failure to happen on demand, with the smallest command you can:
  one test, one script, one input file. Write the exact command down.
- CI failure: read the failed log first (`gh run view <run-id> --log-failed`),
  then run the same command locally on the same commit. A failure you can't
  reproduce locally is usually environment: versions, env vars, file order,
  time zone, parallelism. Compare them before touching code.
- Flaky: run it in a loop (`for i in $(seq 50); do <cmd> || break; done`) and
  count failures. A flake is a bug with a hidden input; find the input.
- Can't reproduce at all: say so in the PR with what you tried. Don't fix a
  bug you haven't seen.

## 2. Narrow

Halve the search space each step, by evidence, not by reading and guessing.

- **In history:** if it used to work, `git bisect run <cmd>` finds the commit.
- **In the input:** shrink the failing input until removing anything more
  makes it pass.
- **In the code path:** add one log line or assertion at the midpoint of the
  path from input to wrong output. Is the state already wrong there? Move
  before it; otherwise after it. Remove the probes when done.
- **In the environment:** change one thing at a time (version, flag, data).

Write each hypothesis down before testing it, with the result. Two failed
guesses in a row means you are guessing: go back to narrowing.

## 3. Prove the cause

The cause is found when you can state it in one sentence ("the frame queue
drops the newest frame when it is full, so the cursor lags by the queue
length") and show it:

- A test that fails for that reason and no other, through the public
  interface (`TESTING.md`). This is the before evidence for `prove`.
- The one change that flips it, and nothing else in the diff.

## 4. Fix and check the blast radius

- Fix the cause, not the place it surfaced. If the right fix is out of the
  issue's scope, fix the symptom narrowly and name the real fix as a follow-up
  under Assumptions.
- Search for the same mistake elsewhere (`grep` the pattern). Fix the copies
  in scope; list the rest.
- Run the full `scripts/check.sh`, then the loop from step 1 again for a flake.

## 5. Record it

In the PR's Evidence: the reproduction command, the cause in one sentence, the
failing test before and passing after. If a tool could have caught it, say
which (`retro` turns that into a check).

## Never

- Retry, sleep or skip a test to get green.
- Catch and ignore an exception to make a crash go away.
- Widen a timeout or budget without the measured number and the reason under
  Assumptions.
- Ship a fix whose cause you can't state.
