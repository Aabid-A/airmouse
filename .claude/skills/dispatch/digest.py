"""The digest: one issue, rewritten in place, that tells the owner what needs them."""
import datetime
import os
import re

from github import GhError, gh, gh_rows, now, post
from ledger import month_spend, monthly_cap, summary
from safety import AUTOMERGE_MARK
from text import REFUSED_MARK, count, decisions, direction_pick, labels

TITLE = "Factory digest"
MARK = "<!-- factory-digest"
NOTE_MARK = "<!-- factory-digest-note -->"


def last_comment(repo, n):
    rows = gh_rows(f"repos/{repo}/issues/{n}/comments?per_page=100", ".[] | {id, body}")
    return (rows[-1]["body"] or "") if rows else ""


def first_line(text, limit=160):
    line = next((l.strip() for l in re.sub(r"<!--.*?-->", "", text, flags=re.S).splitlines() if l.strip()), "")
    return line if len(line) <= limit else line[:limit - 3].rstrip() + "..."


def why_waiting(repo, pr):
    """Why an open agent PR needs the owner, or "" when it will merge itself."""
    body = pr.get("body") or ""
    if re.fullmatch(r"agent/\d+-directions", pr.get("head", "")):
        pick = direction_pick(body)
        return f"merge the selected direction: {pick}" if pick else "pick one visual direction"
    states = [state for _, state in decisions(body)]
    if "unanswered" in states:
        return f"{count(states.count('unanswered'), 'decision')} to answer"
    if "unapplied" in states:
        return f"{count(states.count('unapplied'), 'answer')} not applied yet: comment `/revise`"
    if pr.get("auto"):
        return ""
    if not re.search(r"\b(closes|fixes|resolves) #\d+", pr.get("body") or "", re.I):
        return "a plan: merge it to start its tasks"
    said = [c["body"] for c in gh_rows(f"repos/{repo}/issues/{pr['number']}/comments?per_page=100", ".[] | {id, body}")
            if AUTOMERGE_MARK in (c["body"] or "")]
    if said:
        return first_line(said[-1]).split("because ", 1)[-1].rstrip(".")
    return "auto-merge is off and nothing says why"


def build(repo, a):
    """The digest's text and the numbers of everything that waits for the owner."""
    at = now()
    issues = gh_rows(f"repos/{repo}/issues?state=open&per_page=100",
                     ".[] | select(.pull_request | not) | {number, title, body, labels: [.labels[].name]}")
    prs = gh_rows(f"repos/{repo}/pulls?state=open&per_page=100",
                  ".[] | {number, title, body, head: .head.ref, labels: [.labels[].name], auto: (.auto_merge != null)}")
    old = next((i for i in issues if i.get("title") == TITLE and MARK in (i.get("body") or "")), None)
    stamp = re.search(r"<!-- factory-digest at=([^ ]+)", old["body"]) if old else None
    since = datetime.datetime.fromisoformat(stamp[1]) if stamp else at - datetime.timedelta(hours=a.hours)
    merged = []
    page = 1
    while True:
        rows = gh_rows(f"repos/{repo}/pulls?state=closed&sort=updated&direction=desc&per_page=100&page={page}",
                       ".[] | {number, title, merged_at, updated_at}", paginate=False)
        for row in rows:
            if row.get("merged_at") and datetime.datetime.fromisoformat(row["merged_at"].replace("Z", "+00:00")) > since:
                merged.append(row)
        if len(rows) < 100 or datetime.datetime.fromisoformat(rows[-1]["updated_at"].replace("Z", "+00:00")) <= since:
            break
        page += 1


    waiting, stuck = [], []
    for p in prs:
        if not str(p.get("head", "")).startswith("agent/"):
            continue  # a person's own branch is theirs
        if "needs-human" in labels(p):
            stuck.append((p["number"], p.get("title", ""), first_line(last_comment(repo, p["number"]))))
            continue
        why = why_waiting(repo, p)
        if why:
            waiting.append((p["number"], p.get("title", ""), why))
    for i in issues:
        if "needs-human" not in labels(i):
            continue
        said = last_comment(repo, i["number"])
        if REFUSED_MARK in said:
            waiting.append((i["number"], i.get("title", ""), "an idea that needs a grill session"))
        else:
            stuck.append((i["number"], i.get("title", ""), first_line(said) or "labelled needs-human"))

    def nums(label, also=None):
        return [i["number"] for i in issues if label in labels(i) and (also is None or also in labels(i))]

    def listed(rows):
        return [f"- #{n} {title}: {why}" for n, title, why in rows] or ["- Nothing."]

    def refs(ns):
        return f" ({', '.join(f'#{n}' for n in ns)})" if ns else ""
    building = nums("in-progress", "agent")
    review = [p["number"] for p in prs if str(p.get("head", "")).startswith("agent/")]
    window = "since the last digest" if stamp else f"in the last {count(a.hours, 'hour')}"
    lines = [f"Updated {at:%Y-%m-%d %H:%M} UTC. `factory.py digest` rewrites this issue; comments here are not read.", "",
             f"## Waiting for you ({len(waiting)})", "", *listed(waiting), "",
             f"## Stuck ({len(stuck)})", "", *listed(stuck), "",
             f"## Merged {window} ({len(merged)})", "",
             *([f"- #{p['number']} {p.get('title', '')}" for p in merged] or ["- Nothing."]), "",
             "## In flight", "",
             f"- Building: {len(building)} of {count(a.max_workers, 'worker')}{refs(building)}",
             f"- In review: {len(review)} of {a.max_open_prs}{refs(review)}",
             f"- Ready: {len(nums('ready'))}. Blocked: {len(nums('blocked'))}. Ideas to plan: {len(nums('idea'))}."]
    lines += ["", "## Factory ledger (last 30 days)", "", summary(repo)]
    cap = monthly_cap(os.environ)
    if cap is not None:
        spent, unknown = month_spend(repo)
        note = f" ({unknown} run(s) reported no cost)" if unknown else ""
        state = "spent: no model runs start until next month" if spent >= cap else "left"
        lines += ["", f"Model spend this month: USD {spent:.2f} of {cap:g}, {state}{note}."]
    needs = [n for n, _, _ in waiting + stuck]
    lines += ["", f"{MARK} at={at.isoformat()} waiting={','.join(map(str, needs))} -->"]
    return "\n".join(lines) + "\n", needs, old


def digest(repo, a):
    body, needs, old = build(repo.name, a)
    if repo.dry:
        print(body, end="")
        return 0
    if old:
        n = old["number"]
        post(f"repos/{repo.name}/issues/{n}", {"body": body}, "PATCH")
        seen = re.search(r"waiting=([\d,]*)", old["body"])
        before = {int(x) for x in seen.group(1).split(",") if x} if seen else set()
    else:
        n = post(f"repos/{repo.name}/issues", {"title": TITLE, "body": body})["number"]
        before = set()
        try:
            gh("issue", "pin", str(n), "--repo", repo.name)
        except GhError as e:
            print(f"warn  could not pin the digest: {e}")
    new = [x for x in needs if x not in before]
    if new:  # one comment, so GitHub tells the owner; the one before it goes
        for c in gh_rows(f"repos/{repo.name}/issues/{n}/comments?per_page=100", ".[] | {id, body}"):
            if NOTE_MARK in (c["body"] or ""):
                gh("api", "--method", "DELETE", f"repos/{repo.name}/issues/comments/{c['id']}")
        post(f"repos/{repo.name}/issues/{n}/comments",
             {"body": f"New since the last digest: {', '.join(f'#{x}' for x in new)}. {NOTE_MARK}"})
    print(f"digest #{n}: {len(needs)} waiting or stuck, {len(new)} new")
    return 0
