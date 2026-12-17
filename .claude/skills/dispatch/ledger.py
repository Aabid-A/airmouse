"""Run costs and delivery outcomes in the Factory ledger issue's comments."""
import datetime
import json
import math
import re

from github import GhError, gh, gh_rows, now, post

TITLE = "Factory ledger"
MARK = "<!-- factory-ledger -->"
FIELDS = {"run", "issue", "pr", "mode", "step", "tier", "model", "type", "difficulty", "effort",
          "budget", "cost", "tokens", "turns", "duration", "result", "needs_human", "started_at", "revision"}
REVISION = "<!-- factory-revise -->"


def ledger_issue(repo):
    rows = gh_rows(f"repos/{repo}/issues?state=open&per_page=100",
                   '.[] | select(.pull_request == null and .title == "Factory ledger") | '
                   'select(.author_association == "OWNER" or .author_association == "MEMBER" or '
                   '.author_association == "COLLABORATOR" or (.locked and .user.type == "Bot")) | {number, body}')
    return next((r for r in rows if MARK in (r.get("body") or "")), None)


def ensure_ledger(repo):
    """Called by setup or a serialized sweep. Workers only append to the existing issue."""
    existing = ledger_issue(repo)
    if existing:
        return existing["number"]
    issue = post(f"repos/{repo}/issues", {
        "title": TITLE,
        "body": f"Each factory worker records its run here. The daily digest summarizes the results.\n\n{MARK}",
    })
    if (issue.get("user") or {}).get("type") == "Bot":
        gh("api", "--method", "PUT", f"repos/{repo}/issues/{issue['number']}/lock")
    return issue["number"]


def entries(repo, issue, since=None):
    query = f"repos/{repo}/issues/{issue['number']}/comments?per_page=100"
    writers = [int(n) for n in re.findall(r"<!-- ledger-writer (\d+) -->", issue["body"])]

    if since:
        query += "&since=" + since.strftime("%Y-%m-%dT%H:%M:%SZ")
    records = []
    for comment in gh_rows(query, '.[] | select(.author_association == "OWNER" or '
                           '.author_association == "MEMBER" or .author_association == "COLLABORATOR" or '
                           f'(.user.id as $id | {json.dumps(writers)} | index($id) != null)) | {{body}}'):
        try:
            record = json.loads(comment.get("body") or "")
        except ValueError:
            continue
        if isinstance(record, dict) and record.get("event") in {"run", "outcome"}:
            records.append(record)
    return records


def append(repo, issue, record):
    body = json.dumps(record, separators=(",", ":"), allow_nan=False)
    saved = post(f"repos/{repo}/issues/{issue['number']}/comments", {"body": body})
    user = saved.get("user") or {}
    if user.get("type") == "Bot" and isinstance(user.get("id"), int):
        marker = f"<!-- ledger-writer {user['id']} -->"
        if marker not in issue["body"]:
            # The server's POST response identifies our own authenticated installation.
            # Public comments cannot register an author. Do not rely on GitHub App associations.
            path = f"repos/{repo}/issues/{issue['number']}"
            current = gh("api", path, "--jq", ".body").rstrip()
            if marker not in current:
                post(path, {"body": f"{current}\n{marker}"}, "PATCH")


def require_ledger(repo):
    issue = ledger_issue(repo)
    if not issue:
        raise GhError("Run factory.py ledger init before starting workers.")
    return issue


def record_run(repo, record):
    issue = require_ledger(repo)
    if not record.get("run"):
        raise ValueError("The ledger needs a run ID, including its attempt.")
    if any(r.get("run") == record["run"] for r in entries(repo, issue) if r["event"] == "run"):
        return
    # Never persist raw model output, environment variables, prompts or credentials.
    append(repo, issue, {"event": "run", **{k: record.get(k) for k in sorted(FIELDS)}})


def revision_counts(repo, pr):
    reviews = gh_rows(f"repos/{repo}/pulls/{pr}/reviews?per_page=100",
                      '.[] | select(.author_association == "OWNER" or .author_association == "MEMBER" '
                      'or .author_association == "COLLABORATOR") | {id, state}')
    requests = {r["id"] for r in reviews if r.get("state") == "CHANGES_REQUESTED"}
    dismissed = {r["id"] for r in reviews if r.get("state") == "DISMISSED"}
    if dismissed:
        events = gh_rows(f"repos/{repo}/issues/{pr}/timeline?per_page=100",
                         '.[] | select(.event == "review_dismissed") | .dismissed_review')
        requests.update(e["review_id"] for e in events if e.get("review_id") in dismissed and (e.get("state") or "").upper() == "CHANGES_REQUESTED")
    comments = gh_rows(f"repos/{repo}/issues/{pr}/comments?per_page=100", ".[] | {body, author_association, id: .user.id}")
    requested = len(requests) + sum(
        bool(re.match(r"^/revise\b", c.get("body") or "", re.I))
        and c.get("author_association") in {"OWNER", "MEMBER", "COLLABORATOR"} for c in comments)
    automatic = 0
    writer_ids = None
    for comment in comments:
        if REVISION not in (comment.get("body") or ""):
            continue
        if comment.get("author_association") in {"OWNER", "MEMBER", "COLLABORATOR"}:
            automatic += 1
        elif comment.get("id"):
            if writer_ids is None:
                issue = ledger_issue(repo) or {}
                writer_ids = re.findall(r"<!-- ledger-writer (\d+) -->", issue.get("body", ""))
            automatic += str(comment["id"]) in writer_ids
    return automatic, requested


def record_outcomes(repo, prs):
    if not prs:
        return
    issue = require_ledger(repo)
    records = entries(repo, issue)
    seen = {(r["pr"], r["closed_at"]) for r in records if r["event"] == "outcome"}
    for pr, closed_at in prs.items():
        if (pr, closed_at) not in seen:
            add_outcome(repo, issue, pr, records)


def add_outcome(repo, issue, pr, records):
    info = json.loads(gh("api", f"repos/{repo}/pulls/{pr}"))
    task = re.match(r"agent/(\d+)-", info["head"]["ref"])
    if not task or info["state"] != "closed" or (info["head"].get("repo") or {}).get("full_name") != repo:
        return
    automatic, requested = revision_counts(repo, pr)
    builds = matching_builds(records, pr, int(task[1]))
    origin = min(builds, key=lambda r: timestamp(r["started_at"]), default={})
    attribution = {k: origin.get(k) for k in ("tier", "type", "difficulty", "started_at")}
    append(repo, issue, {"event": "outcome", **attribution, "build_attempts": len(builds), "issue": int(task[1]), "pr": pr, "opened_at": info["created_at"],
                         "closed_at": info["closed_at"], "merged_at": info.get("merged_at"),
                         "result": "merged" if info.get("merged_at") else "closed",
                         "automatic_revisions": automatic, "change_requests": requested})


def timestamp(value):
    return datetime.datetime.fromisoformat(value.replace("Z", "+00:00")) if value else None


def matching_builds(records, pr, issue):
    return [r for r in records if r.get("mode") in ("build", "plan") and r.get("started_at")
            and (str(r.get("pr")) == str(pr) or (not r.get("pr") and str(r.get("issue")) == str(issue)))]


def summarize(records):
    """Group runs by their actual tier. Attribute each PR to its first build (or plan)."""
    groups, runs, outcomes = {}, {}, {}
    for row in records:
        if row["event"] == "run" and row.get("run"):
            runs[str(row["run"])] = row
        elif row["event"] == "outcome" and row.get("pr"):
            outcomes[row["pr"]] = row

    def group(row):
        key = (row.get("tier") or "unknown", row.get("type") or "unknown")
        return groups.setdefault(key, {"runs": [], "outcomes": [], "to_pr": [], "to_merge": []})

    for run in runs.values():
        group(run)["runs"].append(run)
    flags = {}
    for run in runs.values():
        if run.get("difficulty") == "easy" and run.get("mode") == "revise" and (run.get("revision") or 0) >= 2:
            key = run.get("pr") or run.get("issue")
            flags[key] = max(run["revision"], flags.get(key, 0))
    for pr, row in outcomes.items():
        builds = matching_builds(runs.values(), pr, row.get("issue"))
        initial = row if row.get("started_at") else min(builds, key=lambda r: timestamp(r["started_at"]), default={})
        g = group(initial)
        revisions = row.get("automatic_revisions", 0) + row.get("change_requests", 0)
        g["outcomes"].append(row["result"] == "merged" and revisions == 0
                             and max(row.get("build_attempts", 0), len(builds)) == 1
                             and not any(r.get("result") in ("failure", "cancelled") for r in builds))
        if initial.get("difficulty") == "easy" and revisions >= 2:
            flags[pr] = max(revisions, flags.get(pr, 0))
        started = timestamp(initial.get("started_at"))
        if started:
            for field, metric in (("opened_at", "to_pr"), ("merged_at", "to_merge")):
                end = timestamp(row.get(field))
                if end and end >= started:
                    g[metric].append((end - started).total_seconds())

    if not groups:
        return "No recorded runs or PR outcomes in this period."
    lines = ["| Tier | Type | Runs | Cost (USD) | First-try merges / closed PRs | Mean time to PR | Mean time to merge |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for (tier, kind), g in sorted(groups.items()):
        costs = [r["cost"] for r in g["runs"] if isinstance(r.get("cost"), (int, float))]
        unknown = len(g["runs"]) - len(costs)
        cost = f"{sum(costs):.4f}" if costs else "unknown"
        if costs and unknown:
            cost += f" + {unknown} unknown"
        times = [f"{sum(g[k]) / len(g[k]):.0f}s" if g[k] else "—" for k in ("to_pr", "to_merge")]
        lines.append(f"| {tier} | {kind} | {len(g['runs'])} | {cost} | {sum(g['outcomes'])}/{len(g['outcomes'])} | "
                     f"{times[0]} | {times[1]} |")
    if flags:
        lines.append("\nEasy tasks with at least two revisions: " + ", ".join(f"#{n} ({v} revisions)" for n, v in flags.items()))
    return "\n".join(lines)


def month_spend(repo, when=None):
    """Known spend since the first of this month (UTC), and how many runs reported no cost."""
    issue = ledger_issue(repo)
    if not issue:
        return 0.0, 0
    when = when or now()
    start = when.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    # A run counts in the month its ledger comment was written.
    runs = [r for r in entries(repo, issue, start) if r["event"] == "run"]
    costs = [r["cost"] for r in runs if isinstance(r.get("cost"), (int, float)) and math.isfinite(r["cost"])]
    return float(sum(costs)), len(runs) - len(costs)


def monthly_cap(env):
    """FACTORY_MONTHLY_BUDGET_USD as a positive number, or None when unset."""
    raw = (env.get("FACTORY_MONTHLY_BUDGET_USD") or "").strip()
    if not raw:
        return None
    try:
        cap = float(raw)
    except ValueError:
        raise SystemExit(f"FACTORY_MONTHLY_BUDGET_USD must be a number, not {raw!r}")
    if not math.isfinite(cap) or cap <= 0:
        raise SystemExit("FACTORY_MONTHLY_BUDGET_USD must be a positive number")
    return cap


def over_budget(repo, env):
    """The reason to start no model run this month, or None."""
    cap = monthly_cap(env)
    if cap is None:
        return None
    spent, _ = month_spend(repo)
    if spent >= cap:
        return f"the monthly model budget is spent: USD {spent:.2f} of {cap:g} (FACTORY_MONTHLY_BUDGET_USD)"
    return None


def summary(repo, days=30):
    issue = ledger_issue(repo)
    return summarize(entries(repo, issue, now() - datetime.timedelta(days=days)) if issue else [])
