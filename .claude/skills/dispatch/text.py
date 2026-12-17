"""Reading what people and agents wrote: issue forms, PR bodies, PRODUCT.md."""
import re

SECTION_RE = re.compile(r"^###[ \t]+(.+?)[ \t]*$", re.M)
OPTION_RE = re.compile(r"^[ \t]*[-*][ \t]+\[([ xX])\][ \t]+(.+)$", re.M)
EMPTY = {"", "_no response_", "none", "-", "unknown"}
MIN_OUTCOME_WORDS = 10  # an idea that says less than this about its outcome is too vague to plan
REFUSED_MARK = "<!-- factory-refused -->"


def clean(body):
    return re.sub(r"<!--.*?-->", "", body or "", flags=re.S)


def markdown_structure(spec):
    """Keep fenced examples as content while ignoring any headings and tables inside them."""
    lines = []
    fence = ""
    for line in spec.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
            elif line.strip():
                lines.append("    code")
        elif marker:
            fence = marker[1]
        elif line.startswith(("    ", "\t")):
            lines.append("    code")
        else:
            lines.append(line)
    return "\n".join(lines)


def sections(body):
    """The `### heading` parts of an issue form or a task file, by lower-case heading."""
    form = re.split(r"^Part of #\d+\. Spec: `", clean(body), maxsplit=1, flags=re.M)[0]
    parts = SECTION_RE.split(markdown_structure(form))
    return {k.strip().lower(): ("" if v.strip().lower() in EMPTY else v.strip())
            for k, v in zip(parts[1::2], parts[2::2])}


def labels(issue):
    return {(l["name"] if isinstance(l, dict) else l).lower() for l in issue.get("labels", [])}


def h2(text, name):
    """The text under the `## name` heading, up to the next `## ` heading. The heading may say more
    after the name ("## Decisions for you (2)"), so a brake that reads a section cannot be
    switched off by a longer title."""
    m = re.search(rf"^##[ \t]+{re.escape(name)}\b[^\n]*\n(.*?)(?=^##[ \t]|\Z)", clean(text), re.M | re.S | re.I)
    return m.group(1).strip() if m else ""


def direction_pick(body, count=None):
    """The marked option in the sole directions question. Its text names the reference."""
    visible = markdown_structure(clean(body))
    headings = re.findall(r"^##[ \t]+Decisions for you\b[^\n]*$", visible, re.M | re.I)
    if len(headings) != 1:
        return None
    parts = SECTION_RE.split(h2(visible, "Decisions for you"))
    if len(parts) != 3 or parts[1].strip().casefold() != "which direction?" or OPTION_RE.search(parts[0]):
        return None
    options = OPTION_RE.findall(parts[2])
    if len(options) not in (2, 3) or (count is not None and str(len(options)) != count):
        return None
    picked = [text.strip() for mark, text in options if mark != " "]
    return picked[0] if len(picked) == 1 and picked[0] else None


def decisions(body, directions=False):
    """Each "decision for you" in a PR body, as (question, state).

    unanswered  not exactly one option is ticked
    unapplied   the ticked option is not the one the work was built on: neither the one
                marked (recommended) nor one a revision has marked (applied)
    settled     anything else
    Options written with no `### question` above them count as one decision, so a section in
    the wrong shape holds the PR instead of slipping through.
    """
    if directions:
        return [("Which direction?", "settled" if direction_pick(body) else "unanswered")]
    parts = SECTION_RE.split(h2(markdown_structure(clean(body)), "Decisions for you"))
    blocks = list(zip(parts[1::2], parts[2::2]))
    if OPTION_RE.search(parts[0]):
        blocks.insert(0, ("options with no `### question` above them", parts[0]))
    out = []
    for question, block in blocks:
        options = OPTION_RE.findall(block)
        ticked = [text for mark, text in options if mark != " "]
        applied = [text for _, text in options if "(applied)" in text.lower()]
        if len(ticked) != 1:
            state = "unanswered"
        elif applied == ticked or (not applied and "(recommended)" in ticked[0].lower()):
            state = "settled"
        else:
            state = "unapplied"
        out.append((question.strip(), state))
    return out


def direction_set(body):
    """Did the owner tick "direction is set" on the idea? `grill` ticks it too, when a session ends."""
    return bool(re.search(r"^[ \t]*[-*][ \t]+\[[xX]\].*direction is set", clean(body), re.M | re.I))


def outcome_words(body):
    """How much an idea says about its outcome: the words under "Wanted outcome", or the whole
    text of an idea that was not filed with the form."""
    found = sections(body)
    text = found["wanted outcome"] if "wanted outcome" in found else clean(body)
    return len(re.findall(r"\w+", text))


def product_state(text):
    """missing, empty or filled: whether PRODUCT.md gives a planner any direction to go by.

    Headings, comments, quoted guidance and a table's header don't count, and neither does
    "Open questions": a list of what is undecided settles nothing.
    """
    if text is None:
        return "missing"
    parts = re.split(r"^##[ \t]+(.+?)[ \t]*$", clean(text), flags=re.M)
    for name, chunk in zip(parts[1::2], parts[2::2]):
        if name.strip().lower() == "open questions":
            continue
        lines = [l.strip() for l in chunk.splitlines() if l.strip() and not l.lstrip().startswith(">")]
        table = [l for l in lines if l.startswith("|")]
        said = [l for l in lines if not l.startswith("|")] + table[2:]  # past the header and its rule
        if any(re.search(r"\w{3}", l) for l in said):
            return "filled"
    return "empty"


def count(n, noun):
    return f"{n} {noun}{'' if n == 1 else 's'}"
