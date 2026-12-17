"""Validate the success measure and the experience shared by a plan and its UI tasks."""
import re
from pathlib import Path

from text import clean, markdown_structure, sections


SURFACE_KINDS = {"web", "desktop", "native", "cli", "voice", "hardware"}
EXPERIENCE_PARTS = ("Journeys", "Surfaces", "States", "Copy", "Navigation")
INVENTORY_COLUMNS = ["name", "kind", "job", "lead", "new or existing"]


def surface_inventory(body, kinds):
    """Read the inventory table in spec-template.md, preserving whole surface names."""
    rows = []
    for line in body.splitlines():
        if "|" not in line:
            if rows:
                break
            continue
        row = line.strip().removeprefix("|").removesuffix("|")
        cells = [cell.strip().replace(r"\|", "|").casefold() for cell in re.split(r"(?<!\\)\|", row)]
        if rows or cells == INVENTORY_COLUMNS:
            rows.append(cells)
    if (len(rows) < 3 or rows[0] != INVENTORY_COLUMNS or len(rows[1]) != len(INVENTORY_COLUMNS)
            or not all(re.fullmatch(r":?-+:?", cell) for cell in rows[1])):
        return {}, ["'### Surfaces' needs a populated Name | Kind | Job | Lead | New or existing table"]
    gated, used_kinds, errors = {}, set(), []
    for row in rows[2:]:
        if len(row) != len(INVENTORY_COLUMNS) or not all(row):
            errors.append("'### Surfaces' needs five filled cells per inventory row")
            continue
        name, kind, _, lead, status = row
        if name in gated or "," in name:
            errors.append(f"'### Surfaces' needs a unique name without commas for '{name}'")
        nonvisual = (kind in {"voice", "cli", "hardware"} and lead == "none"
                     and (status == "new nonvisual" or (kind == "voice" and status == "new")))
        if kind not in kinds or (not nonvisual and status not in {"new", "existing", "new lead", "new mode"}):
            errors.append(f"'### Surfaces' row '{name}' needs a declared kind and a status of new, new lead, new mode or existing")
        gated[name] = status != "existing" and not nonvisual
        used_kinds.add(kind)
    if kinds - used_kinds:
        errors.append("'### Surfaces' needs a row for each declared kind: missing " + ", ".join(sorted(kinds - used_kinds)))
    return gated, errors


def success_measure_problem(spec):
    matches = re.findall(r"^##[ \t]+Success measure[ \t]*\n(.*?)(?=^##[ \t]|\Z)", spec,
                         re.S | re.M | re.I)
    if len(matches) != 1:
        return "add one '## Success measure' with a PRODUCT.md Goal and Metric"
    for label in ("Goal", "Metric"):
        values = re.findall(rf"^{label}:[ \t]*([^\n]+)$", matches[0], re.M | re.I)
        if (len(values) != 1 or not re.search(r"\w", values[0]) or values[0].strip().casefold()
                in {"tbd", "todo", "none", "_no response_", "unknown"} or values[0].lstrip().startswith("<")):
            return f"'## Success measure' needs one filled '{label}:' line"
    return ""


def validate_spec(spec_path, ui_tasks):
    spec = markdown_structure(clean(spec_path.read_text(encoding="utf-8")))
    errors = validate_experience(spec_path, spec, ui_tasks)
    problem = success_measure_problem(spec)
    if problem:
        errors.append(f"{spec_path}: {problem}")
    return errors


def validate_experience(spec_path, spec, ui_tasks):
    blocks = re.split(r"^##[ \t]+(.+?)[ \t]*$", spec, flags=re.MULTILINE)
    declarations = re.findall(r"^Surface:[ \t]*(.*)$", blocks[0], re.MULTILINE | re.IGNORECASE)
    if len(declarations) != 1:
        return [f"{spec_path}: declare one 'Surface:' line below the title"]
    kinds = {kind.strip().lower() for kind in declarations[0].split(",")}
    if kinds == {"none"}:
        return [f"{path}: UI task in a plan with 'Surface: none'" for path, *_ in ui_tasks]
    if not kinds <= SURFACE_KINDS:
        return [f"{spec_path}: 'Surface:' needs {', '.join(sorted(SURFACE_KINDS))} or 'none' alone"]

    headings = {heading.casefold(): body for heading, body in zip(blocks[1::2], blocks[2::2])}
    if "experience" not in headings:
        return [f"{spec_path}: add '## Experience' for a person-facing plan"]
    parts = sections(headings["experience"])
    errors = [f"{spec_path}: '### {part}' needs content under '## Experience'"
              for part in EXPERIENCE_PARTS if not parts.get(part.lower())]
    if not parts.get("surfaces"):
        return errors
    needs_gate, row_errors = surface_inventory(parts["surfaces"], kinds)
    errors.extend(f"{spec_path}: {error}" for error in row_errors)
    gates = {}
    builds = []
    for path, references, gate, blockers in ui_tasks:
        named = {name.strip().casefold() for name in references.split(",")}
        if not references or not named <= needs_gate.keys():
            errors.append(f"{path}: '### Surfaces' must name surfaces from the Experience inventory")
        if gate:
            for name in named:
                if name in gates or not needs_gate.get(name):
                    errors.append(f"{path}: directions for '{name}' require a single gate for a new surface, lead or mode")
                gates[name] = Path(path).name[:2]
        else:
            builds.append((path, named, set(blockers)))

    for name, required in needs_gate.items():
        if not required:
            continue
        if name not in gates:
            errors.append(f"{spec_path}: '{name}' needs a directions task with '### Direction gate'")
            continue
        consumers = [(path, deps) for path, named, deps in builds if name in named]
        if not consumers:
            errors.append(f"{spec_path}: '{name}' needs a UI build task blocked by {gates[name]}")
        for path, deps in consumers:
            if gates[name] not in deps:
                errors.append(f"{path}: build of '{name}' must be blocked by directions task {gates[name]}")
    return errors
