#!/usr/bin/env python3
"""The factory's machinery. No model: it only reads GitHub and moves labels.

  factory.py board     [--repo o/r] [--batch N] [--from-file issues.json]
      Print the plan as JSON: batch, held, blocked, not_ready, busy, in_review. Changes nothing.
  factory.py dispatch  [--repo o/r] [--max-workers N] [--max-open-prs N] [--dry-run] [--from-file ...]
      One sweep: publish merged plans as issues, tidy the board, start workers in free slots.
  factory.py validate  [--plans docs/plans] [--changed-since BASE_SHA]
      Check every plan folder, or only folders changed since a commit. Print each problem.
  factory.py automerge <pr> [--repo o/r] [--recheck]
      Turn on auto-merge for a safe PR: a task PR, two-way door, every "decision for you"
      settled, no unticked "(needs you)", no requested changes, no protected path changed, and
      required checks on the base branch. UI builds need a passing design review. Anything else waits, with a comment
      saying why. --recheck is for a PR that changed
      since: it only ever turns auto-merge off.
  factory.py hygiene <pr> [--repo o/r]
      Check the branch, owner decisions, prose and code evidence with GitHub's PR data.
  factory.py prose [file ...]
      Check prose in files or standard input.
  factory.py refuse <issue> --why "<questions>" [--repo o/r]
      Turn an idea down until its direction is settled: a "needs a grill session" comment
      and the `needs-human` label.
  factory.py digest [--repo o/r] [--max-workers N] [--max-open-prs N] [--hours 24] [--dry-run]
      Rewrite the pinned "Factory digest" issue: what waits for the owner and why, what is
      stuck, what merged, what is in flight.
  factory.py release [--tag-pr PR]
      Print a versioned changelog entry, or tag the reviewed changelog PR at its merge commit.
  factory.py health [--check-seconds N] [--bisect-seconds N] [--max-probes N]
      Run the full suite on the default branch. On failure, bisect and update its incident.
  factory.py route
      In the worker workflow: turn the triggering event into a mode, a prompt and a model.
      An idea is planned when its "direction is set" box is ticked; refused here when it says
      too little to plan; otherwise the planner takes it only if it is small.
  factory.py routes | step <step> | brief <issue>
      Print the routing table, resolve one step or render a ready-to-use local worker brief.
  factory.py ledger init | add | summary
      Provision the ledger, append the routed Actions run, or summarize recent runs and outcomes.

Needs `gh` logged in (GH_TOKEN in CI). Run from the repo root: `factory.json` there adds
protected paths (safety.py lists the defaults), and `PRODUCT.md` there is read by `route`.

Board rules
  candidate  open, labelled `ready` (or `blocked` with every blocker closed), unassigned,
             written by a collaborator, not idea/planned/in-progress/needs-review/needs-human
  not ready  no "- [ ]" acceptance criterion, or written by a non-collaborator
  blocked    a blocker is open (GitHub blocked-by links and "Blocked by #n" text both count)
  order      most issues unblocked first, then oldest
  held       its Files overlap an issue in the batch, in progress, in review or assigned.
             An issue with no Files overlaps everything, so it runs alone.
"""
import argparse
import datetime
import glob
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

sys.dont_write_bytecode = True  # no __pycache__ beside the skills of a project

from context import context_pack  # noqa: E402
from digest import digest  # noqa: E402
from experience import validate_spec  # noqa: E402
from github import GhError, Repo, config, current_repo, gh, gh_rows, issue_body, now, post  # noqa: E402
from health import health  # noqa: E402
from releases import release  # noqa: E402
from ledger import REVISION, ensure_ledger, over_budget, record_outcomes, record_run, revision_counts, summary  # noqa: E402
from prose import lint, pr_prose  # noqa: E402
from safety import automerge, hygiene, owner_holds, pull_info  # noqa: E402
from text import (EMPTY, MIN_OUTCOME_WORDS, REFUSED_MARK, clean, direction_set, labels,  # noqa: E402
                  direction_pick, outcome_words, product_state, sections)

BLOCK_RE = re.compile(r"blocked by[:\s]*((?:#\d+[\s,and]*)+)", re.I)
NUM_RE = re.compile(r"#(\d+)")
LOCAL_RE = re.compile(r"(?<![#\d])\b(\d{2})\b")
CHECK_RE = re.compile(r"^[ \t]*[-*][ \t]+\[[ xX]\][ \t]+\S", re.M)
TASK_RE = re.compile(r"^\d{2}-.+\.md$")
TYPES = {"feature", "ui", "bug", "refactor", "docs"}
DIFFICULTIES = {"easy", "normal", "hard"}
IN_FLIGHT = {"in-progress", "needs-review"}
SKIP = {"idea", "planned", "needs-human"} | IN_FLIGHT
TRUSTED = {"OWNER", "MEMBER", "COLLABORATOR"}
DEFAULT_BUDGET_USD = 5


# ---------------------------------------------------------------- issue text

def blockers(issue):
    body = clean(issue.get("body"))
    nums = {int(n) for n in issue.get("native_blocked_by", [])}
    for m in BLOCK_RE.finditer(body):
        nums.update(int(n) for n in NUM_RE.findall(m.group(1)))
    nums.update(int(n) for n in NUM_RE.findall(sections(body).get("blocked by", "")))
    return nums


def files(issue):
    raw = re.sub(r"[`<>]", "", sections(issue.get("body")).get("files", ""))
    return {p.strip().rstrip("/") for p in re.split(r"[,\s]+", raw) if p.strip().lower() not in EMPTY}


def kind(issue):
    t = sections(issue.get("body")).get("type", "").split()[:1]
    if t and t[0].lower() in TYPES:
        return t[0].lower()
    return "bug" if "bug" in labels(issue) else "unknown"


def build_step(issue):
    return "directions" if sections(issue.get("body")).get("direction gate") else "build"


def difficulty(issue):
    """easy, normal or hard, or "" when the issue doesn't say."""
    d = (sections(issue.get("body")).get("difficulty", "").split() or [""])[0].lower()
    return d if d in DIFFICULTIES else ""


# Cell keys are also the keys projects can override in factory.json.
# A missing effort inherits the tier default. A missing budget inherits the run cap.
ROUTES = {
    "plan":              ("strong", "high"),
    "grill-prep":        ("strong", "high"),
    "directions":        ("strong", "high"),
    "build.easy":        ("cheap", None),
    "build.normal":      ("standard", None),
    "build.hard":        ("strong", None),
    "build.ui":          ("strong", None),
    "build.refactor":    ("strong", None),
    "build.docs":        ("cheap", None),
    "build.feature":     ("standard", None),
    "build.bug":         ("standard", None),
    "build":             ("standard", None),
    "review":            ("independent", None),
    "design-review":     ("strong", None),
    "wording":           ("cheap", None),
    "release":           ("cheap", None),
    "revise.first":      ("builder", None),
    "revise.later":      ("strong", None),
}
# frontier is opt-in: route a cell to it in factory.json. Claude Code takes the full model ID.
TIERS = {"cheap": ("haiku", "low"), "standard": ("sonnet", "medium"), "strong": ("opus", "high"),
         "frontier": ("claude-fable-5-2", "high")}
STEPS = tuple(dict.fromkeys(key.split(".")[0] for key in ROUTES))


def routes_markdown():
    lines = ["| Step or routing cell | Default tier | Default effort | Default budget (USD) |",
             "|---|---|---|---|"]
    for cell, (tier, effort) in ROUTES.items():
        lines.append(f"| `{cell}` | {tier} | {effort or TIERS.get(tier, ('', 'by tier'))[1]} | {DEFAULT_BUDGET_USD} |")
    return "\n".join(lines)


def routing_overrides():
    overrides = config().get("routing", {})
    if not isinstance(overrides, dict):
        raise SystemExit("factory.json routing must be an object keyed by routing cell")
    for key, row in overrides.items():
        if key not in ROUTES or not isinstance(row, dict) or row.keys() - {"tier", "effort", "budget"}:
            raise SystemExit(f"factory.json: invalid routing cell {key!r}")
        if "tier" in row and row["tier"] not in TIERS:
            raise SystemExit(f"factory.json: unknown tier in {key}")
        if "effort" in row and row["effort"] not in ("low", "medium", "high", "xhigh", "max"):
            raise SystemExit(f"factory.json: invalid effort in {key}")
        if "budget" in row and (type(row["budget"]) not in (float, int)
                                or not math.isfinite(row["budget"]) or row["budget"] <= 0):
            raise SystemExit(f"factory.json: {key} budget must be a positive number")
    return overrides


def build_cell(task_type, marked):
    for value in (marked, task_type):
        if f"build.{value}" in ROUTES:
            return f"build.{value}"
    return "build"


def resolve_step(step, task_type, marked, env, overrides, builder=None, revision=1):
    def model_for(tier):
        return (env.get(f"FACTORY_MODEL_{tier.upper()}") or env.get("FACTORY_MODEL")
                or ("" if env.get("FACTORY_AGENT_CMD") else TIERS[tier][0]))

    cell = step
    if step == "build":
        cell = build_cell(task_type, marked)
    elif step == "revise":
        cell = "revise.first" if revision < 2 else "revise.later"
    default, effort = ROUTES[cell]
    row = overrides.get(cell, {})
    tier = row.get("tier", default)
    if tier == "builder":
        tier = builder
    elif tier == "independent":
        tier = "strong" if builder in ("standard", "frontier") else "standard"
        other = "strong" if tier == "standard" else "standard"
        if model_for(tier) == model_for(builder) and model_for(other) != model_for(builder):
            tier = other
    model = (env.get("FACTORY_MODEL_REVIEW") if step == "review" else
             env.get("FACTORY_MODEL_DESIGN") if step == "design-review" else None)
    effort = (env.get(f"FACTORY_EFFORT_{tier.upper()}") or env.get("FACTORY_EFFORT")
              or row.get("effort") or effort or TIERS[tier][1])
    budget = (env.get(f"FACTORY_BUDGET_{tier.upper()}_USD") or row.get("budget")
              or env.get("FACTORY_MAX_BUDGET_USD") or DEFAULT_BUDGET_USD)
    return {"step": step, "tier": tier, "model": model or model_for(tier), "effort": effort, "budget": str(budget)}


def job_settings(mode, target, issue, revision, env):
    overrides = routing_overrides()
    task_type, marked = kind(issue), difficulty(issue)
    def resolve(step, builder=None):
        return resolve_step(step, task_type, marked, env, overrides, builder, revision)
    base = resolve("plan" if mode == "plan" or str(target).endswith("-plan") else build_step(issue))
    job = resolve("revise", base["tier"]) if mode == "revise" else base
    substeps = [resolve(step, job["tier"]) for step in ("review", "design-review", "wording")]
    lines = []
    for settings in [job, *substeps]:
        model = settings["model"] or "CLI default"
        lines.append(f"{settings['step']}: {settings['tier']}, model {model}, effort {settings['effort']}, "
                     f"budget USD {settings['budget']}.")
    for sub in substeps:
        job[sub["step"].replace("-", "_") + "_model"] = sub["model"]
    return job, "\n".join(lines)


def overlaps(a, b, unknown):
    """Do two file sets collide? `unknown` is the answer when either set is empty."""
    if not a or not b:
        return unknown
    return any(x == y or x.startswith(y + "/") or y.startswith(x + "/") for x in a for y in b)


def trusted(issue):
    return issue.get("author_association", "OWNER") in TRUSTED or issue.get("user_type") == "Bot"


# --------------------------------------------------------------------- board

def load_issues(repo):
    jq = (".[] | select(.pull_request | not) | {number, title, body, createdAt: .created_at,"
          " author_association, user_type: .user.type, labels: [.labels[].name],"
          " assignees: [.assignees[].login], deps: .issue_dependencies_summary,"
          " subs: .sub_issues_summary}")
    issues = gh_rows(f"repos/{repo}/issues?state=open&per_page=100", jq)
    for i in issues:
        if (i.get("deps") or {}).get("total_blocked_by", 0) > 0:
            try:
                rows = gh_rows(f"repos/{repo}/issues/{i['number']}/dependencies/blocked_by",
                               '.[] | select(.state == "open") | {number}')
                i["native_blocked_by"] = [r["number"] for r in rows]
            except GhError:
                pass  # no native links on this plan or server: the text still counts
    return issues


def board(issues, batch_size):
    overrides = routing_overrides()
    open_nums = {i["number"] for i in issues}
    blocks = {i["number"]: blockers(i) for i in issues}
    unblocks = {n: set() for n in open_nums}
    for n, bs in blocks.items():
        for b in bs & open_nums:
            unblocks[b].add(n)

    def reach(n, seen):
        for m in unblocks[n] - seen:
            seen.add(m)
            reach(m, seen)
        return seen

    candidates, waiting, not_ready, flying = [], [], [], []
    for i in issues:
        ls, n = labels(i), i["number"]
        if ls & {"idea", "planned"}:
            continue
        if ls & IN_FLIGHT or i.get("assignees"):
            # third field: being built right now, so an unknown file set collides with everything
            flying.append((n, files(i), "in-progress" in ls))
            continue
        if not ls & {"ready", "blocked"} or ls & SKIP:
            continue
        tier = resolve_step(build_step(i), kind(i), difficulty(i), {}, overrides)["tier"]
        info = {"number": n, "title": i["title"], "type": kind(i), "model": tier,
                "files": sorted(files(i)),
                "unblocks": len(reach(n, set())), "created": i.get("createdAt", "")}
        open_blockers = sorted(blocks[n] & open_nums)
        if open_blockers:
            info["blocked_by"] = open_blockers
            waiting.append(info)
        elif not CHECK_RE.search(clean(i.get("body"))):
            info["not_ready_because"] = "no acceptance-criteria checklist"
            not_ready.append(info)
        elif not trusted(i):
            info["not_ready_because"] = "written by a non-collaborator: a collaborator must re-file it"
            not_ready.append(info)
        else:
            candidates.append(info)

    candidates.sort(key=lambda c: (-c["unblocks"], c["created"], c["number"]))
    batch, held = [], []
    for c in candidates:
        del c["created"]
        mine = set(c["files"])
        clash = [n for n, fs, building in flying if overlaps(mine, fs, building)]
        clash += [b["number"] for b in batch if overlaps(mine, set(b["files"]), True)]
        if clash:
            c["held_because"] = f"files overlap #{clash[0]}" + ("" if mine else " (no Files listed: runs alone)")
            held.append(c)
        elif len(batch) >= batch_size:
            c["held_because"] = "batch full"
            held.append(c)
        else:
            batch.append(c)
    for group in (waiting, not_ready):
        for c in group:
            c.pop("created", None)

    return {"batch": batch, "held": held, "blocked": waiting, "not_ready": not_ready,
            "busy": sorted(i["number"] for i in issues if {"agent", "in-progress"} <= labels(i)),
            "in_review": sorted(i["number"] for i in issues if "needs-review" in labels(i))}


# --------------------------------------------------------------------- plans

def plan_dirs(root):
    out = []
    for d in sorted(glob.glob(os.path.join(root, "*", ""))):
        m = re.match(r"(\d+)-", os.path.basename(d.rstrip("/")))
        if m:
            out.append((int(m.group(1)), d.rstrip("/")))
    return out


def read_task(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"\s*#[ \t]+(.+?)[ \t]*\n", text)
    return (m.group(1), text[m.end():].strip()) if m else ("", text.strip())


def task_files(d):
    return sorted(f for f in os.listdir(d) if TASK_RE.match(f))


def task_blockers(body):
    raw = sections(body).get("blocked by", "")
    return LOCAL_RE.findall(raw), [int(n) for n in NUM_RE.findall(raw)]


def validate_dir(d):
    errs, tasks = [], task_files(d)
    ui_tasks = []
    spec_path = Path(d) / "spec.md"
    if not tasks:
        errs.append(f"{d}: no task files (01-<slug>.md, 02-...)")
    keys = [t[:2] for t in tasks]
    if len(keys) != len(set(keys)):
        errs.append(f"{d}: task file numbers must be unique")
    for t in tasks:
        title, body = read_task(os.path.join(d, t))
        sec, where = sections(body), f"{d}/{t}"
        if not title:
            errs.append(f"{where}: first line must be '# <title>'")
        if not CHECK_RE.search(sec.get("acceptance criteria", "")):
            errs.append(f"{where}: '### Acceptance criteria' needs at least one '- [ ]' item")
        for raw in re.split(r"[,\s]+", sec.get("files", "").replace("`", "")):
            path = Path(raw)
            parts = path.parts
            if not raw:
                continue
            directory = len(parts) == 1 and (raw.endswith("/") or path.is_dir())
            wildcard = parts and all(part in {"*", "**"} for part in parts[1:] or parts)
            if not parts or directory or wildcard:
                errs.append(f"{where}: narrow Files entry '{raw}' to the files or subdirectory this task changes")
        task_type = kind({"body": body})
        gate = sec.get("direction gate")
        local, _ = task_blockers(body)
        if gate and (task_type != "ui" or gate not in {"2", "3"}):
            errs.append(f"{where}: '### Direction gate' must be 2 or 3 on a UI directions task")
        if task_type == "ui":
            ui_tasks.append((where, sec.get("surfaces", ""), gate, local))
        if task_type not in TYPES:
            errs.append(f"{where}: '### Type' must be one of {', '.join(sorted(TYPES))}")
        if sec.get("difficulty") and not difficulty({"body": body}):
            errs.append(f"{where}: '### Difficulty' must be one of {', '.join(sorted(DIFFICULTIES))}")
        for b in local:
            if b not in keys or b >= t[:2]:
                errs.append(f"{where}: blocked by {b}, which is not an earlier task in this plan")
    if spec_path.is_file():
        errs.extend(validate_spec(spec_path, ui_tasks))
    else:
        errs.append(f"{d}: no spec.md")
    return errs


def validate(root, changed_since=None, plan_dir=None):
    if plan_dir is not None and not Path(plan_dir).is_dir():
        print(f"FAIL  no plan directory at {plan_dir}")
        return 1
    plans = [(None, plan_dir)] if plan_dir is not None else plan_dirs(root)
    if changed_since:
        if not re.fullmatch(r"[0-9a-fA-F]{40}|[0-9a-fA-F]{64}", changed_since):
            print("FAIL  --changed-since requires a full base commit SHA")
            return 1
        diff = subprocess.run(["git", "diff", "--relative", "--no-renames", "--name-only", "-z",
                               changed_since + "...HEAD", "--", root], stdout=subprocess.PIPE)
        if diff.returncode:
            return diff.returncode
        changed_dirs = {p for f in diff.stdout.split(b"\0") if f
                        for p in Path(os.fsdecode(f)).resolve().parents}
        plans = [(n, d) for n, d in plans if Path(d).resolve() in changed_dirs]
    errs = [e for _, d in plans for e in validate_dir(d)]
    for e in errs:
        print(f"FAIL  {e}")
    return 1 if errs else 0


def publish(repo, issues, root):
    """Create the task issues of every merged plan whose idea issue is open and not yet `planned`."""
    by_num, failed = {i["number"]: i for i in issues}, 0
    for n, d in plan_dirs(root):
        if n not in by_num or "planned" in labels(by_num[n]):
            continue
        errs = validate_dir(d)
        if errs:
            print("\n".join(f"FAIL  {e}" for e in errs))
            failed = 1
            continue
        have = []  # a rerun finds what an earlier, interrupted run created
        if not repo.dry:
            try:
                have = gh_rows(f"repos/{repo.name}/issues/{n}/sub_issues?per_page=100", ".[] | {number, id, body}")
            except GhError:
                pass
        made = {}
        for t in task_files(d):
            key, marker = t[:2], f"<!-- plan:{d}/{t} -->"
            old = next((r for r in have if marker in (r["body"] or "")), None)
            if old:
                made[key] = old
                continue
            title, body = read_task(os.path.join(d, t))
            local, external = task_blockers(body)
            refs = [f"#{made[b]['number']}" for b in local] + [f"#{x}" for x in external]
            body = re.sub(r"(^###[ \t]+Blocked by[ \t]*\n).*?(?=^###[ \t]|\Z)",
                          lambda m: f"{m.group(1)}\n{', '.join(refs) or '_No response_'}\n\n",
                          body, flags=re.M | re.S | re.I)
            body = f"{body.rstrip()}\n\nPart of #{n}. Spec: `{d}/spec.md`\n{marker}\n"
            tags = ["blocked" if refs else "ready"] + (["bug"] if kind({"body": body}) == "bug" else [])
            new = repo.act(f"plan #{n}: create '{title}' [{', '.join(tags)}]",
                           lambda: post(f"repos/{repo.name}/issues", {"title": title, "body": body, "labels": tags}))
            made[key] = new or {"number": f"<{key}>", "id": 0}
            if new:
                link(repo.name, f"issues/{n}/sub_issues", "sub_issue_id", new["id"])
                for b in local:
                    link(repo.name, f"issues/{new['number']}/dependencies/blocked_by", "issue_id", made[b]["id"])
                for x in external:
                    link(repo.name, f"issues/{new['number']}/dependencies/blocked_by", "issue_id", x, lookup=True)
        nums = ", ".join(f"#{made[k]['number']}" for k in sorted(made))
        repo.relabel(n, add=["planned"], remove=["idea"])
        repo.comment(n, f"Plan merged. Tasks: {nums}. This issue closes when they are all done.")
    return failed


def link(repo, path, field, issue_id, lookup=False):
    """GitHub's native sub-issue and blocked-by links. Best effort: the issue text still works."""
    try:
        if lookup:
            issue_id = int(gh("api", f"repos/{repo}/issues/{issue_id}", "--jq", ".id").strip())
        gh("api", "--method", "POST", f"repos/{repo}/{path}", "-F", f"{field}={issue_id}")
    except GhError as e:
        print(f"warn  native link not set ({path}): {e}")


# ------------------------------------------------------------------ dispatch

def tidy(repo, issues):
    """Keep the board honest: finished plans, rejected PRs, conflicting PRs."""
    for i in issues:
        subs = i.get("subs") or {}
        if "planned" in labels(i) and subs.get("total", 0) > 0 and subs.get("completed") == subs.get("total"):
            n = i["number"]
            repo.act(f"#{n}: close (every task is done)",
                     lambda: post(f"repos/{repo.name}/issues/{n}", {"state": "closed"}, "PATCH"))

    pr_jq = ".[] | {number, head: .head.ref, merged: (.merged_at != null), labels: [.labels[].name]}"
    open_prs = gh_rows(f"repos/{repo.name}/pulls?state=open&per_page=100", pr_jq)
    cutoff = (now() - datetime.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    closed = []
    page = 1
    while True:
        rows = gh_rows(f"repos/{repo.name}/pulls?state=closed&sort=updated&direction=desc&per_page=100&page={page}",
                       ".[] | {number, head: .head.ref, origin: .head.repo.full_name, closed_at, updated_at, "
                       "merged: (.merged_at != null)}", paginate=False)
        closed.extend(rows)
        if len(rows) < 100 or rows[-1]["updated_at"] < cutoff:
            break
        page += 1
    if not repo.dry:
        closures = {row["number"]: row["closed_at"] for row in closed
                    if row.get("origin") == repo.name and (row.get("closed_at") or "") >= cutoff
                    and row["head"].startswith("agent/")}
        record_outcomes(repo.name, closures)

    for i in issues:  # a PR closed without merging is a "no": hand the issue back to people
        if "needs-review" not in labels(i):
            continue
        n, prefix = i["number"], f"agent/{i['number']}-"
        if any(p["head"].startswith(prefix) for p in open_prs):
            continue
        if any(p["head"].startswith(prefix) and not p["merged"] for p in closed):
            repo.relabel(n, add=["needs-human"], remove=["needs-review"])
            repo.comment(n, "The PR was closed without merging. Close this issue to drop the work, "
                            "or say what to do differently and swap `needs-human` for `ready`.")

    for p in open_prs:  # conflicts with main: a worker rebases the branch
        if not p["head"].startswith("agent/") or "needs-human" in p["labels"]:
            continue
        state = gh("api", f"repos/{repo.name}/pulls/{p['number']}", "--jq", ".mergeable_state").strip()
        if state == "dirty":
            repo.act(f"PR #{p['number']}: conflicts with main, start a revise worker",
                     lambda: gh("workflow", "run", "factory-worker.yml", "--repo", repo.name,
                                "-f", f"branch={p['head']}", "-f", f"pr={p['number']}"))


def dispatch(repo, issues, a):
    failed = publish(repo, issues, a.plans)
    if not a.from_file:
        if not repo.dry:
            ensure_ledger(repo.name)  # serialized sweep provisions the issue before workers run
            issues = load_issues(repo.name)  # publish just added issues
        tidy(repo, issues)
    slots = a.max_workers - len(board(issues, 0)["busy"])
    plan = board(issues, max(slots, 0))
    waiting = len(plan["in_review"])
    print(f"board: {len(plan['batch']) + len(plan['held'])} ready, {len(plan['busy'])} building, "
          f"{waiting} in review, {max(slots, 0)} free slot(s)")
    spent = None if repo.dry else over_budget(repo.name, os.environ)
    if spent:
        print(f"{spent}: starting nothing until next month or a higher cap")
        return failed
    if waiting >= a.max_open_prs:
        print(f"review queue is full ({waiting} of {a.max_open_prs}): starting nothing until PRs are reviewed")
        return failed
    for c in plan["batch"][:max(a.max_open_prs - waiting, 0)]:
        try:
            repo.relabel(c["number"], add=["agent", "in-progress"], remove=["ready", "blocked"])
        except GhError as e:
            print(f"FAIL  #{c['number']}: {e}")
            failed = 1
    return failed


# --------------------------------------------------------------------- route

COMMON = ("\nYou work on {repo}. Follow AGENTS.md. Never ask a question or wait for a "
          "person: settle details yourself and record each under Assumptions in the PR, and put what only "
          "the owner decides under Decisions for you. If you cannot proceed at all, follow the Stuck rule "
          "in AGENTS.md and stop. End with one line: the PR URL, or why you stopped.")
PROMPTS = {
    "plan": "You are the factory planner. Run the `plan` skill on issue #{target}.{note}",
    "build": ("You are a factory worker. Issue #{target} is already claimed for you; work on nothing else. "
              "{note}"),
    "revise": "You are a factory worker. Run the `revise` skill on branch {target} (PR #{pr}). Reason: {reason}.{note}",
}
PLAN_SET = (" The owner ticked \"direction is set\": plan it. Every direction choice that the issue and "
            "PRODUCT.md leave open is a decision for you in the plan PR.")
PLAN_JUDGE = (" The owner has not ticked \"direction is set\". Take this idea only if it is small, as the "
              "`plan` skill defines small. Otherwise refuse it with `factory.py refuse {target} --why "
              "\"<the questions a grill session must settle>\"` and stop.")
PLAN_NO_PRODUCT = " PRODUCT.md is {state}: every direction choice is a decision for you."
TOO_VAGUE = (f"the wanted outcome says less than {MIN_OUTCOME_WORDS} words about what is true when this is "
             "done, so a plan would be guesswork")


def refuse(repo, n, why):
    """Turn an idea down until its direction is settled. The planner and `route` both end up here."""
    repo.comment(n, f"Needs a grill session: {why.strip().rstrip('.')}.\n\nRun `grill` on this issue, or say what "
                    "you have decided in it and tick \"direction is set\". Then swap `needs-human` for `idea`.\n"
                    f"{REFUSED_MARK}")
    repo.relabel(n, add=["needs-human"], remove=["idea"])
    return 0


def chosen_directions(repo, n, issue):
    picks = []
    dependencies = blockers(issue)
    if (issue.get("deps") or {}).get("total_blocked_by"):
        native = gh_rows(f"repos/{repo}/issues/{n}/dependencies/blocked_by?per_page=100", ".[] | {number}")
        dependencies.update(row["number"] for row in native)
    for blocker in sorted(dependencies):
        dependency = issue_body(repo, blocker)
        count = sections(dependency.get("body")).get("direction gate")
        if not count:
            continue
        owner = repo.split("/")[0]
        branch = f"agent/{blocker}-directions"
        prs = gh_rows(f"repos/{repo}/pulls?state=closed&head={owner}:{branch}&per_page=100",
                      ".[] | {number, merged_at, body, origin: .head.repo.full_name, head: .head.ref, base: .base.ref}")
        base = gh("api", f"repos/{repo}", "--jq", ".default_branch").strip()
        merged = [pr for pr in prs if pr["merged_at"] and pr["origin"] == repo and pr["head"] == branch
                  and pr["base"] == base and re.search(rf"\b(?:closes|fixes|resolves) #{blocker}\b",
                                                       clean(pr["body"]), re.I)]
        pick = direction_pick(merged[0]["body"], count) if len(merged) == 1 else None
        if dependency["state"] != "closed" or not pick:
            raise ValueError(f"Directions task #{blocker} needs a merged PR with one owner's choice before building")
        picks.append((merged[0]["number"], pick))
    return picks


def build_instruction(repo, n, issue):
    gate = sections(issue.get("body")).get("direction gate")
    if gate:
        if gate not in {"2", "3"} or kind(issue) != "ui":
            raise ValueError(f"Issue #{n}: Direction gate must be 2 or 3 on a UI task")
        return (f"Run ui-design/directions.md on branch agent/{n}-directions. Present {gate} options "
                "in a directions PR, hand it to the owner and stop before building the product.\n" + context_pack(n, issue))
    instruction = ("Run the workflow in AGENTS.md on it: `start`, build with `scripts/check.sh --quick` when supported, "
                   "`prove` with full checks, then `ship`.")
    return instruction + "\n" + context_pack(n, issue, chosen_directions(repo, n, issue))


def route(env, repo):
    """Returns (outputs, why_skipped). Reads the event from env vars set by factory-worker.yml."""
    event, branch = env.get("EVENT", ""), env.get("BRANCH", "")
    mode, target, reason, pr, revision, note = "build", env.get("ISSUE", ""), "", "", 0, ""
    if event == "workflow_dispatch" and env.get("HYGIENE_PR"):
        requested = env["HYGIENE_PR"]
        if not requested.isdecimal():
            return {}, "expected a PR number"
        info = pull_info(repo.name, requested)
        branch = info["ref"]
        if (info["state"] != "open" or info["origin"] != repo.name
                or not re.fullmatch(r"agent/\d+-[A-Za-z0-9._-]+", branch)):
            return {}, "hygiene revisions need an open agent branch in this repository"
        permission = gh("api", f"repos/{repo.name}/collaborators/{info['author']}/permission", "--jq", ".permission").strip()
        if permission not in ("write", "admin", "maintain"):
            return {}, "the PR author has no write access"
        if owner_holds(repo.name, branch, info["body"] or "") or not pr_prose(repo.name, requested, info):
            return {}, "the current PR has no agent-fixable hygiene failure"
        mode, target, reason = "revise", branch, "hygiene"
        note = " Fix the prose or supply observed evidence. Preserve every owner decision and tick."
    elif event == "issue_comment":  # `/revise <what to change>` on a PR: how anyone with write access asks for changes
        if not re.match(r"\s*/revise\b", env.get("COMMENT", ""), re.I):
            return {}, "the comment is not a /revise"
        try:
            row = json.loads(gh("api", f"repos/{repo.name}/pulls/{env.get('PR') or 0}",
                                "--jq", "{ref: .head.ref, from: .head.repo.full_name, state}") or "{}")
        except (GhError, ValueError):
            row = {}  # a comment on an issue, or a PR that is gone
        branch = str(row.get("ref") or "")
        if row.get("state") != "open" or row.get("from") != repo.name or not branch.startswith("agent/"):
            return {}, f"PR #{env.get('PR')} is not an open PR on an agent/ branch of {repo.name}"
        mode, target, reason = "revise", branch, "review"
        note = (f" The instruction is PR comment {env.get('COMMENT_ID')}: read it with "
                f"`gh api repos/{repo.name}/issues/comments/{env.get('COMMENT_ID')} --jq .body`.")
    elif event == "pull_request_review":
        mode, target, reason = "revise", branch, "review"
    elif event == "workflow_run":
        mode, target, reason = "revise", branch, "ci"
    elif branch:
        mode, target, reason = "revise", branch, "conflict"
    elif env.get("LABEL") == "idea":
        mode = "plan"
    elif event == "workflow_dispatch":
        names = gh("api", f"repos/{repo.name}/issues/{target}", "--jq", "[.labels[].name] | join(\",\")")
        mode = "plan" if "idea" in names.strip().split(",") else "build"
    if not target:
        return {}, "no issue or branch to work on"

    if mode != "revise" and not str(target).isdigit():
        return {}, "expected an issue number"

    # issue and review text is the agent's instruction, so only people with write access may send it
    sender = env.get("SENDER", "")
    if env.get("SENDER_TYPE") != "Bot":
        try:
            perm = gh("api", f"repos/{repo.name}/collaborators/{sender}/permission", "--jq", ".permission").strip()
        except GhError:
            perm = "none"
        if perm not in ("admin", "write"):
            return {}, f"{sender or 'the sender'} has no write access to {repo.name}"

    spent = over_budget(repo.name, env)
    if spent:
        return {}, spent

    if mode == "plan":  # direction is the owner's: plan only what they settled, or what is small
        idea = issue_body(repo.name, target).get("body") or ""
        if direction_set(idea):
            note = PLAN_SET
        elif outcome_words(idea) < MIN_OUTCOME_WORDS:
            refuse(repo, target, TOO_VAGUE)
            return {}, f"refused #{target}: {TOO_VAGUE}"
        else:
            note = PLAN_JUDGE.format(target=target)
        state = product_state(open("PRODUCT.md", encoding="utf-8").read() if os.path.isfile("PRODUCT.md") else None)
        if state != "filled":
            note += PLAN_NO_PRODUCT.format(state=state)

    if mode == "revise":
        owner = repo.name.split("/")[0]
        rows = gh_rows(f"repos/{repo.name}/pulls?state=open&head={owner}:{branch}",
                       ".[] | {number, sha: .head.sha, labels: [.labels[].name]}", paginate=False)
        if not rows:
            return {}, f"no open PR for {branch}"
        pr = rows[0]["number"]
        if reason == "hygiene" and (str(pr) != requested or rows[0]["sha"] != info["sha"]):
            return {}, "the PR changed while hygiene was checked"
        if "needs-human" in rows[0]["labels"]:
            if event == "issue_comment":
                repo.comment(pr, "This PR is labelled `needs-human`, so no worker touches it. Remove the label, "
                                 "then comment `/revise` again.")
            return {}, f"PR #{pr} is labelled needs-human"
        if reason == "ci" and env.get("HEAD_SHA") != rows[0]["sha"]:
            return {}, "the failed run is for an older commit"
        if reason == "conflict":
            if gh("api", f"repos/{repo.name}/pulls/{pr}", "--jq", ".mergeable_state").strip() != "dirty":
                return {}, f"PR #{pr} no longer conflicts"
        done, human = revision_counts(repo.name, pr)
        revision = done + (max(human, 1) if reason == "review" else human + 1)
        if reason != "review":  # only automatic revisions count against the safety cap
            cap = int(env.get("MAX_REVISIONS") or 3)
            if done >= cap:
                repo.relabel(pr, add=["needs-human"])
                repo.comment(pr, f"{cap} automatic revisions did not get this PR green. It needs a person.")
                return {}, f"PR #{pr} hit the cap of {cap} automatic revisions"
            repo.comment(pr, f"Automatic revision {done + 1} of {cap} ({reason}). {REVISION}")
        try:  # a half-done revision must not merge: `revise` decides again when it is finished
            gh("pr", "merge", str(pr), "--repo", repo.name, "--disable-auto")
        except GhError:
            state = json.loads(gh("pr", "view", str(pr), "--repo", repo.name, "--json", "autoMergeRequest"))
            if state["autoMergeRequest"] is not None:
                raise

    n = target if mode != "revise" else (re.match(r"agent/(\d+)-", target) or [None, None])[1]
    picks = []
    try:
        metadata = issue_body(repo.name, n) if n and mode != "plan" else {}
        if mode == "build":
            note = build_instruction(repo.name, n, metadata)
    except (GhError, ValueError) as err:
        if mode == "build":
            why = f"Cannot start task #{n} before checking its directions: {err}"
            repo.comment(n, why)
            repo.relabel(n, add=["needs-human"], remove=["in-progress"])
            return {}, why
        print(f"Could not read task metadata for model selection: {err}", file=sys.stderr)
        metadata = {}
    if mode == "revise" and metadata and build_step(metadata) != "directions":
        try:
            picks = chosen_directions(repo.name, n, metadata)
        except (GhError, ValueError) as err:
            print(f"Could not verify the directions for task #{n}: {err}", file=sys.stderr)
            note += (" The approved direction could not be verified. Preserve the existing choice. "
                     "If a change depends on that choice, confirm it in the merged directions PR. "
                     "If it is still unresolved, hold the PR for the owner under the Stuck rule.")
    settings, routing = job_settings(mode, target, metadata, revision, env)

    prompt = (PROMPTS[mode] + COMMON).format(repo=repo.name, target=target, pr=pr, reason=reason, note=note)
    if mode == "revise" and n and metadata:
        prompt += "\n" + context_pack(n, metadata, picks)
    record = {"mode": mode, "issue": int(n) if n else None, "pr": pr or None,
              "step": settings["step"], "tier": settings["tier"], "model": settings["model"] or "CLI default",
              "effort": settings["effort"], "budget": settings["budget"], "type": kind(metadata),
              "difficulty": difficulty(metadata), "revision": revision, "started_at": now().isoformat()}
    return {"mode": mode, "target": target, "pr": str(pr), **settings, "record": json.dumps(record),
            "prompt": prompt + "\n" + routing}, ""


def add_worker_run(repo, env):
    record = json.loads(env["ROUTE_RECORD"])
    record["run"] = f"{env['GITHUB_RUN_ID']}.{env['GITHUB_RUN_ATTEMPT']}"
    record["result"] = env["RESULT"]
    started = datetime.datetime.fromisoformat(record["started_at"])
    record["duration"] = max(0, round((now() - started).total_seconds()))
    # CLI results can contain private conversation text. Read only usage counters.
    try:
        metrics = json.loads(Path(env["FACTORY_USAGE_FILE"]).read_text(encoding="utf-8"))
        if isinstance(metrics, dict):
            for key, field in (("total_cost_usd", "cost"), ("num_turns", "turns")):
                value = metrics.get(key)
                if type(value) in (int, float) and math.isfinite(value) and value >= 0:
                    record[field] = value
            usage = metrics.get("usage")
            if isinstance(usage, dict):
                tokens = [usage.get(k) for k in ("input_tokens", "output_tokens", "cache_read_input_tokens",
                                                  "cache_creation_input_tokens") if k in usage]
                if tokens and all(type(v) is int and v >= 0 for v in tokens):
                    record["tokens"] = sum(tokens)
    except (KeyError, OSError, ValueError):
        pass  # an unsupported CLI or a crash has unknown cost and turns
    if record.get("issue") and not record.get("pr"):
        try:
            rows = gh_rows(f"repos/{repo}/pulls?state=all&sort=created&direction=desc&per_page=100",
                           ".[] | {number, head: .head.ref, origin: .head.repo.full_name, created_at}", paginate=False)
            record["pr"] = next((row["number"] for row in rows if row["origin"] == repo
                                 and row["head"].startswith(f"agent/{record['issue']}-")
                                 and datetime.datetime.fromisoformat(row["created_at"].replace("Z", "+00:00"))
                                 >= started.replace(microsecond=0)), None)
        except GhError as e:
            print(f"Could not link a PR at worker exit: {e}", file=sys.stderr)
    target = record.get("pr") if record["mode"] == "revise" else record.get("issue")
    if target:
        try:
            names = gh("api", f"repos/{repo}/issues/{target}", "--jq", "[.labels[].name] | join(\",\")")
            record["needs_human"] = "needs-human" in names.strip().split(",")
        except GhError as e:
            print(f"Could not read final labels: {e}", file=sys.stderr)
    record_run(repo, record)


def local_brief(repo, issue):
    metadata = issue_body(repo, issue)
    instruction = build_instruction(repo, issue, metadata)
    _, routing = job_settings("build", str(issue), metadata, 0, os.environ)
    template = Path(__file__).with_name("worker-brief.md").read_text(encoding="utf-8")
    print(template.format(repo=repo, issue=issue, instruction=instruction, routing=routing).rstrip())


def write_outputs(outputs, path):
    with open(path, "a", encoding="utf-8") as f:
        for k, v in outputs.items():
            delimiter = "FACTORY_EOF"
            while delimiter in str(v).splitlines():
                delimiter += "_"
            f.write(f"{k}<<{delimiter}\n{v}\n{delimiter}\n")


# ---------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("board", "dispatch", "validate", "automerge", "hygiene", "prose", "refuse", "digest", "route",
                 "routes", "step", "brief", "ledger", "release", "health"):
        p = sub.add_parser(name)
        p.add_argument("--repo")
        if name in ("board", "dispatch"):
            p.add_argument("--from-file", help="issues as JSON instead of reading GitHub")
        if name == "ledger":
            p.add_argument("operation", choices=("init", "add", "summary"))
            p.add_argument("--days", type=int, default=30)
        if name == "release":
            p.add_argument("--tag-pr", type=int, metavar="PR")
        if name == "health":
            p.add_argument("--check-seconds", type=int, default=1200)
            p.add_argument("--bisect-seconds", type=int, default=600)
            p.add_argument("--max-probes", type=int, default=12)
        if name == "prose":
            p.add_argument("files", nargs="*", type=Path)
        if name == "hygiene":
            p.add_argument("pr", type=int, nargs="?")
        if name == "step":
            p.add_argument("step", choices=STEPS)
            p.add_argument("--builder-tier", choices=TIERS)
            p.add_argument("--type", choices=sorted(TYPES), default="feature")
            p.add_argument("--difficulty", choices=sorted(DIFFICULTIES), default="")
            p.add_argument("--round", type=int, default=1)
        if name == "brief":
            p.add_argument("issue", type=int)
        if name == "board":
            p.add_argument("--batch", type=int, default=3)
        if name in ("dispatch", "digest"):
            p.add_argument("--max-workers", type=int, default=2)
            p.add_argument("--max-open-prs", type=int, default=5)
            p.add_argument("--dry-run", action="store_true")
        if name in ("dispatch", "validate"):
            p.add_argument("--plans", default="docs/plans")
        if name == "validate":
            scope = p.add_mutually_exclusive_group()
            scope.add_argument("--changed-since", metavar="BASE_SHA", help="check plans changed since this commit")
            scope.add_argument("--plan-dir", metavar="PATH", help="check one plan, including uncommitted edits")
        if name == "automerge":
            p.add_argument("pr", type=int)
            p.add_argument("--recheck", action="store_true", help="only turn auto-merge off, when the PR is no longer safe")
        if name == "refuse":
            p.add_argument("issue", type=int)
            p.add_argument("--why", required=True, help="what a grill session has to settle")
        if name == "digest":
            p.add_argument("--hours", type=int, default=24, help="how far back \"merged\" looks")
    a = ap.parse_args()

    try:
        if a.cmd == "routes":
            print(routes_markdown())
            return 0
        if a.cmd == "step":
            overrides = routing_overrides()
            builder = (a.builder_tier or os.environ.get("BUILDER_TIER")
                       or resolve_step("build", a.type, a.difficulty, os.environ, overrides)["tier"])
            if builder not in TIERS:
                ap.error("BUILDER_TIER must be cheap, standard or strong")
            print(json.dumps(resolve_step(a.step, a.type, a.difficulty, os.environ, overrides, builder, a.round)))
            return 0
        if a.cmd == "validate":
            return validate(a.plans, a.changed_since, a.plan_dir)
        if a.cmd == "hygiene":
            repo = a.repo or os.environ.get("PR_REPO") or (current_repo() if a.pr else "")
            return hygiene(os.environ, repo, a.pr)
        if a.cmd == "prose":
            problems = [msg for path in a.files for msg in lint(path.read_text(encoding="utf-8"), str(path))]
            if not a.files:
                problems = lint(sys.stdin.read(), "stdin")
            for message in problems:
                print(message)
            return int(bool(problems))
        from_file = getattr(a, "from_file", None)
        name = a.repo or ("local/file" if from_file else current_repo())
        if a.cmd == "release":
            return release(name, a.tag_pr, kind)
        if a.cmd == "health":
            if min(a.check_seconds, a.bisect_seconds) < 1 or a.max_probes < 0:
                ap.error("health requires positive timeouts and a nonnegative probe count")
            return health(name, a.check_seconds, a.bisect_seconds, a.max_probes)
        if a.cmd == "brief":
            try:
                local_brief(name, a.issue)
            except ValueError as err:
                sys.exit(str(err))
            return 0
        if a.cmd == "ledger":
            if a.operation == "init":
                print(f"Factory ledger #{ensure_ledger(name)}")
            elif a.operation == "add":
                add_worker_run(name, os.environ)
            else:
                if a.days < 1:
                    ap.error("--days must be positive")
                print(summary(name, a.days))
            return 0
        if a.cmd == "automerge":
            return automerge(name, a.pr, a.recheck)
        if a.cmd == "refuse":
            return refuse(Repo(name), a.issue, a.why)
        if a.cmd == "digest":
            return digest(Repo(name, a.dry_run), a)
        if a.cmd == "route":
            outputs, skipped = route(os.environ, Repo(name))
            print(f"skip: {skipped}" if skipped else f"{outputs['mode']} {outputs['target']} "
                  f"({outputs['tier']} model: {outputs['model'] or 'CLI default'})")
            write_outputs({"run": "false" if skipped else "true", **outputs},
                          os.environ.get("GITHUB_OUTPUT", os.devnull))
            return 0
        if from_file:
            with open(from_file, encoding="utf-8") as f:
                issues = json.load(f)
        else:
            issues = load_issues(name)
        if a.cmd == "board":
            print(json.dumps(board(issues, a.batch), indent=2))
            return 0
        return dispatch(Repo(name, a.dry_run or bool(from_file)), issues, a)
    except GhError as e:
        sys.exit(f"gh failed: {e}")


if __name__ == "__main__":
    sys.exit(main())
