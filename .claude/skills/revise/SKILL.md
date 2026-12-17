---
name: revise
description: Use when an open PR on an agent branch needs more work. A reviewer requested changes, someone commented /revise, the owner answered a decision, CI failed, or the branch conflicts with main. Fixes each point on the same branch, answers every thread, and hands the PR back.
---

# Revise

A review, a `/revise` comment and a ticked decision are the person steering. Do
what they say on the same branch and PR. Never open a second PR for the same
issue.

A revision must not merge half done. The worker workflow turns auto-merge off
before it starts you; in a session, do it first: `gh pr merge <pr> --disable-auto`.

## Steps

1. **Get the branch:** `git fetch origin && git checkout <branch>` (or the task's
   worktree). Read the PR and its issue: `gh pr view <branch> --comments`.
2. **Read what is wrong**, by reason:
   - **review:** every review and thread that is not resolved;
     ```bash
     gh api repos/<owner>/<repo>/pulls/<pr>/reviews --jq '.[] | {user: .user.login, state, body}'
     gh api graphql -f query='query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){reviewThreads(first:100){nodes{id isResolved comments(first:20){nodes{author{login} path line body}}}}}}}' -f o=<owner> -f r=<repo> -F n=<pr>
     ```
     every `/revise` comment newer than the branch's last commit, from an
     owner, member or collaborator only;
     ```bash
     gh api repos/<owner>/<repo>/issues/<pr>/comments --jq '.[] | select(.body | startswith("/revise")) | {id, at: .created_at, who: .user.login, role: .author_association, body}'
     ```
     and every decision for you in the PR body whose tick differs from the applied choice
     (use the recommendation until the first revision).
   - **ci:** `gh pr checks <pr>`, then `gh run view <run-id> --log-failed`.
     Find the cause with `debug` before changing code; never retry or skip to get green.
   - **hygiene:** run `python3 <skills-dir>/dispatch/factory.py hygiene <pr>`.
     Fix the reported prose or add evidence from a run. Preserve the owner’s
     choices and ticks. If only the PR text changed, edit it in place.
     To correct a commit message, reword it on this task branch and verify
     the final tree matches the tree before the rebase.
   - **conflict:** `git rebase origin/main`. Keep both sides' intent. Regenerate
     lockfiles; never hand-merge them.
3. **Fix each point** in its own commit where that is easy. Stay inside the
   issue's scope. If the reviewer is wrong, don't change the code: reply with
   the evidence. If they ask for more than the issue covers, do it only when it
   is small; otherwise reply that it needs its own task and why.
   Keep a directions revision limited to the mockups. Preserve the issue’s
   option count and the owner’s tick. Any displayed option is ready to choose. In a UI build, recapture
   changed screens and refresh the independent design scorecard.
   For an answered decision outside a directions PR, redo the plan or the code on the ticked option,
   then move the question’s single `(applied)` marker to that option. A `/revise` that
   answers a decision in words becomes a new option: add it, build on it, mark
   it `(applied)`, and leave the tick to the owner.
4. **Run `scripts/check.sh`.** For changed behaviour, refresh the evidence (`prove`).
5. **Push.** `--force-with-lease` only after a rebase, including one to reword a flagged commit on your task branch.
   If the host supplies a preview, replace the earlier URL under Evidence with
   the deployment for this commit. Recheck the changed journey before handoff.
6. **Answer every thread** with what you did, then resolve it. A `/revise`
   comment gets a reply comment on the PR.
   ```bash
   gh api graphql -f query='mutation($id:ID!,$b:String!){addPullRequestReviewThreadReply(input:{pullRequestReviewThreadId:$id,body:$b}){comment{id}}}' -f id=<thread id> -f b="<what changed, or why not>"
   gh api graphql -f query='mutation($id:ID!){resolveReviewThread(input:{threadId:$id}){thread{isResolved}}}' -f id=<thread id>
   ```
   Update the PR body if the summary, evidence or assumptions changed (`pr`).
7. **Hand the PR back**, by reason:
   - **review:** leave auto-merge off, so the fix waits for the person who
     asked. Request their review again if they left one:
     `gh api --method POST repos/<owner>/<repo>/pulls/<pr>/requested_reviewers -f "reviewers[]=<login>"`
   - **ci, hygiene, conflict:** `python3 <skills-dir>/dispatch/factory.py automerge <pr>`.
     It turns auto-merge back on only if the PR is still safe.
8. **Learn from it.** If a tool could have caught what the reviewer caught, add
   that check in this PR when it is a few lines. A correction of taste or
   judgement goes into `CODING_STANDARDS.md`. A bigger fix is a `retro`.

## Never

- Resolve a thread without answering it, or dismiss a review.
- Tick or untick a decision's box, or mark an option `(applied)` before the
  work matches it.
- Merge by hand, turn auto-merge on yourself, or change who must approve.
- Rewrite history except to rebase on the base branch or reword a flagged commit.
- Claim a fix you did not run.
