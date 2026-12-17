---
name: ship
description: Use when a change is done and proven and the task calls for a pull request. Commits, rebases, pushes, opens the PR with evidence, runs the review loop, and turns on auto-merge when the PR is safe. Never merges by hand.
---

# Ship

Only ship when the task calls for a PR. A review, an explanation or a local
experiment does not.

## Steps

1. Confirm you're on your task branch, not `main` (`git branch --show-current`).
2. Read your own diff (`git diff origin/main...`). Remove debug code and
   unrelated edits.
3. Commit: imperative subject, a body that says why, checked with `unslop`.
   Write the message to a file and `git commit -F <file>`.
4. `git fetch origin && git rebase origin/main`, then run `scripts/check.sh`.
   Don't ship on red. On a lockfile conflict, regenerate the file; never
   hand-merge it.
5. `git push -u origin <branch>`. After rebasing a pushed branch,
   `--force-with-lease` only.
6. **Open the PR** with `gh pr create`; the `pr` skill gives the title and body.
   A task PR says `Closes #<n>`; a plan PR says `Refs #<n>`.
   If Conventions names a preview host, check its deployment for the newly
   opened PR and current commit. Link it under Evidence and repeat the changed
   journey there before review. If deployment fails, record the local proof and the failure.
7. **Review your own work first:** `review-loop`, for code and executable
   workflow changes. A plan gets its direction review alone. Docs skip it. A
   person's time is the scarce resource; don't spend it on what a reviewer
   agent would have caught.
8. **Hand over:**
   ```bash
   gh issue edit <n> --add-label needs-review --remove-label in-progress
   python3 <skills-dir>/dispatch/factory.py automerge <pr>
   ```
   The script turns on auto-merge only for a safe PR: it says `Closes #<n>`,
   its merge danger is a two-way door, every decision for you is settled, it
   has no unticked "(needs you)" criteria and no requested changes, it changes
   no protected path, and `main` requires checks. A UI build also needs a passing
   design scorecard. The owner merges a directions PR after picking an option. A safe PR merges once the
   checks pass. Otherwise the script comments why and a person merges. If it
   leaves auto-merge off, leave it off: don't reword the PR or move a change
   out of a protected path to pass it. The same check runs again from `main`
   on every later push and edit, and turns auto-merge off if the PR stopped
   being safe.
9. End with the PR URL, the check result and the review-loop result.

## Never

- Merge (`gh pr merge` in any form), approve, or change the ruleset.
- Push to `main` or use plain `--force`.
- Open the PR with failing checks, or report a review pass that didn't happen.
