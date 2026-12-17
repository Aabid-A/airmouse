"""The unslop rules that have a textual test. All PR content is read as data."""
from bisect import bisect_right
from pathlib import Path
import re

from github import GhError, gh, gh_rows
from text import clean


RULES = [
    (1, r"\b(?:additionally|crucial|delve|enhance|pivotal|testament|vibrant|seamless|robust)\b|"
        r"\b(?:ever.changing landscape|foster innovation|showcase the power|underscore the importance)\b",
     "name what changed"),
    (2, r"\b(?:utilize|leverage|boasts|serves\s+as)\b", "use a plain verb"),
    (3, r"\b(?:paradigm shift|north star|nexus of|innovation flywheel)\b", "name the concrete thing"),
    (4, r"\b(?:in\s+order\s+to|it\s+is\s+important\s+to\s+note\s+that)\b", "cut the filler"),
    (11, r"\bnot (?:just|only)\b[^.?!\n]{1,120},?\s+but\b", "state the point directly"),
    (13, r"\b(?:experts say|studies show|research suggests)\b", "name the source"),
    (15, r"—|(?<!\d) – | – (?!\d)", "replace the pause with a full stop or comma"),
    (18, r"\*\*(\w+):\*\*\s+\1\b", "remove the repeated label"),
    (20, r"\b(?:i hope this helps|great question|happy to help)\b", "start or end on the fact"),
]
RULES = [(n, re.compile(pattern, re.I), message) for n, pattern, message in RULES]
DOC_SUFFIXES = {".md", ".markdown", ".mdx", ".rst", ".txt", ".adoc"}
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def document(path):
    path = Path(path.lower())
    if path.suffix == ".txt":
        # Build instructions and dependency lists have executable or package-manager syntax.
        if (path.name in {"cmakelists.txt", "meson_options.txt"}
                or re.fullmatch(r"(?:requirements|constraints)(?:[-_.].*)?\.txt", path.name)
                or {"requirements", "constraints"}.intersection(path.parts[:-1])):
            return False
    return path.suffix in DOC_SUFFIXES or path.name == "readme"


def lint(text, source, added=None):
    """Keep source line numbers while omitting examples, URLs and HTML comments."""
    lines = []
    issues = []
    fence = ""
    for n, line in enumerate(text.splitlines(), 1):
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
            line = ""
        elif marker:
            fence = marker[1]
            line = ""
        else:
            line = re.sub(r"(`+)[^`]*?\1|https?://[^\s)>]+", " ", line)
            ignore = re.search(r"<!--\s*slop-ignore\s*:\s*(.*?)\s*-->\s*$", line, re.I)
            if ignore:
                if ignore[1].strip():
                    line = ""
                elif added is None or n in added:
                    issues.append(f"{source}:{n}: slop-ignore needs a reason")
        lines.append(line)
    text = re.sub(r"<!--.*?(?:-->|\Z)", lambda m: "\n" * m[0].count("\n"),
                  "\n".join(lines), flags=re.S)
    breaks = [m.start() for m in re.finditer("\n", text)]
    for rule, pattern, message in RULES:
        for match in pattern.finditer(text):
            first = bisect_right(breaks, match.start()) + 1
            last = bisect_right(breaks, match.end() - 1) + 1
            if added is not None:
                first = next((i for i in range(first, last + 1) if i in added), None)
                if first is None:
                    continue
            issues.append(f"{source}:{first}: unslop {rule}, {message} ({match[0]!r})")
    return issues


def has_evidence(body):
    """Recognize output in a fenced block, while ignoring headings quoted inside one."""
    inside = False
    fence = ""
    for line in clean(body).splitlines():
        marker = FENCE.match(line)
        if marker:
            if not fence:
                fence = marker[1]
            elif marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
            continue
        if not fence and re.match(r"^#{1,2}(?:\s|$)", line):
            inside = bool(re.fullmatch(r"##[ \t]+Evidence[ \t]*#*[ \t]*", line, re.I))
            continue
        if inside and (fence or not re.match(r"^ {0,3}#{3,6}(?:\s|$)", line)):
            content = re.sub(r"^[\s#>*_:\-]*(?:Before|After)\b[\s*_:\-]*", "", line, flags=re.I)
            content = content.strip(" \t[]_*:#`-.>")
            if re.search(r"\w", content) and content.casefold() not in {"none", "n/a", "todo", "tbd"}:
                return True
    return False


def added_lines(patch):
    added = set()
    for line in patch.splitlines():
        if line.startswith("@@"):
            header = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", line)
            if not header:
                raise GhError("unreadable document diff header")
            n = int(header[1])
        elif line.startswith("+"):
            added.add(n)
            n += 1
        elif line.startswith(" "):
            n += 1
    return added


def pr_prose(repo, pr, info):
    """Inspect the current titles, commits and added doc lines, never the head checkout."""
    path = f"repos/{repo}/pulls/{pr}"
    files = gh_rows(path + "/files?per_page=100", ".[] | {filename, previous_filename, status, sha, additions, patch}")
    commits = gh_rows(path + "/commits?per_page=100", ".[] | {sha, message: .commit.message}")
    if len(files) != info["changed_files"] or len(commits) != info["commits"]:
        raise GhError("GitHub returned an incomplete file or commit list for this PR")
    problems = lint(info["title"], "title") + lint(info["body"] or "", "body")
    for commit in commits:
        problems.extend(lint(commit["message"], "commit " + commit["sha"][:8]))
    code = False
    for row in files:
        name = row["filename"]
        code |= not document(name) or not document(row.get("previous_filename") or name)
        if not document(name) or not row["additions"]:
            continue
        # Blobs at the SHA GitHub returned supply fence/comment context across diff hunks.
        blob = gh("api", "-H", "Accept: application/vnd.github.raw+json", f"repos/{repo}/git/blobs/{row['sha']}")
        added = None
        if row["status"] != "added":
            added = added_lines(row.get("patch") or "")
            if len(added) != row["additions"]:
                raise GhError(f"incomplete added lines for {name!r}; split the document change")
        problems.extend(lint(blob, repr(name), added))
    if code and not has_evidence(info["body"] or ""):
        problems.append("fill in ## Evidence with an observed result for the code change")
    return problems
