#!/usr/bin/env python3
"""Check added source lines in the worktree, including staged and untracked files."""
import argparse
import ast
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tokenize
from io import StringIO

PYTHON = {".py", ".pyi"}
SCRIPT = {".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts"}
SOURCE = PYTHON | SCRIPT | {".sh", ".bash", ".css", ".scss", ".less", ".html", ".svelte", ".vue", ".astro", ".go", ".rb", ".rs", ".java", ".kt", ".swift"}
IGNORE = re.compile(r"\bslop-ignore:\s*(?P<why>[^\n]*?)(?:\s*\*/)?\s*$")
HUNK = re.compile(rb"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", re.M)
CODE_COMMENT = re.compile(r"^(?:return\s+(?:[\w.]+(?:\([^()]*\))?|[\w.]+\s*[-+*/]\s*[\w.]+);?$|(?:const|let|var)\s+\w+\s*=|"
                          r"(?:if|for|while)\s+(?:\(.+\)\s*\{|.+:\s*$)|"
                          r"(?:[\w.]+\s*=\s*(?:[\w.]+\(|[\d\[{'\"])|[\w.]+\([^()]*\);?$))")


def git(*args):
    return subprocess.check_output(["git", *args])


def paths(*args):
    return [Path(os.fsdecode(p)) for p in git(*args).split(b"\0") if p]


def changed(base, explicit):
    if base:
        found = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "--end-of-options",
                                base + "^{commit}"], stdout=subprocess.PIPE)
        if found.returncode == 0:
            base = git("merge-base", "HEAD", found.stdout.strip().decode()).strip().decode()
        elif explicit:
            raise ValueError("CHECK_BASE or --base does not name a commit")
        else:
            base = None
    if not base:
        head = subprocess.run(["git", "rev-parse", "--verify", "-q", "HEAD"], stdout=subprocess.PIPE)
        base = head.stdout.strip().decode() if head.returncode == 0 else git("hash-object", "-t", "tree", "/dev/null").decode().strip()
    untracked = set(paths("ls-files", "--others", "--exclude-standard", "-z"))
    records = iter(git("diff", "--name-status", "--find-renames", "-z", base, "--").split(b"\0"))
    tracked = {}
    for status in records:
        if not status:
            break
        old = Path(os.fsdecode(next(records)))
        new = Path(os.fsdecode(next(records))) if status.startswith(b"R") else old
        tracked[new] = old
    additions = {}
    for path in sorted(untracked.union(tracked)):
        if path.suffix not in SOURCE or path.is_symlink() or not path.is_file():
            continue
        if path in untracked:
            additions[path] = set(range(1, len(path.read_bytes().splitlines()) + 1))
            continue
        pathspec = sorted({str(path), str(tracked[path])})
        diff = git("diff", "--no-ext-diff", "--no-textconv", "--unified=0", "--find-renames", base, "--", *pathspec)
        additions[path] = {n for start, count in HUNK.findall(diff)
                           for n in range(int(start), int(start) + int(count or 1))}
    return {p: lines for p, lines in additions.items() if lines}


def words(line):
    return re.findall(r"[a-z0-9]+", re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", line).lower())


def js_tokens(text):
    """Mask literal strings and comments while retaining code offsets, line numbers and comments."""
    pattern = r'''("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`|//[^\n]*|/\*[\s\S]*?\*/)'''
    comments = {}
    def mask(match):
        value = match[0]
        if value.startswith(("//", "/*")):
            start = text.count("\n", 0, match.start()) + 1
            for i, line in enumerate(value.splitlines()):
                comments[start + i] = line.strip().removeprefix("//").removeprefix("/*").removesuffix("*/").strip()
        return re.sub(r"[^\n]", " ", value)
    return re.sub(pattern, mask, text), comments


def check_source(path, text, added):
    lines = text.splitlines()
    comments = {}
    code = text
    findings = []
    if path.suffix in PYTHON:
        try:
            tokens = tokenize.generate_tokens(StringIO(text).readline)
            for token in tokens:
                if token.type == tokenize.COMMENT:
                    comments[token.start[0]] = token.string[1:].strip()
            tree = ast.parse(text)
        except (SyntaxError, tokenize.TokenError, IndentationError):
            tree = None  # the stack's syntax checks report parse errors
        for node in ast.walk(tree) if tree is not None else ():
            if isinstance(node, ast.ExceptHandler) and all(isinstance(s, ast.Pass) or
                    (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and s.value.value is Ellipsis)
                    for s in node.body):
                for n in sorted(added.intersection(range(node.lineno, node.end_lineno + 1)))[:1]:
                    findings.append((n, "swallowed-error"))
            if isinstance(node, ast.Call):
                name = ast.unparse(node.func)
                debug_print = (name == "print" and node.args and isinstance(node.args[0], ast.Constant)
                               and re.match(r"(?:debug|debugging)\b", str(node.args[0].value), re.I))
                if name in {"breakpoint", "pdb.set_trace", "ipdb.set_trace"} or debug_print:
                    findings.append((node.lineno, "debug-leftover"))
    elif path.suffix in SCRIPT:
        code, comments = js_tokens(text)
        for match in re.finditer(r"\bcatch\s*(?:\([^)]*\)\s*)?\{\s*\}", code):
            start, end = (code.count("\n", 0, pos) + 1 for pos in match.span())
            for n in sorted(added.intersection(range(start, end + 1)))[:1]:
                findings.append((n, "swallowed-error"))
        for match in re.finditer(r"(?<![\w.])debugger\b(?=\s*(?:;|\n|\}|$))|\bconsole\s*\.\s*debug\s*\(", code):
            findings.append((code.count("\n", 0, match.start()) + 1, "debug-leftover"))
        for match in re.finditer(r"\bconsole\s*\.\s*log\s*\(", code):
            if re.match(r"""\s*["'`](?:debug|debugging)\b""", text[match.end():], re.I):
                findings.append((code.count("\n", 0, match.start()) + 1, "debug-leftover"))
    else:
        for n, line in enumerate(lines, 1):
            comment = re.match(r"^\s*(?:#|//|/\*)\s*(.*?)(?:\s*\*/)?\s*$", line)
            if comment:
                comments[n] = comment[1]
    ignored = set()
    for n, comment in comments.items():
        marker = IGNORE.search(comment)
        if marker and re.search(r"\w", marker["why"]):
            ignored.add(n)
            continue
        if re.search(r"\bTODO\b", comment, re.I) and not re.search(r"#\d+\b", comment):
            findings.append((n, "todo-needs-issue"))
        if not lines[n-1].lstrip().startswith(("#", "//", "/*")):
            continue
        if CODE_COMMENT.match(comment):
            findings.append((n, "commented-code"))
        elif n < len(lines) and len(words(comment)) >= 2 and words(comment) == words(lines[n]):
            findings.append((n, "restated-comment"))
    return [(n, name) for n, name in findings if n in added and n not in ignored], ignored


def copies(additions, contents, size, ignored):
    # Save only windows introduced by the diff. Existing code is scanned once for matches.
    wanted = defaultdict(list)
    boilerplate = re.compile(r"^(?:from\s+\S+\s+import\b|import\s|#include\s|package\s|using\s)")
    def windows(text):
        lines = [line.strip() for line in text.splitlines()]
        for index in range(len(lines) - size + 1):
            block = tuple(lines[index:index + size])
            if sum(bool(re.search(r"\w", line)) and not bool(boilerplate.match(line)) for line in block) >= max(2, size - 1):
                yield index + 1, block
    for path, added in additions.items():
        for n, block in windows(contents[path]):
            if all(i in added and i not in ignored[path] for i in range(n, n + size)):
                wanted[(path.suffix, block)].append((path, n))
    if not wanted:
        return []
    seen = set()
    found = []
    files = set(paths("ls-files", "--cached", "--others", "--exclude-standard", "-z"))
    for path in sorted(files):
        if path.suffix not in SOURCE or path.is_symlink() or not path.is_file():
            continue
        text = contents.get(path)
        if text is None:
            text = path.read_text(errors="replace")
        for n, block in windows(text):
            for dest, start in wanted.get((path.suffix, block), ()):
                if dest in seen or (path == dest and abs(n - start) < size):
                    continue
                seen.add(dest)
                found.append((dest, start, f"copied-block from {path}:{n}"))
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=os.getenv("CHECK_BASE"))
    args = parser.parse_args()
    try:
        os.chdir(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\n")))
        cfg = json.loads(Path("factory.json").read_text()).get("slop", {}) if Path("factory.json").exists() else {}
        size = cfg.get("duplicateLines", 8)
        if type(size) is not int or size < 2:
            raise ValueError("slop.duplicateLines must be an integer of at least 2")
        additions = changed(args.base or "origin/main", bool(args.base))
        manifest = Path("scripts/factory-sources.json")
        try:
            stored = json.loads(manifest.read_text()) if manifest.exists() else {}
        except ValueError:
            stored = {}  # a different project file can occupy the same path
        shipped = {}
        if (isinstance(stored, dict) and stored.get("format") == "factory-source-hashes-v1"
                and isinstance(stored.get("files"), dict)):
            shipped = stored["files"]
        additions = {p: lines for p, lines in additions.items() if str(p) not in shipped or
                     hashlib.sha256(p.read_bytes()).hexdigest() != shipped[str(p)]}
        findings, contents, ignored = [], {}, {}
        for path, added in additions.items():
            contents[path] = path.read_text(errors="replace")
            found, ignored[path] = check_source(path, contents[path], added)
            findings.extend((path, n, rule) for n, rule in found)
        findings.extend(copies(additions, contents, size, ignored))
        for path, line, rule in sorted(set(findings)):
            print(f"{path}:{line}: {rule}")
        failed = bool(findings)
        commands = cfg.get("commands", [])
        if not isinstance(commands, list):
            raise ValueError("slop.commands must be an array of argument lists")
        for argv in commands:
            if not isinstance(argv, list) or not argv or not all(isinstance(v, str) and v for v in argv):
                raise ValueError("each slop command needs an executable and string arguments")
            if subprocess.run(argv).returncode:
                failed = True
        return int(failed)
    except (OSError, ValueError, subprocess.CalledProcessError) as err:
        print(f"slop-check: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
