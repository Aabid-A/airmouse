"""Check the default branch, bisect a red run, and keep its incident current."""
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time
from urllib.parse import quote

from github import gh, gh_rows, post
from releases import default_history, git

MARKER = "<!-- factory-health -->"
TITLE = "Factory health"


def full_check(commit, timeout):
    """Run exactly this revision's full suite, leaving the caller's files alone."""
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp) / "checkout"
        git("worktree", "add", "--detach", "--quiet", str(tree), commit)
        try:
            # Each suite runs as it would on a push. Give changed-file checks
            # the revision's parent even when the default branch already advanced.
            parents = git("rev-list", "--parents", "-n1", commit).split()
            env = {k: v for k, v in os.environ.items()
                   if k not in {"GH_TOKEN", "GITHUB_TOKEN", "FACTORY_GH_TOKEN", "GITHUB_ENV",
                                "GITHUB_PATH", "GITHUB_OUTPUT", "GITHUB_STATE", "GITHUB_STEP_SUMMARY"}}
            env["CHECK_BASE"] = parents[1] if len(parents) > 1 else commit
            proc = subprocess.Popen(["bash", "scripts/check.sh"], cwd=tree, env=env, start_new_session=True)
            try:
                return "green" if proc.wait(timeout=timeout) == 0 else "red"
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
                return "timeout"
        finally:
            git("worktree", "remove", "--force", str(tree))


def last_green(repo, branch, ancestors):
    path = f"repos/{repo}/actions/workflows/factory-health.yml/runs?branch={quote(branch, safe='')}&status=success&per_page=100"
    runs = gh_rows(path, ".workflow_runs[] | {id, head_sha}")
    for run in runs:
        if run["head_sha"] not in ancestors:
            continue
        # An all-skipped workflow can have a successful conclusion.
        jobs = gh_rows(f"repos/{repo}/actions/runs/{run['id']}/jobs?per_page=100",
                       '.jobs[] | select(.name == "health" and .conclusion == "success") | {id}')
        if jobs:
            return run["head_sha"]
    return None


def health_issue(repo):
    query = ('.[] | select(.pull_request == null and .title == "Factory health")'
             ' | select(.user.login == "github-actions[bot]" or '
             '(.author_association | IN("OWNER", "MEMBER", "COLLABORATOR")))'
             ' | select((.body // "") | contains("<!-- factory-health -->")) | {number, state, body, labels: [.labels[].name]}')
    issues = gh_rows(f"repos/{repo}/issues?state=all&per_page=100", query)
    return next((row for row in issues if row["body"].startswith(MARKER + "\n")), None)


def update_issue(repo, branch, issue, sha, message, state="open"):
    remote = gh("api", f"repos/{repo}/git/ref/heads/{quote(branch, safe='/')}", "--jq", ".object.sha").strip()
    if remote != sha:
        raise SystemExit("The default branch advanced. Keep its newer incident state.")
    body = f"{MARKER}\nRevision: `{sha}`\n\n{message}"
    path = f"repos/{repo}/issues"
    if not issue:
        created = post(path, {"title": TITLE, "body": body, "labels": ["needs-human"]})
        return {"number": created["number"], "labels": ["needs-human"]}
    path += f"/{issue['number']}"
    if state == "open" and "needs-human" not in issue["labels"]:
        post(f"{path}/labels", {"labels": ["needs-human"]})
        issue["labels"].append("needs-human")
    post(path, {"body": body, "state": state}, method="PATCH")
    return issue


def health(repo, check_seconds, bisect_seconds, steps):
    branch, tip = default_history(repo)
    sha = git("rev-parse", "HEAD")
    # Actions checks out the event SHA. A delayed or re-run job must never
    # resolve a newer incident or become a green baseline without a check.
    if sha != tip:
        raise SystemExit("Checkout is behind the fetched default branch. Run health on its current tip.")
    result = full_check(sha, check_seconds)
    issue = health_issue(repo)
    if result == "green":
        if issue and issue["state"] == "open":
            update_issue(repo, branch, issue, sha, f"The full check on `{branch}` passed.", state="closed")
        print(f"Full check green at {sha}")
        return 0
    start = f"The full check on `{branch}` {'timed out' if result == 'timeout' else 'failed'} at `{sha}`."
    issue = update_issue(repo, branch, issue, sha, start + " Looking up the last green health run.")
    history = git("rev-list", "--first-parent", sha).splitlines()
    good = last_green(repo, branch, set(history))
    message = "No earlier green health run on this first-parent history. The first bad merge is unknown."
    if good == sha:
        message = "This revision previously passed. There is no new merge to bisect."
    elif good:
        commits = list(reversed(history[:history.index(good) + 1]))
        lo, hi = 0, len(commits) - 1
        deadline = time.monotonic() + bisect_seconds
        for probes_used in range(steps + 1):
            message = f"Last green `{commits[lo]}`. Failing end of range `{commits[hi]}`."
            if result == "timeout":
                message += " Check timed out. The first bad merge is unknown."
                break
            if hi == lo + 1:
                subject = git("show", "-s", "--format=%s", commits[hi])
                message += f"\n\nFirst bad merge or commit: `{commits[hi]}` — {subject}"
                break
            remaining = deadline - time.monotonic()
            if probes_used == steps or remaining <= 0:
                message += " Bisection budget reached. The first bad merge is unknown."
                break
            update_issue(repo, branch, issue, sha, start + "\n\n" + message + " Bisection in progress.")
            mid = (lo + hi) // 2
            probe = full_check(commits[mid], min(check_seconds, remaining))
            if probe == "timeout":
                message += " Probe timed out. The first bad merge is unknown."
                break
            if probe == "green":
                lo = mid
            else:
                hi = mid
    update_issue(repo, branch, issue, sha, start + "\n\n" + message)
    print(message)
    return 1
