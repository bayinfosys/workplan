"""Workplans on disk: ids and documents, templates, and task states.

Paths are relative to the repository root; the CLI runs from there.

Templates are looked up in workplans/templates/<kind>/<name> first,
then in the package, and rendered with string.Template substitution
only: $name is replaced, $$ is a literal dollar sign.

A task's state is derived from git history and the files alone; the
first state in STATES that holds is the state.
"""

import contextlib
import contextvars
import re
from importlib import resources
from pathlib import Path
from string import Template

from workplan import git
from workplan.git import Fail

ROOT = Path("workplans")

ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")     # a workplan id
DATED = re.compile(r"\d{4}-\d{2}-\d{2}")            # a dated id starts so
NNNN = re.compile(r"\d{4}")                         # a task number
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")      # the name in a new id

TASK_LINE = re.compile(r"^(\d{4})\s", re.M)         # a task line in WORKPLAN.md
DEPENDS = re.compile(r"^Depends on (.+)$", re.M)    # the older dependency sentence in TASK.md
TITLE = re.compile(r"^# (.+)$", re.M)               # the title line of a document
BRANCH = re.compile(r"^workplan/([^/]+)/")          # a workplan's branches
HEADING = re.compile(r"^## (.+)$", re.M)
PLACEHOLDER = re.compile(r"<[^<>]*>")               # a template placeholder, as a trailer's whole value


def branch_of(wid: str) -> str:
    return f"workplan/{wid}/definition"


def plan_path(wid: str) -> Path:
    return ROOT / wid / "WORKPLAN.md"


def sections(text: str) -> dict[str, str]:
    """The text under each '## ' heading, keyed by the lower-cased heading."""
    found: dict[str, str] = {}
    matches = list(HEADING.finditer(text))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        found[m[1].strip().lower()] = text[m.end():end]
    return found


def workplans() -> list[str]:
    if not ROOT.is_dir():
        return []
    return sorted(p.name for p in ROOT.iterdir() if p.is_dir() and ID.fullmatch(p.name)
                  and p.name != "templates")


GUESS = contextvars.ContextVar("guess", default=True)


@contextlib.contextmanager
def named_only():
    """Within it, off a workplan branch, a workplan is named and never
    guessed: for commands that write."""
    token = GUESS.set(False)
    try:
        yield
    finally:
        GUESS.reset(token)


def current_workplan() -> str:
    """The current branch's workplan, else the newest dated workplan,
    else the only workplan; off a workplan branch within named_only,
    none."""
    branch = git.branch()
    if m := BRANCH.match(branch + "/"):
        return m[1]
    if not GUESS.get():
        raise Fail(f"on {branch}, a command that writes needs the workplan's id: "
                   "ID/NNNN for a task, ID for a workplan")
    names = workplans()
    dated = [n for n in names if DATED.match(n)]
    if dated:
        return dated[-1]
    if len(names) == 1:
        return names[0]
    raise Fail(f"no workplan for branch {branch}; name one")


def workplan_id(arg: str | None) -> str:
    wid = arg or current_workplan()
    if not ID.fullmatch(wid) or not (ROOT / wid).is_dir():
        raise Fail(f"workplan {wid} does not exist under {ROOT}/")
    return wid


def task_id(arg: str) -> str:
    """ID/NNNN as given, or NNNN in the current workplan."""
    tid = arg if "/" in arg else f"{current_workplan()}/{arg}"
    parts = tid.split("/")
    if len(parts) != 2 or not ID.fullmatch(parts[0]) or not NNNN.fullmatch(parts[1]):
        raise Fail(f"{arg}: a task id is <workplan>/<nnnn>, or <nnnn>")
    return tid


def listed(wid: str) -> tuple[list[str], list[str]]:
    """The task numbers WORKPLAN.md lists under Tasks and under Dropped."""
    path = plan_path(wid)
    if not path.is_file():
        return [], []
    parts = sections(path.read_text())
    return (TASK_LINE.findall(parts.get("tasks", "")),
            TASK_LINE.findall(parts.get("dropped", "")))


def task_dirs(wid: str) -> list[str]:
    base = ROOT / wid
    if not base.is_dir():
        return []
    return sorted(p.name for p in base.iterdir() if p.is_dir() and NNNN.fullmatch(p.name))


def workplan_tasks(wid: str) -> list[str]:
    """Every task WORKPLAN.md lists or workplans/<wid>/ holds."""
    tasks, dropped = listed(wid)
    return [f"{wid}/{n}" for n in sorted(set(tasks) | set(dropped) | set(task_dirs(wid)))]


def next_number(wid: str) -> str:
    tasks, dropped = listed(wid)
    numbers = [int(n) for n in [*tasks, *dropped, *task_dirs(wid)]]
    return f"{max(numbers) + 1 if numbers else 0:04d}"


def trailers(text: str) -> list[tuple[str, str]]:
    """The trailer block at the end of a document, as git reads it: the
    (key, value) pairs of its last paragraph, in order. A value that is a
    whole template placeholder, such as <users | developers | internal>,
    is left out."""
    out = git.run("interpret-trailers", "--parse", input=text if text.endswith("\n") else text + "\n")
    pairs = []
    for line in out.splitlines():
        key, sep, value = line.partition(":")
        if sep and not PLACEHOLDER.fullmatch(value.strip()):
            pairs.append((key.strip(), value.strip()))
    return pairs


def trailer(text: str, key: str) -> str | None:
    """The first value of a trailer, its key matched with case ignored."""
    return next((v for k, v in trailers(text) if k.lower() == key.lower()), None)


def depends_of(text: str, wid: str) -> list[str]:
    """The tasks a TASK.md depends on, in workplan wid: its Depends
    trailer, else its 'Depends on' sentence."""
    value = trailer(text, "Depends")
    lines = [value] if value is not None else DEPENDS.findall(text)
    return [f"{wid}/{n}" for line in lines for n in NNNN.findall(line)]


def depends_on(tid: str) -> list[str]:
    path = ROOT / tid / "TASK.md"
    return depends_of(path.read_text(), tid.split("/")[0]) if path.is_file() else []


BACKLOG = ROOT / "BACKLOG.md"


def item_blocks(text: str) -> list[str]:
    """BACKLOG.md split at each '## ' heading; the first block is the text
    before the first item."""
    return re.split(r"^(?=## )", text, flags=re.M)


def item_name(block: str) -> str:
    """An item's name: its heading as a slug."""
    title = block.partition("\n")[0][3:].strip()
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def items(text: str | None = None) -> list[dict]:
    """The items of BACKLOG.md, or of the text given, in file order. An
    item runs from its '## ' heading to the next."""
    if text is None:
        if not BACKLOG.is_file():
            return []
        text = BACKLOG.read_text()
    out = []
    for block in item_blocks(text)[1:]:
        heading, _, body = block.partition("\n")
        title = heading[3:].strip()
        name = item_name(block)
        if not NAME.fullmatch(name):
            raise git.Fail(f"BACKLOG.md: the heading {title!r} gives no item name")
        if any(i["name"] == name for i in out):
            raise git.Fail(f"BACKLOG.md: two items are named {name}")
        paragraphs = [p for p in re.split(r"\n\s*\n", body.strip()) if p]
        goal = ""
        if paragraphs and not paragraphs[0].startswith("- "):
            goal = " ".join(paragraphs[0].split())
        tasks = []
        for line in body.splitlines():
            if line.startswith("- "):
                tasks.append(line[2:].strip())
            elif line.startswith("  ") and tasks and line.strip():
                tasks[-1] += " " + line.strip()
        pairs = trailers(block)
        depends = next((v for k, v in pairs if k.lower() == "depends"), "")
        out.append({"name": name, "title": title, "goal": goal, "tasks": tasks,
                    "trailers": dict(pairs),
                    "depends": [d.strip() for d in depends.split(",") if d.strip()],
                    "text": block.rstrip() + "\n"})
    return out


def item(name: str, text: str | None = None) -> dict:
    """One item of BACKLOG.md, or of the text given, by name."""
    found = next((i for i in items(text) if i["name"] == name), None)
    if found is None:
        raise git.Fail(f"no item {name} in BACKLOG.md; wp backlog list names them")
    return found


def title_of(text: str) -> str:
    """The text of a document's first '# ' line."""
    m = TITLE.search(text)
    return m[1].strip() if m else ""


def effects_of(text: str) -> list[str]:
    """The bullets under a TASK.md's 'Effects:' line, continuation lines
    joined, up to the first line that is neither."""
    effects, inside = [], False
    for line in text.splitlines():
        if line.strip() == "Effects:":
            inside = True
        elif inside and line.startswith("- "):
            effects.append(line[2:].strip())
        elif inside and effects and line.startswith("  ") and line.strip():
            effects[-1] += " " + line.strip()
        elif inside and line.strip():
            break
    return effects


def goal_of(text: str) -> str:
    """The text of a WORKPLAN.md's Goal section."""
    return sections(text).get("goal", "").strip()


def workplan_title_of(text: str) -> str:
    """The title in a WORKPLAN.md's first line, '# Workplan <id>: <title>'."""
    heading = title_of(text)
    return heading.split(": ", 1)[1].strip() if ": " in heading else heading


def title(path: Path) -> str:
    return title_of(path.read_text()) if path.is_file() else ""


def task_title(tid: str) -> str:
    return title(ROOT / tid / "TASK.md")


def goal(wid: str) -> str:
    path = plan_path(wid)
    return goal_of(path.read_text()) if path.is_file() else ""


def workplan_title(wid: str) -> str:
    path = plan_path(wid)
    return workplan_title_of(path.read_text()) if path.is_file() else ""


def branches() -> dict[str, str]:
    """Each workplan held on a definition branch, mapped to that branch:
    the local branch, else origin's."""
    found: dict[str, str] = {}
    for pattern in ("refs/heads/workplan/*/definition",
                    "refs/remotes/origin/workplan/*/definition"):
        for ref in git.run("for-each-ref", "--format=%(refname:short)", pattern).splitlines():
            m = re.fullmatch(r"(?:origin/)?workplan/([^/]+)/definition", ref)
            if m and ID.fullmatch(m[1]) and m[1] not in found:
                found[m[1]] = ref
    return found


def read_ref(ref: str, path: Path | str) -> str:
    """A file's text on a branch, or empty when the branch lacks it."""
    if not git.ok("cat-file", "-e", f"{ref}:{path}"):
        return ""
    return git.run("show", f"{ref}:{path}", strip=False)


def section_span(text: str, name: str) -> tuple[int, int] | None:
    """Where a '## ' section's body starts and ends, by lower-cased name."""
    matches = list(HEADING.finditer(text))
    i = next((i for i, m in enumerate(matches) if m[1].strip().lower() == name), None)
    if i is None:
        return None
    return matches[i].end(), (matches[i + 1].start() if i + 1 < len(matches) else len(text))


def add_task_line(wid: str, line: str, section: str = "tasks") -> None:
    """Add a task line straight after the last line of a WORKPLAN.md
    section, Tasks unless another is named; a Dropped section is added
    when there is none."""
    path = plan_path(wid)
    text = path.read_text()
    span = section_span(text, section)
    if span is None:
        if section == "tasks":
            raise Fail(f"{path}: no '## Tasks' section")
        text = text.rstrip("\n") + f"\n\n## {section.title()}\n"
        span = section_span(text, section)
    start, end = span
    body = text[start:end].strip("\n")
    body = f"{body}\n{line}" if body else line
    result = text[:start] + "\n\n" + body + "\n\n" + text[end:].lstrip("\n")
    path.write_text(result.rstrip("\n") + "\n")


def move_task_line(wid: str, nnnn: str, section: str) -> None:
    """Move a task's entry, its line and the indented lines after it,
    from the Tasks section to another."""
    path = plan_path(wid)
    text = path.read_text()
    span = section_span(text, "tasks")
    if span is None:
        raise Fail(f"{path}: no '## Tasks' section")
    start, end = span
    lines = text[start:end].split("\n")
    first = next((i for i, l in enumerate(lines) if re.match(rf"{nnnn}\s", l)), None)
    if first is None:
        raise Fail(f"{path}: no line for {nnnn} under Tasks")
    last = first + 1
    while last < len(lines) and lines[last][:1].isspace() and lines[last].strip():
        last += 1
    entry = "\n".join(lines[first:last])
    body = "\n".join(lines[:first] + lines[last:])
    body = re.sub(r"\n{3,}", "\n\n", body).strip("\n")
    rebuilt = text[:start] + ("\n\n" + body if body else "") + "\n\n" + text[end:].lstrip("\n")
    path.write_text(rebuilt.rstrip("\n") + "\n")
    add_task_line(wid, entry, section)


# ---------------------------------------------------------------------------
# templates
# ---------------------------------------------------------------------------

def template_text(kind: str, name: str) -> str:
    local = ROOT / "templates" / kind / name
    if local.is_file():
        return local.read_text()
    packaged = resources.files("workplan") / "templates" / kind / name
    if not packaged.is_file():
        raise Fail(f"no template {kind}/{name}")
    return packaged.read_text()


def render(kind: str, name: str, **values: str) -> str:
    try:
        return Template(template_text(kind, name)).substitute(values)
    except (KeyError, ValueError) as e:
        raise Fail(f"template {kind}/{name}: {e}") from e


# ---------------------------------------------------------------------------
# states
# ---------------------------------------------------------------------------

STATES = (
    "merged", "complete", "dropped", "testing", "development",
    "waiting", "stale", "refinement", "unspecified", "unknown",
)


def master_ref(master: str) -> str:
    """Master, locally if it exists there, else on origin."""
    for ref in (master, f"origin/{master}"):
        if git.ref_exists(ref):
            return ref
    raise Fail(f"no branch {master}, locally or on origin")


def merges(master: str) -> dict[str, str]:
    """Each merged workplan's squash commit on master, oldest first: the
    first-parent commits whose Workplan trailer names a WORKPLAN.md."""
    try:
        ref = master_ref(master)
    except git.Fail:
        return {}
    out = git.run("log", "--first-parent", "--reverse", "--format=%h %(trailers:key=Workplan,"
                  "valueonly,separator=%x20)", ref)
    found = {}
    for line in out.splitlines():
        commit, *paths = line.split()
        for path in paths:
            if m := re.fullmatch(rf"{ROOT}/([^/]+)/WORKPLAN\.md", path):
                found.setdefault(m[1], commit)
    return found


def commit_for(tid: str, ref: str) -> str:
    """The latest commit in ref's history with a line starting with the
    task id: the task's commit, or the squash that lists it."""
    pattern = "^(\\+ )?" + tid.replace(".", "\\.") + " "
    return git.run("log", ref, "-E", f"--grep={pattern}", "--format=%h %s", "-n", "1")


def patch_applied(patch: Path) -> bool:
    """True when the index or the tree already holds the patch."""
    return (git.ok("apply", "--cached", "-R", "--check", str(patch))
            or git.ok("apply", "-R", "--check", str(patch)))


def state(tid: str, master: str, seen: frozenset = frozenset()) -> tuple[str, str]:
    """A task's state and its detail: the commit, or the tasks waited on.
    The first state in STATES that holds is the state."""
    for ref, name in ((master_ref(master), "merged"), ("HEAD", "complete")):
        if commit := commit_for(tid, ref):
            return name, commit

    wid, nnnn = tid.split("/")
    tasks, dropped = listed(wid)
    if nnnn in dropped:
        return "dropped", ""

    directory = ROOT / tid
    patch = directory / "output.patch"
    if patch.is_file():
        if patch_applied(patch):
            return "testing", ""
        if git.ok("apply", "--check", str(patch)):
            return "development", ""
        pending = [
            dep for dep in depends_on(tid)
            if dep not in seen
            and state(dep, master, seen | {tid})[0] not in ("merged", "complete")
        ]
        if pending:
            return "waiting", "on " + ", ".join(pending)
        return "stale", ""

    if (directory / "TASK.md").is_file():
        return "refinement", ""
    if nnnn in tasks:
        return "unspecified", ""
    return "unknown", ""
