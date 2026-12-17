"""Calls to GitHub through `gh`, the project's settings file, and the clock."""
import datetime
import json
import os
import subprocess


class GhError(RuntimeError):
    pass


def gh(*args, stdin=None):
    out = subprocess.run(["gh", *args], capture_output=True, text=True, input=stdin)
    if out.returncode != 0:
        raise GhError((out.stderr or out.stdout).strip()[:300])
    return out.stdout


def gh_rows(path, jq, paginate=True):
    """One JSON object per line, so paginated output parses."""
    args = ["api", "--paginate"] if paginate else ["api"]
    return [json.loads(l) for l in gh(*args, path, "--jq", jq).splitlines() if l.strip()]


def issue_body(repo, n):
    """Read task metadata from an issue. GitHub serves pull requests from this endpoint too."""
    row = gh("api", f"repos/{repo}/issues/{n}", "--jq", "select(.pull_request == null) | {title, body, state, deps: .issue_dependencies_summary, labels: [.labels[].name]}")
    if not row.strip():
        raise GhError(f"#{n} is not a task issue")
    return json.loads(row)


def post(path, payload, method="POST"):
    return json.loads(gh("api", "--method", method, path, "--input", "-", stdin=json.dumps(payload)) or "{}")


class Repo:
    """Every write goes through here, so --dry-run prints instead."""

    def __init__(self, name, dry=False):
        self.name, self.dry = name, dry

    def act(self, what, fn):
        if self.dry:
            print(f"dry-run: {what}")
            return None
        result = fn()
        print(what)
        return result

    def relabel(self, n, add=(), remove=()):
        def go():
            if add:
                post(f"repos/{self.name}/issues/{n}/labels", {"labels": list(add)})
            for label in remove:
                try:
                    gh("api", "--method", "DELETE", f"repos/{self.name}/issues/{n}/labels/{label}")
                except GhError:
                    pass  # the label wasn't there
        what = f"#{n}: " + " ".join([f"+{l}" for l in add] + [f"-{l}" for l in remove])
        return self.act(what, go)

    def comment(self, n, body):
        return self.act(f"#{n}: comment", lambda: post(f"repos/{self.name}/issues/{n}/comments", {"body": body}))


def current_repo():
    return gh("repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner").strip()


def config(root="."):
    """factory.json: the project's settings for these scripts. No file means no settings."""
    path = os.path.join(root, "factory.json")
    if not os.path.isfile(path):
        return {}
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except ValueError as e:
        raise SystemExit(f"factory.json is not valid JSON: {e}")
    if not isinstance(data, dict):
        raise SystemExit("factory.json must hold one JSON object")
    return data


def now():
    """The time in UTC. FACTORY_NOW fixes it, so a test can know what "since yesterday" means."""
    fixed = os.environ.get("FACTORY_NOW")
    if fixed:
        return datetime.datetime.fromisoformat(fixed.replace("Z", "+00:00"))
    return datetime.datetime.now(datetime.timezone.utc)
