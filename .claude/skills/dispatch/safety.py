"""What may merge without a person: safe PRs, protected paths, decisions for you, PR hygiene."""
import functools
import json
import os
import re

from github import GhError, config, current_repo, gh, gh_rows, issue_body, post
from prose import lint, pr_prose
from text import clean, count, decisions, direction_pick, markdown_structure, sections

AUTOMERGE_MARK = "<!-- factory-automerge -->"
NEEDS_YOU_RE = re.compile(r"^\s*[-*]\s*\[ \].*\(needs you\)", re.I | re.M)
DOOR_RE = re.compile(r"\*\*Door:\*\*\s*(one-way|two-way)", re.I)

# A PR that touches one of these always waits for the owner. Later lines win, and `!` takes a
# path back out. factory.json "protected" adds to the list; CODEOWNERS paths are protected too.
PROTECTED = [
    # direction: what the owner decides
    "PRODUCT.md", "design-references/STYLE.md", "design-references/sites/**", "docs/adr/**", "docs/plans/**",
    # the rules agents work by
    "AGENTS.md", "CLAUDE.md", "factory.json",
    # the brakes
    "scripts/check.sh", "scripts/changed-files.sh", "scripts/factory-sources.json", "scripts/slop-check.py", "scripts/ui-check.sh", "scripts/ui-lint.py", "scripts/ui-style.py", "scripts/asset-lint.py",
    "scripts/compare-frames.mjs",
    "tests/ui/**", "ui.config.json", "playwright.ui.config.ts", ".github/**", ".githooks/**",
    # the factory's installed skills and hooks, this script among them
    ".claude/**", ".agents/**", ".cursor/**",
    # a project's own verification skill changes with its features
    "!**/skills/verify-*/**",
]
BASELINES = "tests/ui/__screenshots__/**"  # where playwright.ui.config.ts keeps the visual baselines


@functools.lru_cache(maxsize=None)
def glob_re(pattern):
    """A gitignore-style pattern, as CODEOWNERS uses them, as a regex over repo paths.

    A slash at the start or in the middle ties the pattern to the repo root; without one it
    matches at any depth. `*` stays inside one path segment, `**` crosses them. A pattern
    that matches a folder covers everything under it.
    """
    p = pattern.strip()
    rooted = "/" in p.rstrip("/")
    p, out, i = p.strip("/"), "", 0
    while i < len(p):
        if p.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif p.startswith("**", i):
            out, i = out + ".*", i + 2
        elif p[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif p[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(p[i]), i + 1
    return re.compile(("^" if rooted else "^(?:.*/)?") + out + "(?:/.*)?$")


def code_owners(root="."):
    """(pattern, has an owner) for each CODEOWNERS line, in the file GitHub would read."""
    for where in (".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS"):
        path = os.path.join(root, where)
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                rows = [l.split("#", 1)[0].split() for l in f]
            return [(r[0], len(r) > 1) for r in rows if r]
    return []


def protected(paths, root=".", defaults=PROTECTED):
    """The paths, out of these, that a PR may not change without the owner."""
    patterns = defaults + [str(p) for p in config(root).get("protected", [])]
    owners = code_owners(root)

    def held(path):
        hit = owned = False
        for p in patterns:
            if glob_re(p.lstrip("!")).match(path):
                hit = not p.startswith("!")
        for pattern, has_owner in owners:  # as on GitHub, the last matching line decides
            if glob_re(pattern).match(path):
                owned = has_owner
        return hit or owned
    return sorted({p for p in paths if held(p)})


MAX_FILES = 3000  # GitHub lists no more of a PR's files than this


def changed(repo, pr):
    """Every file a PR touches. A rename carries both names."""
    rows = gh_rows(f"repos/{repo}/pulls/{pr}/files?per_page=100",
                   ".[] | {path: .filename, was: .previous_filename, status}")
    if len(rows) >= MAX_FILES:
        raise GhError(f"PR #{pr} changes {MAX_FILES} files or more, and GitHub lists no further")
    return rows


def routes_only(repo, pr):
    """Is this PR's change to ui.config.json nothing but added routes? That only adds coverage."""
    try:
        info = json.loads(gh("api", f"repos/{repo}/pulls/{pr}", "--jq", "{base: .base.ref, head: .head.sha}"))
        base = gh("api", f"repos/{repo}/compare/{info['base']}...{info['head']}", "--jq", ".merge_base_commit.sha").strip()
        old, new = (json.loads(gh("api", "-H", "Accept: application/vnd.github.raw+json",
                                  f"repos/{repo}/contents/ui.config.json?ref={sha}")) for sha in (base, info["head"]))
    except (GhError, ValueError, KeyError, TypeError):
        return False

    def rest(d):
        return {k: v for k, v in d.items() if k != "routes"}

    def routes(d):
        return {json.dumps(r, sort_keys=True) for r in d.get("routes", [])}
    return (all(isinstance(d, dict) and isinstance(d.get("routes"), list) for d in (old, new))
            and rest(old) == rest(new) and routes(old) < routes(new))


def guarded(repo, pr, root="."):
    """The protected paths a PR changes. Two changes only add coverage, so they stay free:
    a new visual baseline, and new routes in ui.config.json."""
    rows = changed(repo, pr)
    paths = {r["path"] for r in rows} | {r["was"] for r in rows if r.get("was")}
    hit = set(protected(paths, root))
    explicit = set(protected(paths, root, defaults=[]))
    hit -= {r["path"] for r in rows if r["path"] not in explicit if r.get("status") == "added" and glob_re(BASELINES).match(r["path"])}
    plain_edit = any(r["path"] == "ui.config.json" and r.get("status") == "modified" for r in rows)
    if "ui.config.json" in hit - explicit and plain_edit and routes_only(repo, pr):
        hit.discard("ui.config.json")
    return sorted(hit)


RUBRIC = {"Lead clarity", "Hierarchy", "Spacing rhythm", "Type", "Colour restraint",
          "Motion feel", "State coverage", "Copy", "Accessibility", "Reference match"}
CAPTURE = re.compile(r"(?:[\w.-]+\.(?:png|jpe?g|webp|avif|gif|svg|webm|mp4)\b|"
                     r"\bframe[ #:-]*\d+\b|\b(?:375|768|1280)\b|\b\d+[ \t]*px\b|"
                     r"\b(?:focus|loading|error|success|empty|stressed|default|hover|reduced.motion) "
                     r"(?:capture|frame|still|screen(?:shot)?)\b)", re.I)


def design_review_problem(body):
    """Validate the visible scorecard, not an example in a fence, a hidden table or a stated average."""
    blocks = re.split(r"^##[ \t]+(.+?)[ \t]*$", markdown_structure(clean(body)), flags=re.M)
    reviews = [section.strip() for heading, section in zip(blocks[1::2], blocks[2::2])
               if heading.strip().casefold() == "design review"]
    if len(reviews) != 1 or not reviews[0]:
        return "its UI task needs a single ## Design review scorecard"
    if re.search(r"^Not scored[ \t]*$", reviews[0], re.M | re.I):
        return "its design review is Not scored"
    rows = []
    table_ended = False
    for line in reviews[0].splitlines():
        if "|" in line:
            if table_ended:
                return "its design review needs one complete scorecard"
            row = line.strip().removeprefix("|").removesuffix("|")
            rows.append([item.strip() for item in re.split(r"(?<!\\)\|", row)])
        elif rows:
            table_ended = True
    if (len(rows) != len(RUBRIC) + 2 or rows[0] != ["Item", "Score", "Evidence"]
            or len(rows[1]) != 3 or not all(re.fullmatch(r":?-+:?", cell) for cell in rows[1])):
        return "its design review needs the ten rubric items in one Item | Score | Evidence table"
    scores = {}
    for row in rows[2:]:
        if (len(row) != 3 or row[0] not in RUBRIC or row[0] in scores
                or not re.fullmatch("[1-5]", row[1]) or not CAPTURE.search(row[2])):
            return "its design review needs each rubric item once with an integer 1–5 and capture evidence"
        scores[row[0]] = int(row[1])
    if min(scores.values()) < 3 or sum(scores.values()) < 4 * len(RUBRIC):
        return "its design review has a score below 3 or an average below 4"
    return ""


def ui_reasons(repo, head, body):
    # The task behind the agent branch still counts if someone edits the closing line or
    # writes a different Type in the PR. Check all locally referenced closing issues as well.
    numbers = set(re.findall(r"\b(?:closes|fixes|resolves) #(\d+)\b", clean(body), re.I))
    branch = re.fullmatch(r"agent/(\d+)-(.+)", head or "")
    if branch and branch[2] != "plan":
        numbers.add(branch[1])
    ui = False
    for number in sorted(numbers):
        task = sections(issue_body(repo, number)["body"])
        if task.get("direction gate"):
            if not direction_pick(body, task["direction gate"]):
                return [f"directions task #{number} needs the owner's choice among its {task['direction gate']} options"]
            return [f"the owner merges the chosen direction for task #{number}"]
        ui |= (task.get("type", "").lower().split() or [""])[0] == "ui"
    reason = design_review_problem(body) if ui else ""
    return [reason] if reason else []


def unsafe_reasons(body, decision, paths=(), directions=False):
    """Why this PR must wait for a person. Empty means it is safe to merge on green checks."""
    reasons = []
    if not re.search(r"\b(closes|fixes|resolves) #\d+", body, re.I):
        reasons.append("it is not a task PR (a plan PR, or no `Closes #n`): plans need a person's yes")
    states = [state for _, state in decisions(body, directions)]
    if "unanswered" in states:
        reasons.append(f"it has {count(states.count('unanswered'), 'decision')} for you without an answer: "
                       "tick one option each")
    if "unapplied" in states:
        reasons.append(f"it has {count(states.count('unapplied'), 'answer')} not applied yet: comment `/revise`")
    if NEEDS_YOU_RE.search(body):
        reasons.append("it has unticked \"(needs you)\" criteria")
    door = DOOR_RE.search(body)
    if not door or door.group(1).lower() != "two-way":
        reasons.append("its merge danger is not a two-way door")
    if decision == "CHANGES_REQUESTED":
        reasons.append("a reviewer requested changes")
    if paths:
        shown = ", ".join(f"`{p}`" for p in list(paths)[:5])
        more = f" and {len(paths) - 5} more" if len(paths) > 5 else ""
        reasons.append(f"it changes {count(len(paths), 'protected path')} ({shown}{more})")
    return reasons


def hold(repo, pr, text):
    """Say why a PR waits, once: the same reasons are not posted twice in a row."""
    said = [c["body"] for c in gh_rows(f"repos/{repo}/issues/{pr}/comments?per_page=100", ".[] | {body}")
            if AUTOMERGE_MARK in (c["body"] or "")]
    if not said or said[-1].replace(AUTOMERGE_MARK, "").strip() != text:
        post(f"repos/{repo}/issues/{pr}/comments", {"body": f"{text}\n{AUTOMERGE_MARK}"})
    print(text)


def automerge(repo, pr, recheck=False):
    """Auto-merge safe PRs on green checks; leave the rest to a person.

    Directions wait for the owner, and UI builds need a passing design scorecard even
    with required approving reviews. Every automatic merge needs required checks.
    `recheck` is for a PR that changed after the decision: it never turns auto-merge on, and
    turns it off when the PR is no longer safe.
    """
    view = json.loads(gh("pr", "view", str(pr), "--repo", repo, "--json", "headRefName,baseRefName,body,reviewDecision,autoMergeRequest") or "{}")
    if recheck and not view.get("autoMergeRequest"):
        print(f"PR #{pr}: auto-merge is off, nothing to recheck")
        return 0
    branch = view.get("baseRefName") or gh("api", f"repos/{repo}", "--jq", ".default_branch").strip()
    rules = json.loads(gh("api", f"repos/{repo}/rules/branches/{branch}") or "[]")
    need = max([(r.get("parameters") or {}).get("required_approving_review_count", 0)
                for r in rules if r.get("type") == "pull_request"] or [0])
    body, head = view.get("body") or "", view.get("headRefName") or ""
    checks = [c for r in rules if r.get("type") == "required_status_checks"
              for c in (r.get("parameters") or {}).get("required_status_checks", [])]
    try:
        reasons = ui_reasons(repo, head, body)
        if need >= 1 and checks and not reasons:
            if not recheck:
                gh("pr", "merge", str(pr), "--repo", repo, "--auto", "--squash")
                print(f"auto-merge on: PR #{pr} merges once a person approves it and the checks pass")
            return 0
        if not checks:
            reasons.append(f"{branch} requires no checks (github/setup.sh sets that up)")
        reasons.extend(unsafe_reasons(body, view.get("reviewDecision") or "", guarded(repo, pr),
                                      bool(re.fullmatch(r"agent/\d+-directions", head))))
    except GhError as e:
        if not recheck:
            raise
        reasons = [f"its files or task could not be read to check it ({e})"]
    if reasons and recheck:
        gh("pr", "merge", str(pr), "--repo", repo, "--disable-auto")
        hold(repo, pr, "Auto-merge turned off; a person merges this PR because " + "; ".join(reasons) + ".")
    elif reasons:
        hold(repo, pr, "Auto-merge left off; a person merges this PR because " + "; ".join(reasons) + ".")
    elif recheck:
        print(f"PR #{pr} is still safe: auto-merge stays on")
    else:
        gh("pr", "merge", str(pr), "--repo", repo, "--auto", "--squash")
        print(f"auto-merge on: PR #{pr} is safe and merges once the required checks pass")
    return 0


def owner_holds(repo, head, body):
    """Reasons a worker cannot clear by changing PR prose or evidence."""
    problems = []
    if head in ("main", "master"):
        problems.append("Open PRs from a task branch, not main.")
    gated = re.fullmatch(r"agent/(\d+)-directions", head)
    if gated:
        task = issue_body(repo or current_repo(), gated[1])
        option_count = sections(task["body"]).get("direction gate")
        if option_count not in ("2", "3") or not direction_pick(body, option_count):
            problems.append(f"Directions task #{gated[1]} needs its declared options and exactly one owner's choice.")
    states = [state for _, state in decisions(body, bool(gated))]
    if "unanswered" in states:
        problems.append(f"{count(states.count('unanswered'), 'decision')} for you without an answer: "
                        "tick exactly one option under each question in the PR description.")
    if "unapplied" in states:
        problems.append(f"{count(states.count('unapplied'), 'answer')} not applied yet: "
                        "comment `/revise` on the PR and the work is redone to match.")
    return problems


def pull_info(repo, pr):
    return json.loads(gh("api", f"repos/{repo}/pulls/{pr}", "--jq",
                         "{title, body, changed_files, commits, state, author: .user.login,"
                         " ref: .head.ref, sha: .head.sha, origin: .head.repo.full_name}"))


def hygiene(env, repo, pr):
    if pr:
        info = pull_info(repo, pr)
        holds = owner_holds(repo, info["ref"], info["body"] or "")
        problems = pr_prose(repo, pr, info)
    else:  # local check of a draft before a PR number exists
        holds = owner_holds(repo, env.get("PR_HEAD", ""), env.get("PR_BODY", ""))
        problems = lint(env.get("PR_TITLE", ""), "title") + lint(env.get("PR_BODY", ""), "body")
    for problem in holds + problems:
        print(f"FAIL  {problem}")
    if not (holds or problems):
        print("ok    PR hygiene")
    if env.get("GITHUB_OUTPUT") and pr and problems and not holds:
        with open(env["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            print("fixable=true", file=out)
    return int(bool(holds or problems))
