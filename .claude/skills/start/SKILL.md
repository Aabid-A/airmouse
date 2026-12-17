---
name: start
description: Use before editing a repository for a feature, fix, plan or docs change, and when asked to take the next issue or one by number. Claims the issue so nobody else takes it, then creates an isolated branch and worktree from origin/main. Not needed for read-only work.
---

# Start

One issue, one branch, one PR, one agent.

## 1. Claim the issue

Skip this if the issue was already claimed for you (a factory worker's is).

1. **Choose.** If one was named, use it. Otherwise take the first of
   `python3 <skills-dir>/dispatch/factory.py board --batch 1`: it is unblocked,
   has criteria and collides with nothing in flight.
2. **Read it:** `gh issue view <n> --comments`, plus the spec it names under
   `docs/plans/`. It must be open, unassigned and not `in-progress`.
3. **Claim it:**
   `gh issue edit <n> --add-label in-progress --remove-label ready --remove-label blocked`,
   and `--add-assignee @me` in a person's session. Read the issue again: if
   someone else claimed it in the same moment, undo yours and pick another.

A small ad-hoc task from a person in the session needs no issue.

## 2. Isolate

1. If the environment already gave this task its own branch or worktree
   (`git worktree list`, `git branch --show-current`), keep it and stop here.
2. `git fetch origin`
3. Name the branch `agent/<n>-<slug>` (`agent/42-vote-counting`; a plan is
   `agent/<n>-plan`; no issue: `agent/<slug>-<4 random chars>`). If the name
   exists, the work has been started: find its PR before going on.
4. Create it in a worktree outside the checkout or in a gitignored folder:
   `git worktree add <worktrees-dir>/<n>-<slug> -b agent/<n>-<slug> origin/main`.
   In CI the runner is already isolated: `git checkout -b agent/<n>-<slug> origin/main`.
5. `git branch --show-current` must print the new branch, never `main`.
   Install dependencies inside the worktree.

## Rules

- Never two issues in one branch, and never another agent's branch or worktree.
- Bigger than the issue says? Don't widen it. Build the part the criteria
  cover, and list the rest in the PR under Assumptions as a follow-up task.
- Worktrees don't isolate ports or databases. Check `lsof -i :<port>` shows
  your process, and run no schema experiments on a shared database.
- Giving an issue back: remove `in-progress`, add `ready`, unassign, and comment
  where you got to.
- Keep the worktree until the PR is merged or closed, then
  `git worktree remove <path>` and `git branch -D agent/<n>-<slug>`.
