"""The protocol's operations. Each returns data and prints nothing;
the CLI formats it as text and the web server as JSON.

A workplan is read from the working tree when it is there, else from
its definition branch; it is editable only while that branch is
checked out.
"""

import datetime
import re
import stat
import subprocess
import tempfile
import textwrap
from pathlib import Path

from workplan import card as cards
from workplan import git, plans
from workplan.git import Fail
from workplan.plans import commit_for, master_ref, patch_applied, state

CARD = plans.ROOT / "board.svg"

PROJECT_FILES = ("README.md", "PRINCIPLES.md", "BACKLOG.md", "config.toml", "dispatch.sh")

GITIGNORE = (
    "workplans/*/*/output.patch",
    "workplans/*/*/COMMIT_MSG",
)

DOCUMENT = re.compile(r"WORKPLAN\.md|\d{4}/(?:TASK|BREAKDOWN|NOTES)\.md")

CHANGE_PLACEHOLDER = "<The change, in a sentence or two.>"
INTENT_PLACEHOLDER = "<The kind of work and its effect, in one sentence.>"
CONTEXT_PLACEHOLDER = """<The code, files and facts needed to work on the tasks. Name files by
their paths; an agent without tools is given the files named here.>"""
GOAL_PLACEHOLDER = "<What is true when this workplan reaches master, in a few sentences.>"

HOOK_MARK = "# installed by workplan"
HOOK = f"""#!/bin/sh
{HOOK_MARK}
command -v workplan >/dev/null 2>&1 || exit 0
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_PREFIX GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL \\
    GIT_AUTHOR_DATE GIT_COMMITTER_NAME GIT_COMMITTER_EMAIL GIT_COMMITTER_DATE
( workplan route --dispatch HEAD >/dev/null 2>&1 & )
"""
HOOKS = ("post-commit", "post-merge")


def _need(path: Path) -> Path:
    if not path.is_file():
        raise Fail(f"{path}: not found")
    return path


# ---------------------------------------------------------------------------
# init and plan
# ---------------------------------------------------------------------------

def commit_paths(paths: list[str], message: str) -> str | None:
    """Commit the paths alone, whatever else is staged; None when they
    hold no change."""
    git.run("add", "--", *paths)
    if git.ok("diff", "--cached", "--quiet", "--", *paths):
        return None
    git.run("commit", "-q", "-m", message, "--", *paths)
    return git.run("log", "-1", "--format=%h %s")


def init() -> list[str]:
    """Create workplans/ with its README, principles, backlog, config and
    dispatch script, add the working files to .gitignore, and commit
    them. Existing files are left alone."""
    done, paths = [], []
    for name in PROJECT_FILES:
        path = plans.ROOT / name
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            text = plans.template_text("project", name)
            if name == "config.toml":
                current = subprocess.run(["git", "symbolic-ref", "--short", "-q", "HEAD"],
                                         capture_output=True, text=True).stdout.strip()
                text = re.sub(r'^parent = "master"', f'parent = "{current or "master"}"', text,
                              count=1, flags=re.M)
            path.write_text(text)
            if name == "dispatch.sh":
                path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
            done.append(f"created {path}")
            paths.append(str(path))

    ignore = Path(".gitignore")
    lines = ignore.read_text().splitlines() if ignore.is_file() else []
    missing = [line for line in GITIGNORE if line not in lines]
    if missing:
        text = ignore.read_text() if ignore.is_file() else ""
        if text and not text.endswith("\n"):
            text += "\n"
        ignore.write_text(text + "\n".join(missing) + "\n")
        done.append("added to .gitignore: " + ", ".join(missing))
        paths.append(str(ignore))

    if paths:
        git.run("add", "--", *paths)
        git.run("commit", "-q", "-m", "workplan init", "--", *paths)
        done.append("committed: " + git.run("log", "-1", "--format=%h %s"))
    return done


def backlog_context(item: dict) -> str:
    """WORKPLAN.md's Context for a workplan started from a backlog item."""
    tasks = [textwrap.fill(t, 70, initial_indent="- ", subsequent_indent="  ")
             for t in item["tasks"]]
    depends = [f"Depends: {', '.join(item['depends'])}"] if item["depends"] else []
    return "\n\n".join(["From the backlog item:", *(["\n".join(tasks)] if tasks else []),
                         *depends])


def plan(name: str | None, master: str, goal: str | None = None, today: str | None = None,
         text: str | None = None, item: str | None = None) -> dict:
    """A new workplan: WORKPLAN.md from its template, or the text given,
    committed as '<id> workplan' on a new branch from master. With
    neither a goal nor a text, the editor opens on the rendered template,
    as git commit does; leaving it unchanged creates nothing. From a
    backlog item, the goal and context are the item's, and the item
    leaves BACKLOG.md in the same commit."""
    start = master_ref(master)
    found = None
    if item:
        try:
            backlog = git.run("show", f"{start}:{plans.BACKLOG}", strip=False)
        except Fail:
            backlog = ""
        found = plans.item(item, backlog)
        name = name or found["name"]
        goal = goal or found["goal"]
    if not name:
        raise Fail("a new workplan needs a name")
    if not plans.NAME.fullmatch(name):
        raise Fail(f"{name}: a workplan name is lower-case words joined by '-'")
    wid = f"{today or datetime.date.today().isoformat()}-{name}"
    branch = plans.branch_of(wid)
    if (plans.ROOT / wid).exists():
        raise Fail(f"workplan {wid} exists")
    if git.ref_exists(f"refs/heads/{branch}"):
        raise Fail(f"branch {branch} exists")

    rendered = plans.render("documents", "WORKPLAN.md", id=wid,
                                title=name.replace("-", " "), intent=INTENT_PLACEHOLDER,
                                goal=" ".join(goal.split()) if goal else GOAL_PLACEHOLDER,
                                context=backlog_context(found) if found else CONTEXT_PLACEHOLDER)
    if text is not None:
        if m := re.search(r"^# Workplan (\S+):", text, re.M):
            if m[1] != wid:
                raise Fail(f"the WORKPLAN.md is for {m[1]}, not {wid}")
        text = text if text.endswith("\n") else text + "\n"
    elif goal:
        text = rendered
    else:
        with tempfile.TemporaryDirectory(prefix="workplan-") as tmp:
            draft = Path(tmp) / "WORKPLAN.md"
            draft.write_text(rendered)
            git.edit(draft)
            text = draft.read_text()
        if not text.strip() or text == rendered:
            raise Fail("WORKPLAN.md unchanged; no workplan created")

    git.run("switch", "-q", "-c", branch, start)
    path = plans.plan_path(wid)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    paths = [str(path)]
    if found:
        blocks = plans.item_blocks(plans.BACKLOG.read_text())
        kept = [b for b in blocks[1:] if plans.item_name(b) != found["name"]]
        plans.BACKLOG.write_text("".join([blocks[0], *kept]).rstrip("\n") + "\n")
        paths.append(str(plans.BACKLOG))
    return {"workplan": wid, "branch": branch, "created": str(path),
            "item": found["name"] if found else None,
            "commit": commit_paths(paths, f"{wid} workplan")}


# ---------------------------------------------------------------------------
# status
# ---------------------------------------------------------------------------

def task_status(tid: str, master: str) -> dict:
    name, detail = state(tid, master)
    path = plans.ROOT / tid / "TASK.md"
    text = path.read_text() if path.is_file() else ""
    return {
        "id": tid,
        "state": name,
        "detail": detail,
        "title": plans.task_title(tid),
        "depends": plans.depends_on(tid),
        "effects": plans.effects_of(text),
        "trailers": dict(plans.trailers(text)) if text else {},
    }


def next_steps(wid: str, tasks: list[dict]) -> list[str]:
    """The commands for the first task, in WORKPLAN.md's order, whose
    state has a step; with none, merge once every task is complete."""
    if not tasks:
        return ["wp task gen", "wp task add"]
    rank = {n: i for i, n in enumerate(plans.listed(wid)[0])}
    for t in sorted(tasks, key=lambda t: rank.get(t["id"][-4:], len(rank))):
        n = t["id"][-4:]
        match t["state"]:
            case "refinement":
                return [f"wp patch gen {n}"]
            case "development":
                return [f"wp patch apply {n}"]
            case "testing":
                return [f"wp patch accept {n}", f"wp patch reject {n}"]
            case "stale":
                return [f"wp patch reject {n} && wp patch gen {n}"]
    states = {t["state"] for t in tasks}
    return ["wp merge"] if "complete" in states and states <= {"complete", "dropped"} else []


def remote_position(remote: str) -> tuple[int | None, int | None]:
    """HEAD's commits ahead of and behind its branch on the remote, as of
    the last fetch; None when the remote has no such branch."""
    ref = f"refs/remotes/{remote}/{git.branch()}"
    if not git.ok("rev-parse", "--verify", "-q", ref):
        return None, None
    behind, ahead = git.run("rev-list", "--left-right", "--count", f"{ref}...HEAD").split()
    return int(ahead), int(behind)


def editable(wid: str) -> bool:
    return git.branch() == plans.branch_of(wid)


def ref_status(wid: str, ref: str, master: str) -> dict:
    """A workplan's committed states, read from a branch: its WORKPLAN.md,
    its task directories, and the histories of master and the branch."""
    text = plans.read_ref(ref, plans.plan_path(wid))
    parts = plans.sections(text)
    tasks = plans.TASK_LINE.findall(parts.get("tasks", ""))
    dropped = plans.TASK_LINE.findall(parts.get("dropped", ""))
    listing = git.run("ls-tree", "--name-only", ref, f"{plans.ROOT}/{wid}/").splitlines()
    dirs = [Path(p).name for p in listing if plans.NNNN.fullmatch(Path(p).name)]
    merged_in = master_ref(master)

    rows = []
    for n in sorted(set(tasks) | set(dropped) | set(dirs)):
        tid = f"{wid}/{n}"
        task = plans.read_ref(ref, plans.ROOT / tid / "TASK.md")
        name, detail = "unknown", ""
        if commit := commit_for(tid, merged_in):
            name, detail = "merged", commit
        elif commit := commit_for(tid, ref):
            name, detail = "complete", commit
        elif n in dropped:
            name = "dropped"
        elif task:
            name = "refinement"
        elif n in tasks:
            name = "unspecified"
        rows.append({"id": tid, "state": name, "detail": detail,
                     "title": plans.title_of(task), "depends": plans.depends_of(task, wid),
                     "effects": plans.effects_of(task),
                     "trailers": dict(plans.trailers(task)) if task else {}})

    return {
        "workplan": wid,
        "title": plans.workplan_title_of(text),
        "goal": plans.goal_of(text),
        "branch": plans.branch_of(wid),
        "source": ref,
        "editable": False,
        "tasks": rows,
        "next": [],
        "remote": None,
        "ahead": None,
        "behind": None,
    }


def status(arg: str | None, master: str, remote: str | None = None) -> dict:
    if arg and ("/" in arg or plans.NNNN.fullmatch(arg)):
        tid = plans.task_id(arg)
        return {"workplan": tid.split("/")[0], "tasks": [task_status(tid, master)]}
    wid = arg or plans.current_workplan()
    if not (plans.ROOT / wid).is_dir() and (ref := plans.branches().get(wid)):
        return ref_status(wid, ref, master)
    wid = plans.workplan_id(wid)
    tasks = [task_status(tid, master) for tid in plans.workplan_tasks(wid)]
    if not (remote and editable(wid) and git.ok("remote", "get-url", remote)):
        remote = None
    ahead, behind = remote_position(remote) if remote else (None, None)
    return {
        "workplan": wid,
        "title": plans.workplan_title(wid),
        "goal": plans.goal(wid),
        "branch": plans.branch_of(wid),
        "source": "tree",
        "editable": editable(wid),
        "tasks": tasks,
        "next": next_steps(wid, tasks) if editable(wid) else [],
        "remote": remote,
        "ahead": ahead,
        "behind": behind,
    }


def workplan_diff(wid: str, master: str) -> str:
    """A workplan's whole diff: its squash commit once merged, else the
    parent branch against the workplan's branch, three dots."""
    if commit := plans.merges(master).get(wid):
        return git.run("show", "--format=", commit, strip=False).lstrip("\n")
    branch = plans.branch_of(wid)
    if not git.ref_exists(f"refs/heads/{branch}"):
        raise Fail(f"{wid} is not merged and has no branch {branch}")
    return git.run("diff", f"{master_ref(master)}...{branch}", strip=False)


def workplans(master: str) -> list[dict]:
    """Every workplan, in the order they reached master, then those not
    merged, by id: those in the working tree and those held only on a
    definition branch."""
    match = plans.BRANCH.match(git.branch() + "/")
    current = match[1] if match else None
    merged = plans.merges(master)
    rows = [{"id": wid, "title": plans.workplan_title(wid), "source": "tree",
             "branch": plans.branch_of(wid), "current": wid == current,
             "editable": editable(wid), "merged": merged.get(wid)} for wid in plans.workplans()]
    held = {row["id"] for row in rows}
    for wid, ref in plans.branches().items():
        if wid not in held:
            text = plans.read_ref(ref, plans.plan_path(wid))
            rows.append({"id": wid, "title": plans.workplan_title_of(text), "source": ref,
                         "branch": plans.branch_of(wid), "current": False, "editable": False,
                         "merged": merged.get(wid)})
    order = {wid: n for n, wid in enumerate(merged)}
    return sorted(rows, key=lambda row: (order.get(row["id"], len(order)), row["id"]))


def label(remote: str) -> str:
    """The repository's label for the card: OWNER/NAME from the remote's
    URL, else the name of the top-level folder."""
    url = git.run("remote", "get-url", remote) if git.ok("remote", "get-url", remote) else ""
    if m := re.search(r"[:/]([^/:]+/[^/:]+?)(?:\.git)?/*$", url):
        return m[1]
    return git.toplevel().name


def board(master: str, merging: str | None = None, remote: str = "origin",
          day: str | None = None) -> str:
    """The card's SVG: the backlog, the workplans not merged and those
    merged, newest first. merging names a workplan whose squash commit is
    being made; it counts as merged, newest."""
    rows = workplans(master)
    merged = [r for r in rows if r["merged"]] + [r for r in rows if r["id"] == merging
                                                 and not r["merged"]]
    active = [r for r in rows if not r["merged"] and r["id"] != merging]

    def title(row: dict) -> str:
        return row["title"] or row["id"]

    return cards.render(label(remote), [i["title"] for i in plans.items()],
                        [title(r) for r in active], [title(r) for r in reversed(merged)],
                        day or datetime.date.today().isoformat())


def document(wid: str, name: str) -> dict:
    """WORKPLAN.md or a task file, from the tree or the workplan's branch."""
    if not plans.ID.fullmatch(wid) or not DOCUMENT.fullmatch(name):
        raise Fail(f"{wid}/{name}: not a workplan document")
    path = plans.ROOT / wid / name
    if (plans.ROOT / wid).is_dir():
        return {"text": path.read_text() if path.is_file() else "", "editable": editable(wid)}
    if ref := plans.branches().get(wid):
        return {"text": plans.read_ref(ref, path), "editable": False}
    raise Fail(f"workplan {wid} not found")


def save_document(wid: str, name: str, text: str) -> dict:
    """Write WORKPLAN.md or a task file of the editable workplan, and
    commit it as '<id> edit <name>'."""
    if not plans.ID.fullmatch(wid) or not DOCUMENT.fullmatch(name):
        raise Fail(f"{wid}/{name}: not a workplan document")
    if not editable(wid):
        raise Fail(f"{wid} is editable only on {plans.branch_of(wid)}")
    path = plans.ROOT / wid / name
    if not path.parent.is_dir():
        raise Fail(f"{path.parent}: no such task")
    path.write_text(text if not text or text.endswith("\n") else text + "\n")
    return {"saved": str(path), "commit": commit_paths([str(path)], f"{wid} edit {name}")}


def add_task(wid: str, title: str, depends: list[str] | None = None,
             change: str | None = None, edit: bool = False) -> dict:
    """The next task of the editable workplan: TASK.md and BREAKDOWN.md
    from their templates, and its line in WORKPLAN.md; with edit, the
    editor opens on TASK.md. All are committed as '<id> add <nnnn>'."""
    if not editable(wid):
        raise Fail(f"{wid} is editable only on {plans.branch_of(wid)}")
    if not plans.plan_path(wid).is_file():
        raise Fail(f"{plans.plan_path(wid)}: not found")
    title = " ".join((title or "").split())
    if not title:
        raise Fail("a task needs a title")

    tasks, dropped = plans.listed(wid)
    known = set(tasks) | set(dropped) | set(plans.task_dirs(wid))
    numbers = []
    for dep in depends or []:
        n = dep.split("/")[-1]
        if not plans.NNNN.fullmatch(n) or n not in known:
            raise Fail(f"{dep}: no such task in {wid}")
        numbers.append(n)

    nnnn = plans.next_number(wid)
    tid = f"{wid}/{nnnn}"
    directory = plans.ROOT / tid
    directory.mkdir(parents=True)
    values = {"id": tid, "title": title}
    (directory / "TASK.md").write_text(plans.render(
        "documents", "TASK.md", **values, depends=", ".join(numbers) or "none",
        change=" ".join(change.split()) if change else CHANGE_PLACEHOLDER))
    (directory / "BREAKDOWN.md").write_text(plans.render("documents", "BREAKDOWN.md", **values))
    plans.add_task_line(wid, f"{nnnn}  {title}")
    if edit:
        git.edit(directory / "TASK.md")
    return {"task": tid, "created": [str(directory / "TASK.md"), str(directory / "BREAKDOWN.md")],
            "listed": str(plans.plan_path(wid)),
            "commit": commit_paths([str(directory), str(plans.plan_path(wid))],
                                   f"{wid} add {nnnn}")}


def drop_task(task: str, master: str) -> dict:
    """Move a task from Tasks to Dropped in WORKPLAN.md, and commit
    WORKPLAN.md as '<id> drop <nnnn>'."""
    tid = plans.task_id(task)
    wid, nnnn = tid.split("/")
    if not editable(wid):
        raise Fail(f"{wid} is editable only on {plans.branch_of(wid)}")
    name, detail = state(tid, master)
    if name in ("merged", "complete"):
        raise Fail(f"{tid} is {name}: {detail}")
    if name == "dropped":
        raise Fail(f"{tid} is dropped already")
    plans.move_task_line(wid, nnnn, "dropped")
    path = str(plans.plan_path(wid))
    git.run("commit", "-q", "-m", f"{wid} drop {nnnn}", "--", path)
    return {"task": tid, "commit": git.run("log", "-1", "--format=%h %s")}


def edit_document(wid: str, name: str) -> dict:
    """Open WORKPLAN.md or a task file of the editable workplan in the
    editor git uses, and commit it as '<id> edit <name>'."""
    if not plans.ID.fullmatch(wid) or not DOCUMENT.fullmatch(name):
        raise Fail(f"{wid}/{name}: not a workplan document")
    if not editable(wid):
        raise Fail(f"{wid} is editable only on {plans.branch_of(wid)}")
    path = plans.ROOT / wid / name
    if not path.parent.is_dir():
        raise Fail(f"{path.parent}: no such task")
    existed = path.exists()
    git.edit(path)
    if not existed and path.exists() and not path.read_text().strip():
        path.unlink()
    if not path.exists():
        return {"saved": str(path), "commit": None}
    return {"saved": str(path), "commit": commit_paths([str(path)], f"{wid} edit {name}")}


# ---------------------------------------------------------------------------
# the patch loop
# ---------------------------------------------------------------------------

def _patch(task: str) -> tuple[str, Path]:
    tid = plans.task_id(task)
    return tid, _need(plans.ROOT / tid / "output.patch")


def _uncommitted(tid: str, master: str) -> None:
    """Refuse a task whose patch is committed: its change is in history,
    so the patch reads as applied whether or not anything is staged."""
    name, commit = state(tid, master)
    if name in ("merged", "complete"):
        raise Fail(f"{tid} is {name}: {commit}")


def apply(task: str, master: str) -> str:
    """Stage the patch in the tree and the index; return its stat."""
    tid, patch = _patch(task)
    _uncommitted(tid, master)
    if patch_applied(patch):
        raise Fail(f"{patch}: already applied")
    git.run("apply", "--index", str(patch))
    return git.run("diff", "--cached", "--stat")


def diff(task: str) -> str:
    """The staged change when applied, else the patch itself."""
    _, patch = _patch(task)
    if patch_applied(patch):
        return git.run("diff", "--cached", strip=False)
    return patch.read_text()


def review(task: str, master: str) -> dict:
    """What a review of a patch needs: the task, its state, its commit
    message, its dependencies and their states, the stat and the diff.
    A committed task gives its commit's, with no output.patch needed; a
    merged task's commit is the squash commit."""
    tid = plans.task_id(task)
    name, detail = state(tid, master)
    if name in ("complete", "merged"):
        commit = detail.split()[0]
        return {
            "task": tid,
            "state": name,
            "title": plans.task_title(tid),
            "commit_msg": detail,
            "depends": [{"id": d, "state": state(d, master)[0]} for d in plans.depends_on(tid)],
            "stat": git.run("show", "--stat", "--format=", commit, strip=False).lstrip("\n"),
            "text": git.run("show", "--format=", commit, strip=False).lstrip("\n"),
        }
    tid, patch = _patch(task)
    msg = plans.ROOT / tid / "COMMIT_MSG"
    return {
        "task": tid,
        "state": name,
        "title": plans.task_title(tid),
        "commit_msg": msg.read_text().strip() if msg.is_file() else None,
        "depends": [{"id": d, "state": state(d, master)[0]} for d in plans.depends_on(tid)],
        "stat": git.run("apply", "--stat", str(patch), strip=False),
        "text": diff(task),
    }


def accept(task: str, master: str) -> dict:
    """Apply the patch if needed, and commit it with COMMIT_MSG, together
    with the task's directory and WORKPLAN.md. The whole index is
    committed; paths staged beforehand that the patch does not hold are
    named in the result, not refused."""
    tid, patch = _patch(task)
    wid = tid.split("/")[0]
    msg = _need(plans.ROOT / tid / "COMMIT_MSG")

    if git.branch() == master:
        raise Fail(f"HEAD is {master}; patch accept commits on the workplan branch")
    if tid.split("/")[1] not in plans.listed(wid)[0]:
        raise Fail(f"{tid} is not listed in WORKPLAN.md; add its line under ## Tasks")
    lines = msg.read_text().strip().splitlines()
    if len(lines) != 1 or not lines[0].startswith(f"{tid} "):
        raise Fail(f"{msg}: one line, starting '{tid} '")
    _uncommitted(tid, master)

    if not patch_applied(patch):
        git.run("apply", "--index", str(patch))
    git.run("add", "--", str(plans.ROOT / tid), str(plans.plan_path(wid)))
    numstat = git.run("apply", "--numstat", "-z", str(patch), strip=False).split("\0")
    ours = {f.rsplit("\t", 1)[-1] for f in numstat} | {str(plans.plan_path(wid))}
    staged = git.run("diff", "--cached", "--name-only", "-z", strip=False).split("\0")
    also = [p for p in staged if p and p not in ours and not p.startswith(f"{plans.ROOT / tid}/")]
    git.run("commit", "-q", "-F", str(msg))
    return {"commit": git.run("log", "-1", "--format=%h %s"), "also": also}


def reject(task: str, master: str) -> dict:
    """Take an uncommitted patch away: an applied one leaves the tree
    and the index first; then output.patch and COMMIT_MSG are deleted."""
    tid, patch = _patch(task)
    _uncommitted(tid, master)
    applied = patch_applied(patch)
    if applied:
        if not git.ok("apply", "--index", "-R", "--check", str(patch)):
            raise Fail(f"{patch}: the tree has edits to the patch's files; restore them first")
        git.run("apply", "--index", "-R", str(patch))
    removed = [str(patch)]
    patch.unlink()
    msg = plans.ROOT / tid / "COMMIT_MSG"
    if msg.exists():
        msg.unlink()
        removed.append(str(msg))
    return {"task": tid, "applied": applied, "removed": removed}


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def squash_message(wid: str, master: str, branch: str) -> str:
    subjects = [
        s for s in git.run("log", "--reverse", "--format=%s", f"{master}..{branch}").splitlines()
        if re.match(rf"{re.escape(wid)}/\d{{4}} ", s)
    ]
    if not subjects:
        raise Fail(f"no task commits on {branch} beyond {master}")
    breaking = ""
    for tid in sorted({s.split()[0] for s in subjects}):
        path = plans.ROOT / tid / "TASK.md"
        if path.is_file() and (text := plans.trailer(path.read_text(), "Breaking")):
            breaking += f"BREAKING-CHANGE: {text}\n"
    return plans.render(
        "documents", "SQUASH_COMMIT_MSG",
        id=wid,
        title=plans.workplan_title(wid),
        goal=plans.goal(wid),
        tasks="\n".join(subjects),
        breaking=breaking,
        path=str(plans.plan_path(wid)),
    )


def ready_to_merge(wid: str, master: str) -> str:
    """The workplan's branch, once every check before a merge passes."""
    branch = plans.branch_of(wid)
    if not git.ref_exists(f"refs/heads/{branch}"):
        raise Fail(f"branch {branch} does not exist")
    if not git.ref_exists(f"refs/heads/{master}"):
        raise Fail(f"no local branch {master}")
    if not git.clean():
        raise Fail("the tree has uncommitted changes")
    if not git.is_ancestor(master, branch):
        raise Fail(f"{branch} does not contain {master}; rebase it onto {master} first")

    _, dropped = plans.listed(wid)
    open_tasks = [
        tid for tid in plans.workplan_tasks(wid)
        if tid.split("/")[1] not in dropped
        and not (commit_for(tid, branch) or commit_for(tid, master))
    ]
    if open_tasks:
        raise Fail(f"not committed on {branch}: " + ", ".join(open_tasks))
    return branch


def merge_message(arg: str | None, master: str) -> str:
    """The message merge would open in the editor."""
    wid = plans.workplan_id(arg)
    return squash_message(wid, master, ready_to_merge(wid, master))


def merge_check(arg: str | None, master: str) -> str:
    """The workplan's branch, once every check before a merge passes and
    the branch is checked out; refuses as merge would, writing nothing."""
    branch = ready_to_merge(plans.workplan_id(arg), master)
    if git.branch() != branch:
        raise Fail(f"merge runs with {branch} checked out")
    return branch


def merge(arg: str | None, master: str, edit: bool = True, message: str | None = None,
          card: bool = False, remote: str = "origin") -> dict:
    """Squash workplan/<id>/definition into master, with the branch
    checked out. The message is the one given, or the SQUASH_COMMIT_MSG
    template rendered and opened in the editor, as git commit does. With
    card, workplans/board.svg is written after the squash and committed
    with it.

    Every listed task must be committed or dropped, and the branch must
    contain master. On any failure, master and the tree are restored; on
    success, the local branch is deleted.
    """
    wid = plans.workplan_id(arg)
    branch = merge_check(wid, master)

    text = message if message is not None else squash_message(wid, master, branch)

    previous = git.branch()
    with tempfile.TemporaryDirectory(prefix="workplan-") as tmp:
        draft = Path(tmp) / "SQUASH_COMMIT_MSG"
        draft.write_text(text)
        git.run("switch", "-q", master)
        try:
            git.run("merge", "--squash", branch)
            if card:
                CARD.write_text(board(master, wid, remote), encoding="utf-8")
                git.run("add", "--", str(CARD))
            if edit and message is None:
                git.interactive("commit", "-q", "-e", "-F", str(draft))
            else:
                git.run("commit", "-q", "-F", str(draft))
        except Fail:
            git.ok("reset", "--merge")
            git.ok("switch", "-q", previous)
            raise
    git.run("branch", "-q", "-D", branch)

    return {
        "workplan": wid,
        "commit": git.run("log", "-1", "--format=%h %s"),
        "next": ["workplan publish"],
    }


def publish(arg: str | None, parent: str, remote: str) -> dict:
    """Push the parent branch, then each tag on HEAD, then delete the
    workplan's branches on the remote, in that order. The workplan is
    the one named, else the one in HEAD's Workplan trailer; a HEAD with
    a tag and no trailer, such as a release commit, has none, and no
    branches are deleted. When a push fails, nothing after it is done."""
    if git.branch() != parent:
        raise Fail(f"publish runs with {parent} checked out")
    tags = sorted(git.run("tag", "--points-at", "HEAD").splitlines())
    wid = arg
    if wid is None:
        path = git.run("log", "-1", "--format=%(trailers:key=Workplan,valueonly)", "HEAD")
        if path:
            wid = Path(path.splitlines()[0]).parent.name
        elif not tags:
            raise Fail("HEAD has no Workplan trailer and no tag; name the workplan to publish")
    if wid is not None:
        if not plans.ID.fullmatch(wid):
            raise Fail(f"{wid} is not a workplan id")
        trailer = f"Workplan: {plans.ROOT}/{wid}/WORKPLAN.md"
        if not git.run("log", parent, "-F", f"--grep={trailer}", "--format=%h", "-n", "1"):
            raise Fail(f"{wid} is not merged into {parent}; run workplan merge first")
        branch = f"workplan/{wid}/definition"
        if git.ref_exists(f"refs/heads/{branch}"):
            raise Fail(f"{branch} still exists here; run workplan merge first")
    if not git.ok("remote", "get-url", remote):
        raise Fail(f"no remote {remote}")
    git.run("push", "-q", remote, parent)
    if tags:
        git.run("push", "-q", remote, *(f"refs/tags/{t}" for t in tags))
    deleted = []
    if wid is not None:
        heads = git.run("ls-remote", "--heads", remote, f"refs/heads/workplan/{wid}/*")
        deleted = [line.split("refs/heads/", 1)[1] for line in heads.splitlines() if line]
        if deleted:
            git.run("push", "-q", remote, "--delete", *deleted)
    return {"workplan": wid, "pushed": f"{parent} to {remote}", "tags": tags,
            "deleted": deleted}


CHANGELOG = Path("CHANGELOG.md")


def release_log(version: str) -> dict:
    """The changelog for version, from the latest tag, HEAD included, to
    HEAD; refuses unless version is a new tag name and a workplan was
    merged in that range."""
    if not git.ok("check-ref-format", f"refs/tags/{version}"):
        raise Fail(f"{version} is not a valid tag name")
    if git.ref_exists(f"refs/tags/{version}"):
        raise Fail(f"tag {version} exists")
    latest = subprocess.run(["git", "describe", "--tags", "--abbrev=0", "HEAD"],
                            capture_output=True, text=True).stdout.strip() or None
    log = changelog(latest, "HEAD", None, version)
    if not log["workplans"]:
        raise Fail(f"nothing to release: no workplan merged in "
                   f"{log['from'] or 'the history'}..HEAD")
    return log


def release_check(version: str, parent: str) -> dict:
    """release_log, once the parent branch is checked out with no changes
    to tracked files; refuses as release would, writing nothing."""
    log = release_log(version)
    if git.branch() != parent:
        raise Fail(f"release runs with {parent} checked out")
    if git.run("status", "--porcelain", "--untracked-files=no"):
        raise Fail("tracked files have changes; commit or stash them first")
    return log


def release(version: str, parent: str, show: bool = False) -> dict:
    """Write the changelog section for version under the title of
    CHANGELOG.md, commit it as "release <version>", and tag that commit
    version, in that order, once release_check passes. With show, the
    section is returned and nothing is written."""
    if show:
        return {"section": changelog_text(release_log(version))}
    section = changelog_text(release_check(version, parent))

    if CHANGELOG.is_file():
        text = CHANGELOG.read_text()
        first, _, rest = text.partition("\n")
        if first.startswith("# "):
            rest = rest.lstrip("\n")
            text = f"{first}\n\n{section}" + (f"\n{rest}" if rest else "")
        else:
            text = f"# Changelog\n\n{section}\n{text}"
    else:
        text = f"# Changelog\n\n{section}"
    CHANGELOG.write_text(text)
    commit = commit_paths([str(CHANGELOG)], f"release {version}")
    try:
        git.run("tag", version)
    except Fail as e:
        raise Fail(f"committed {commit}; tagging it {version} failed, and nothing is "
                   f"undone: {e}") from None
    return {
        "version": version,
        "commit": commit,
        "tag": version,
        "next": ["workplan publish"],
    }


# ---------------------------------------------------------------------------
# hooks
# ---------------------------------------------------------------------------

def install() -> list[str]:
    """Write post-commit and post-merge hooks that run `workplan route`.
    A hook not written by workplan is left in place."""
    hooks = git.git_path("hooks")
    hooks.mkdir(parents=True, exist_ok=True)
    done = []
    for name in HOOKS:
        path = hooks / name
        if path.exists() and HOOK_MARK not in path.read_text():
            done.append(f"skipped {path}: an existing hook; add `workplan route --dispatch HEAD` to it")
            continue
        path.write_text(HOOK)
        path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        done.append(f"wrote {path}")
    return done


SECTIONS = {"feat": "Added", "fix": "Fixed", "refactor": "Changed", "docs": "Changed",
            "test": "Changed", "chore": "Changed"}
SECTION_ORDER = ("Added", "Fixed", "Changed", "Other")


def changelog(start: str | None = None, end: str | None = None,
              audience: str | None = None, version: str | None = None) -> dict:
    """The changelog between two tags or commits, read from git alone:
    the squash commits with a Workplan trailer in start..end, and the
    trailer blocks of their tasks at end. The section is headed by
    version, dated today, else by a tag at end, else "Unreleased".
    Nothing is written."""
    end = end or "HEAD"
    end_sha = git.run("rev-parse", "--verify", f"{end}^{{commit}}")
    if start is None and git.ok("rev-parse", "--verify", f"{end_sha}^"):
        found = subprocess.run(["git", "describe", "--tags", "--abbrev=0", f"{end_sha}^"],
                               capture_output=True, text=True)
        start = found.stdout.strip() or None
    tags = git.run("tag", "--points-at", end_sha, "--sort=-v:refname").splitlines()
    span = f"{start}..{end_sha}" if start else end_sha
    log = git.run("log", "--reverse", "--format=%H%x1f%(trailers:key=Workplan,valueonly)%x1e",
                  span)

    workplans, entries = [], []
    for record in filter(None, (r.strip() for r in log.split("\x1e"))):
        sha, _, path = record.partition("\x1f")
        path = path.strip().splitlines()[0] if path.strip() else ""
        if not path:
            continue
        wid = Path(path).parent.name
        plan = git.run("show", f"{end_sha}:{path}", strip=False)
        workplan_title = plans.workplan_title_of(plan)
        workplans.append({"id": wid, "title": workplan_title, "commit": sha[:7]})
        for nnnn in plans.TASK_LINE.findall(plans.sections(plan).get("tasks", "")):
            tid = f"{wid}/{nnnn}"
            task_path = f"{Path(path).parent}/{nnnn}/TASK.md"
            if not git.ok("cat-file", "-e", f"{end_sha}:{task_path}"):
                continue
            text = git.run("show", f"{end_sha}:{task_path}", strip=False)
            keys = {k.lower(): v for k, v in reversed(plans.trailers(text))}
            change = (keys.get("change") or "").split()[:1]
            heard = (keys.get("audience") or "").split()[:1]
            if audience and heard and heard[0].lower() != audience.lower():
                continue
            entries.append({
                "task": tid, "title": plans.title_of(text),
                "workplan": wid, "workplan_title": workplan_title,
                "section": SECTIONS.get(change[0].lower(), "Other") if change else "Other",
                "audience": heard[0].lower() if heard else None,
                "breaking": keys.get("breaking"),
            })
    return {
        "heading": version or (tags[0] if tags else "Unreleased"),
        "date": (datetime.date.today().isoformat() if version
                 else git.run("log", "-1", "--format=%cs", end_sha)),
        "from": start, "to": end,
        "workplans": workplans,
        "entries": entries,
    }


def changelogs(audience: str | None = None, version: str | None = None) -> dict:
    """A section per tag, newest first in version order, each from the
    tag before it in that order; first, the section from the latest tag
    to HEAD, headed by version or "Unreleased", when HEAD has no tag and
    a workplan was merged since."""
    tags = git.run("tag", "--sort=-v:refname").splitlines()
    sections = []
    if not git.run("tag", "--points-at", "HEAD"):
        head = changelog(tags[0] if tags else None, "HEAD", audience, version)
        if head["workplans"]:
            sections.append(head)
    for i, tag in enumerate(tags):
        sections.append(changelog(tags[i + 1] if i + 1 < len(tags) else None, tag, audience))
    return {"sections": sections}


def changelog_text(log: dict) -> str:
    """A changelog section in Markdown: breaking changes first, then
    Added, Fixed, Changed and Other."""
    def line(e: dict, text: str) -> str:
        return f"- {text} ({e['workplan_title']}, {e['task']})"

    out = [f"## {log['heading']} ({log['date']})"]
    breaking = [line(e, e["breaking"]) for e in log["entries"] if e["breaking"]]
    groups = [("Breaking", breaking)] + [
        (name, [line(e, e["title"]) for e in log["entries"] if e["section"] == name])
        for name in SECTION_ORDER]
    for name, items in groups:
        if items:
            out += ["", f"### {name}", "", *items]
    if not log["entries"]:
        out += ["", f"No workplans were merged in {log['from'] or 'the history'}..{log['to']}."]
    return "\n".join(out) + "\n"
