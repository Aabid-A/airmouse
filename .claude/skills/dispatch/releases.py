"""Draft release notes from first-parent history and tag an approved release merge."""
from collections import defaultdict
import json
import re
import subprocess
import sys
from urllib.parse import quote

from github import GhError, gh, gh_rows, issue_body, post


VERSION = re.compile(r"v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", re.ASCII)


def git(*args):
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    if result.returncode:
        raise SystemExit(result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout.strip()


def default_history(repo):
    branch = gh("api", f"repos/{repo}", "--jq", ".default_branch").strip()
    if git("rev-parse", "--is-shallow-repository") == "true":
        raise SystemExit("Fetch complete default-branch history and tags first.")
    tip = git("rev-parse", "--verify", f"refs/remotes/origin/{branch}^{{commit}}")
    return branch, tip


def release_range(tip):
    tags = {}
    for row in git("tag", "--merged", tip, "--format=%(refname:strip=2) %(objectname) %(*objectname)").splitlines():
        name, *objects = row.split()
        match = VERSION.fullmatch(name)
        if match:
            version = tuple(map(int, match.groups()))
            tags[objects[-1]] = max(version, tags.get(objects[-1], (0, 0, 0)))
    pending = set()
    for commit in git("rev-list", "--first-parent", tip).splitlines():
        if commit in tags:
            return tags[commit], pending
        pending.add(commit)
    return (0, 0, 0), pending


def task_kind(repo, number, kind, fallback):
    try:
        value = kind(issue_body(repo, number))
    except GhError as error:
        if "(HTTP 404)" in str(error) or str(error) == f"#{number} is not a task issue":
            return fallback
        raise
    return fallback if value == "unknown" else value


def draft(repo, branch, tip, kind):
    (major, minor, patch), pending = release_range(tip)
    groups = defaultdict(list)
    path = f"repos/{repo}/pulls?state=closed&base={quote(branch, safe='')}&per_page=100"
    query = ".[] | select(.merged_at) | {number, title, body, labels, merge_commit_sha, ref: .head.ref, origin: .head.repo.full_name}"
    for row in gh_rows(path, query):
        if row["merge_commit_sha"] not in pending:
            continue
        ref = row["ref"]
        if (row["origin"] == repo and ref.startswith("release/") and VERSION.fullmatch(ref[8:])
                and row["title"] == f"Release {ref[8:]}"):
            continue  # a superseded changelog PR
        category = kind(row)
        task = re.fullmatch(r"agent/(\d+)-(.+)", ref)
        if task and row["origin"] == repo:
            category = "docs" if task[2] == "plan" else task_kind(repo, task[1], kind, category)
        if category == "unknown":
            closing = re.search(r"\b(?:closes|fixes|resolves) #(\d+)\b", row["body"] or "", re.I)
            if closing:
                category = task_kind(repo, closing[1], kind, category)
        groups[category].append((row["number"], " ".join(row["title"].split())))
    if "feature" in groups:
        minor, patch = minor + 1, 0
    else:
        patch += 1
    return f"v{major}.{minor}.{patch}", groups


def notes(version, groups):
    lines = [f"## {version}"]
    for group, rows in sorted(groups.items()):
        lines.extend(["", f"### {group.capitalize()}", ""])
        lines.extend(f"- {title} (#{number})" for number, title in sorted(rows))
    return "\n".join(lines)


def tag_release(repo, branch, tip, pr, kind):
    data = json.loads(gh("api", f"repos/{repo}/pulls/{pr}"))
    ref = data["head"]["ref"]
    version = ref.removeprefix("release/")
    sha = data["merge_commit_sha"] or ""
    if not (data["merged_at"] and data["state"] == "closed" and data["base"]["ref"] == branch
            and (data["head"].get("repo") or {}).get("full_name") == repo
            and ref == f"release/{version}" and version.startswith("v") and VERSION.fullmatch(version)
            and data["title"] == f"Release {version}" and re.fullmatch("[0-9a-f]{40}", sha)
            and sha in git("rev-list", "--first-parent", tip).splitlines()):
        raise SystemExit("Expected a merged release PR from this repository into its default branch.")
    if data["changed_files"] != 1 or git("diff", "--name-only", f"{sha}^1", sha) != "CHANGELOG.md":
        raise SystemExit("A release PR must change CHANGELOG.md only.")
    changelog = git("show", f"{sha}:CHANGELOG.md")
    first = re.search(r"^## (.+)$", changelog, re.M)
    if not first or first[1] != version:
        raise SystemExit(f"Expected {version} at the top of CHANGELOG.md.")
    tag = f"refs/tags/{version}"
    refs = json.loads(gh("api", f"repos/{repo}/git/matching-refs/tags/{version}"))
    for existing in refs:
        if existing["ref"] == tag:
            obj = existing["object"]
            while obj["type"] == "tag":
                obj = json.loads(gh("api", f"repos/{repo}/git/tags/{obj['sha']}"))["object"]
            if obj["sha"] != sha:
                raise SystemExit(f"{version} already points elsewhere.")
            print(f"{version} already tags {sha}")
            return
    expected, groups = draft(repo, branch, f"{sha}^1", kind)
    section = re.split(r"^## ", changelog[first.end():], maxsplit=1, flags=re.M)[0]
    mentioned = sorted(map(int, re.findall(r"\(#(\d+)\)\s*$", section, re.M)))
    merged = sorted(number for rows in groups.values() for number, _ in rows)
    if expected != version or not merged or mentioned != merged:
        raise SystemExit("Release notes are stale. Refresh the changelog against the default branch in a new PR.")
    post(f"repos/{repo}/git/refs", {"ref": tag, "sha": sha})
    print(f"Tagged {sha} as {version}")


def release(repo, pr, kind):
    branch, tip = default_history(repo)
    if pr:
        tag_release(repo, branch, tip, pr, kind)
        return 0
    version, groups = draft(repo, branch, tip, kind)
    if not groups:
        print("No merged PRs to release.", file=sys.stderr)
        return 0
    print(notes(version, groups))
    return 0
