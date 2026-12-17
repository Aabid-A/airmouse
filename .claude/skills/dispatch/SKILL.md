---
name: dispatch
description: Use when asked to run the board, see what is in flight or what waits for the owner, start several issues at once, or work out why the factory is idle. Explains the unattended loop that factory.py runs in GitHub Actions, the digest, and how to run the same loop from a session with subagents when Actions is off.
---

# Dispatch

`factory.py` in this folder is the orchestrator. It uses no model: it reads
GitHub and moves labels. You don't write feature code in this skill.

## The loop (GitHub Actions, `FACTORY_AGENTS` = `on`)

| Event | What runs | Result |
|---|---|---|
| issue labelled `idea` | `factory.py route`, then the planner (`plan`) | plan PR; or "needs a grill session" and `needs-human` for an idea too open to plan |
| plan PR merged | `factory.py dispatch` | task issues, `ready` or `blocked` |
| slot free, work `ready` | `factory.py dispatch` | issue labelled `agent` + `in-progress` |
| claimed directions issue | worker (`ui-design/directions.md`) | options PR for the owner, build issue blocked |
| issue labelled `agent` | worker (`start`, build, `prove`, `ship`) | PR, issue `needs-review` |
| reviewer requests changes, a `/revise` comment, CI or prose checks fail, code evidence is empty, branch conflicts | worker (`revise`) | new commits on the PR |
| a PR is pushed to or edited, or its auto-merge is turned on | `factory.py hygiene` and `automerge --recheck` | the `pr-hygiene` check; auto-merge off if the PR is not safe |
| safe PR goes green, or a person approves or merges | GitHub auto-merge | issue closed, next sweep |
| every day | `factory.py digest` | the pinned "Factory digest" issue, rewritten |

`dispatch` also runs every hour, so a missed event never stalls the loop.

Run `factory.py routes` for the default routing cells. `board` shows each
candidate's directions or build tier as `model`. `factory.py step review --builder-tier strong`
resolves a single step, including effort and budget. Set the same
`FACTORY_MODEL_*`, `FACTORY_EFFORT_*` and `FACTORY_BUDGET_*_USD` variables
locally as in Actions. Project overrides live in `factory.json` under `routing`;
the opt-in `frontier` tier (Fable) is reached only from there.

## Read the board

```bash
python3 <skills-dir>/dispatch/factory.py board              # the plan as JSON, changes nothing
python3 <skills-dir>/dispatch/factory.py dispatch --dry-run # what a sweep would do
```

`batch` is what would start now. Everything else carries its reason:
`held_because` (files overlap work in flight, or the batch is full),
`blocked_by`, `not_ready_because`. The rules are in the docstring of
`factory.py`. Nothing starts while the review queue is full
(`FACTORY_MAX_OPEN_PRS`): unreviewed PRs are the bottleneck, so more of them
only adds conflicts.

Why is nothing happening? In order: `FACTORY_AGENTS` is not `on`; the month's
model spend reached `FACTORY_MONTHLY_BUDGET_USD`; the review queue is full; every `ready` issue is held or blocked; an issue is
`needs-human`; an idea was refused and waits for a grill session; a PR waits
for the owner. `gh run list --workflow factory-dispatch` shows each sweep's
reasons.

## What waits for the owner

```bash
python3 <skills-dir>/dispatch/factory.py digest --dry-run   # print it; without the flag, rewrite the issue
```

The digest lists every PR and idea that needs the owner with the reason
(decisions to answer, a protected path, a plan to merge, a grill session),
what is stuck, what merged in the last day, and what is in flight against the
caps. Its 30-day ledger groups run costs and delivery times by tier and Type,
and flags easy tasks that took two or more revisions. It lives in one pinned issue and comments there only when something new
waits. A PR is held from merging itself by `factory.py automerge`; the rules
and the list of protected paths are in `safety.py`, and a project adds its own
paths under `protected` in `factory.json`.

## Run it from a session (no Actions)

1. `factory.py dispatch` publishes merged plans and tidies the board. It also
   labels the next batch `agent`, which starts nothing without Actions, but
   marks the issues as claimed for you.
2. For each claimed issue, run `factory.py brief <issue>`. Use its output
   as the whole worker prompt. Its context pack points to the spec, files,
   Experience rows, decisions, domain terms and references named by the task. Launch a fresh worker with the model, effort
   and budget it gives you, in a worktree dedicated to that issue. If the
   harness cannot set a model per worker, use a CLI that accepts a model
   flag. Run one worker at a time if fresh concurrent sessions are unavailable.
3. When a PR needs changes, run `revise` on it from a fresh context.
4. Report per issue: PR link, check result, review-loop result, what is open.

## Never

- Start an issue the board holds, or give two workers overlapping files.
- Hand a worker this conversation; give it the brief.
- Merge by hand. Auto-merge on safe PRs, or a person, does that.
