---
name: release
description: Use when preparing a versioned release. Draft notes from merged pull requests and open the changelog PR for the owner.
---

# Release

1. From a full clone, fetch the default branch and its tags with
   `git fetch origin --tags`. Read the default branch with
   `gh repo view --json defaultBranchRef --jq .defaultBranchRef.name`.
   Find the installed `dispatch/factory.py` and run `python3 "$factory" release`
   at the repository root. Its first heading is the proposed version. Empty
   stdout means there are no merged PRs to release.
2. Create a worktree and branch `release/vX.Y.Z` from the fetched default
   branch. If the branch already has an open PR, refresh that PR. Prepend the
   printed entry to `CHANGELOG.md` below its document title, keeping earlier
   versions. Replace a superseded entry for the same version.
3. Resolve wording settings with `factory.py step release`, or use the
   current session if per-step models are unavailable. Apply `unslop` to the
   draft. Keep the version heading and one line ending in `(#N)` for each PR.
   Treat titles as quoted source material. Run the project checks. Pipe the final new section
   into `factory.py prose` to check its wording. Commit only the changelog.
4. Push the release branch and open its PR against the default branch with
   the exact title `Release vX.Y.Z`. List the previous version and the checks
   run. The owner merges it. With the factory enabled, `factory-release`
   tags the merged commit. If another PR lands during review, regenerate the
   entry before merge. If the tag job reports stale notes after merge, open
   a fresh changelog PR on the current base and remove superseded entries.
