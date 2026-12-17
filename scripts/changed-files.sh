#!/usr/bin/env bash
# NUL-separated paths from the comparison commit through the current working tree.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
if [ -n "${CHECK_BASE:-}" ]; then
  commit=$(git rev-parse --verify --end-of-options "$CHECK_BASE^{commit}")
  base=$(git merge-base HEAD "$commit")
else
  # On a first push without the remote default, check all project files.
  base=$(git hash-object -t tree /dev/null)
  for ref in refs/remotes/origin/HEAD refs/remotes/origin/main refs/remotes/origin/master; do
    if commit=$(git rev-parse --verify -q "$ref^{commit}"); then
      base=$(git merge-base HEAD "$commit")
      break
    fi
  done
fi
git diff --name-only --no-renames -z "$base" --
git ls-files --others --exclude-standard -z
