---
name: review-loop
description: Use after opening a PR, before a person reviews it, to review it and iterate on the findings until the gate passes, within an iteration cap. Reviews on separate axes (standards, spec, direction, security where the diff is exposed, and design for UI) so one can't hide another.
---

# Review Loop

Success: the current commit passes the gate with no unresolved actionable
findings, and `scripts/check.sh` (or the repo's checks) passes. Default cap:
**5 iterations**.

This is the agents' own review. It runs before a person sees the PR, so that
their review is about direction and risk, not about what a clean read of the
diff would have caught.

## Choose a gate

Set in `AGENTS.md` under Conventions. Default is **A**.

### A. Review by axis (no paid tools)

Pin the diff: `git diff origin/main...HEAD` and `git log origin/main..HEAD --oneline`.
Fail early if the diff is empty.

Run **one review per axis, each in a fresh context that did not write the
code**, and keep their findings separate. Best: reviewer agents or subagents
in parallel. Set the model from `$REVIEW_MODEL` or the worker brief. For a
local lookup use `factory.py step review --builder-tier <tier>`.
Use the subagent model setting or your CLI's model flag (`claude -p --model`
for Claude Code). Start a separate CLI only when the harness enforces one
shared spend cap across builder and reviewer calls and includes all of their
usage in the worker's ledger report. Otherwise use a fresh context within
the existing job and record its model and the limitation in the PR. For the design axis use
`design-review`'s model and image input.


| Axis | Asks | Runs on |
|---|---|---|
| Standards | does the code follow the project's rules? | every code PR |
| Spec | does it meet the issue's criteria, including the planned experience, within scope? | every PR with a spec |
| Direction | does it follow `PRODUCT.md` and the owner's answers? | every PR a user would notice, and every plan PR |
| Design | do the screens hold up? | a diff that changes what a person sees |
| Security | can this be abused, leak, or run what it shouldn't? | a diff that touches input from outside, secrets, auth or permissions, dependencies, workflows, shell or subprocess calls, file paths, network or stored data |

Start the standards, spec and direction reviews with the diff, the task's spec
and its context pack (`factory.py brief <issue>` from the checkout). Include
the inputs for that axis in [reviewers.md](reviewers.md). Ask for conclusions
and cited hunks. The design reviewer follows the capture-only rubric.
Report each under its own heading (`## Standards`, `## Spec`, `## Direction`,
`## Security`, `## Design review`). Don't merge or rerank them.

**Bugs need proof.** A finding that says the code is *wrong* (crashes, wrong
result, broken criterion, security hole) counts only with a run that shows it:
a failing test, a repro script, or command output, run against the real code in
the reviewer's own worktree. Unproven bug claims are listed separately as
"unproven" and don't block. Standards findings and smells are judgement calls
and need no run, but are labelled as such. A PR claim without evidence is
an actionable finding. Quote the claim and name the missing result.

**Risky diffs get a safety check.** When the PR's merge danger is a one-way
door or a wide blast radius (data, schemas, public APIs, shared state), the
reviewer also: finds the one fact the change is safe because of (for example
"this only drops entries that are already dead"), proves it by running real
code, and lists what else could break beyond the diff (other callers, stored
data, wire formats, timing). Report how far the proof got: said, pointed at the
line, reasoned through, ran it, or reproduced it in the app.

### B. Review bot (e.g. Greptile)

Trigger the bot on the PR, wait for a result tied to the **current** commit
(ignore stale ones), read findings via `gh pr view` / `gh api`. Run gate A's
spec review as well; bots rarely know the spec.

## Cycle

1. Run the gate on the current commit.
2. If it passes, stop and report.
3. Fix each real finding in your branch. If a finding is wrong, say why in a
   PR comment; don't silently ignore it.
4. Rerun checks, commit, push (`--force-with-lease` only if you rebased).
5. Repeat until it passes or you hit the cap.

## After it passes

If a finding was something a tool could have caught, say so in the PR and
suggest a check (see the `retro` skill). That is how the brakes improve.

## Stopping honestly

At the cap, a timeout, or a missing integration: stop, and list the open
findings in a PR comment so the human reviewer sees them. Don't raise the cap
or claim success.

Review by axis adapted from Matt Pocock's `code-review` skill (MIT). Proof rule and
safety check adapted from pstack's `interrogate` and `blast-radius` skills by
Lauren Tan (MIT).
