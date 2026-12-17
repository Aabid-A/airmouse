"""Small reading list for a task, built from its issue and the repository checkout."""
from pathlib import Path
import re

from text import clean, h2, sections


def excerpt(text, limit):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit - 1] + "…"


def document(path):
    """Only read ordinary Markdown under this checkout, including when a directory is a symlink."""
    try:
        if (path.suffix == ".md" and path.absolute() == path.resolve()
                and path.resolve().is_relative_to(Path.cwd()) and path.is_file()):
            with path.open(encoding="utf-8", errors="replace") as source:
                return clean(source.read(96_000))
    except (OSError, RuntimeError):
        return ""
    return ""


def mentions(text, name):
    return bool(name and re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text, re.I))


def related_docs(folder, terms):
    matches = []
    for path in sorted(Path(folder).glob("*.md")):
        name = re.sub(r"^\d+-", "", path.stem)
        if not (mentions(terms, name) or mentions(terms, name.replace("-", " ")) or mentions(terms, str(path))):
            continue
        body = document(path)
        if body:
            summary = re.search(r"^use_case:[ \t]*(.+)$", body, re.M)
            if summary:
                body = summary[1]
            matches.append(f"{path} — {excerpt(body, 130)}")
        if len(matches) == 3:
            break
    return matches



def spec_excerpt(body, context, title, number):
    """Select a linked Markdown section. publish() may use a custom --plans folder."""
    footer = re.search(r"^Part of #\d+\. Spec: `([^`\n]+/spec\.md)`", body, re.M)
    paths = [footer[1]] if footer else re.findall(r"(?<![\w./-])(docs/(?:plans|briefs)/[\w./-]+\.md)\b", context)
    best = None
    for source in paths[:6]:
        path = Path(source)
        if path.is_absolute() or ".." in path.parts or ".git" in path.parts:
            continue
        spec = document(path)
        headings = re.split(r"^#{2,3}[ \t]+(.+?)[ \t]*$", spec, flags=re.M)
        choice = (0, "", "")
        for heading, text in zip(headings[1::2], headings[2::2]):
            anchor = re.sub(r"[^\w -]", "", heading).lower().replace(" ", "-")
            normalized = re.sub(r"\W+", " ", heading.lower()).strip()
            same_title = re.sub(r"\W+", " ", title.lower()).strip()
            if mentions(context, heading) or mentions(context, "#" + anchor):
                score = 5
            elif mentions(heading, f"#{number}") or (same_title and same_title in normalized):
                score = 4
            else:
                score = {"Solution": 3, "Problem": 2, "Testing": 1}.get(heading, 0)
            if score > choice[0]:
                choice = (score, heading, text)
        if best is None or choice[0] > best[0]:
            best = (*choice, path, spec)
    if best:
        _, heading, text, path, spec = best
        return str(path) + (f" · {heading} — {text}" if heading else ""), spec
    return "", ""


def experience_excerpt(text, names, criteria):
    # Keep wrapped prose together. Tables and numbered journeys have one entry per row.
    chunks = re.split(r"\n\s*\n|\n(?=\s*(?:\||[-*] |\d+[.)] ))", text)
    criteria = " ".join(criteria.casefold().split())
    matched = []
    for chunk in chunks:
        chunk = " ".join(chunk.split())
        sentences = re.split(r"(?<=[.!?])\s+", chunk)
        if any(mentions(chunk, name) for name in names) or any(
                len(sentence) >= 10 and sentence.casefold() in criteria for sentence in sentences):
            matched.append(chunk)
    return " ".join(matched)


def reference_matches(terms, explicit, is_ui):
    if explicit or not is_ui:
        return explicit
    # The catalogue names concrete use cases (e.g. "portfolio ... work on scroll").
    words = set(re.findall(r"\w{3,}", terms.casefold())) - {"the", "for", "with", "and", "from"}
    matches = []
    for line in document(Path("design-references/INDEX.md")).splitlines():
        match = re.match(r"\|\s*\*\*([^*]+)\*\*\s*\|\s*\[[^\]]+\]\((sites/[\w-]+\.md)\)", line)
        if match:
            score = len(words.intersection(re.findall(r"\w{3,}", match[1].casefold())))
            if score >= 2:
                matches.append((-score, f"design-references/{match[2]} — {match[1]}"))
    return [row for _, row in sorted(matches)[:2]]


def context_pack(number, issue, picks=()):
    """Limit each kind of evidence separately so one long criterion can't hide its references."""
    body = issue.get("body") or ""
    parts = sections(body)
    context = parts.get("context", "")
    criteria = parts.get("acceptance criteria", "")
    rows = [f"Context pack for #{number}. Start with these excerpts and open their sources as needed."]

    def add(label, value, limit):
        if value:
            rows.append(f"- {label}: {excerpt(value, limit)}")

    add("Task", issue.get("title") or parts.get("why") or clean(body).split("Part of #")[0], 210)
    add("Criteria", criteria, 600)
    add("Files", parts.get("files", ""), 480)
    add("Context", context, 260)
    # The merged PR is the source of truth. Keep its number and the chosen path
    # even when the checked option contains several paragraphs of rationale.
    budget = 1900
    omitted = []
    for pr, pick in picks:
        path = re.search(r"design-references/directions/[^\s`)]+", pick)
        summary = excerpt(pick, 160)
        if path and path[0] not in summary:
            summary += " " + excerpt(path[0], 120)
        line = f"Use the owner's chosen reference from merged PR #{pr}: {summary}"
        if len(line) <= budget:
            rows.append(line)
            budget -= len(line)
        else:
            omitted.append(f"#{pr}")
    add("Additional merged directions PRs", ", ".join(omitted), 320)

    pointer, spec = spec_excerpt(body, context, issue.get("title") or "", number)
    add("Spec", pointer, 420)
    names = [x.strip() for x in parts.get("surfaces", "").split(",") if x.strip()]
    for label, text in sections(h2(spec, "Experience")).items():
        if label in {"journeys", "surfaces", "states", "copy", "navigation"}:
            add("Experience · " + label, experience_excerpt(text, names, criteria), 290)

    terms = "\n".join([issue.get("title") or "", parts.get("why", ""), criteria, parts.get("files", ""),
                       context, *(choice for _, choice in picks)])
    add("ADRs", " / ".join(related_docs("docs/adr", terms)), 540)
    glossary = document(Path("GLOSSARY.md"))
    entries = re.split(r"^\*\*([^*\n]+?)\*\*:?\s*", glossary, flags=re.M)
    definitions = [name + " — " + excerpt(definition.split("\n\n")[0], 160)
                   for name, definition in zip(entries[1::2], entries[2::2]) if mentions(terms, name)]
    if definitions:
        add("GLOSSARY.md", " / ".join(definitions), 500)
    refs = related_docs("design-references/sites", terms)
    refs = reference_matches(terms, refs, parts.get("type") == "ui" or bool(names))
    add("Design references", " / ".join(refs), 540)
    return "\n".join(rows)
