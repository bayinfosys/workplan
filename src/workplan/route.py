"""The next step after a commit.

The action and its targets come from the commit: the action is the
first of ACTIONS that has targets.

task-gen and patch-gen are carried out by the commands `task gen`
and `patch gen`.
"""

import re
import shlex
import subprocess

from workplan import git, plans

ACTIONS = ("complete", "review", "patch-gen", "task-gen", "none")

PLAN_PATH = re.compile(r"^workplans/([^/]+)/WORKPLAN\.md$")
TASK_PATH = re.compile(r"^workplans/([^/]+)/(\d{4})/(?:TASK|BREAKDOWN)\.md$")
TASK_SUBJECT = re.compile(r"^([^/\s]+)/(\d{4}) ")


def facts(rev: str) -> dict:
    """What a commit is: the current branch, its parents, subject,
    trailer and paths."""
    parents = git.run("rev-list", "--parents", "-n", "1", rev).split()[1:]
    if len(parents) > 1:
        out = git.run("diff", "--name-only", "-z", parents[0], rev, strip=False)
    else:
        out = git.run("diff-tree", "--no-commit-id", "--name-only", "-r", "-z", "--root",
                      rev, strip=False)
    return {
        "rev": git.run("rev-parse", "--short", rev),
        "branch": git.branch(),
        "parents": len(parents),
        "subject": git.run("log", "-1", "--format=%s", rev),
        "workplan": git.run("log", "-1", "--format=%(trailers:key=Workplan,valueonly)", rev),
        "paths": [p for p in out.split("\0") if p],
    }


def candidates(f: dict, master: str) -> dict[str, list[str]]:
    """Each action the commit could lead to, with its targets."""
    found: dict[str, list[str]] = {}

    if f["branch"] == master:
        if m := PLAN_PATH.match(f["workplan"]):
            found["complete"] = [m[1]]

    m = TASK_SUBJECT.match(f["subject"])
    if m and any(not p.startswith(f"{plans.ROOT}/") for p in f["paths"]):
        found["review"] = [f"{m[1]}/{m[2]}"]

    if tids := sorted({f"{m[1]}/{m[2]}" for p in f["paths"] if (m := TASK_PATH.match(p))}):
        found["patch-gen"] = tids

    if wids := sorted({m[1] for p in f["paths"] if (m := PLAN_PATH.match(p))}):
        found["task-gen"] = wids

    return found


def decide(rev: str, cfg: dict) -> dict:
    """The action and its targets, from the rules."""
    f = facts(rev)
    found = candidates(f, cfg["parent"])
    action = next((a for a in ACTIONS if a in found), "none")
    return {
        "rev": f["rev"],
        "branch": f["branch"],
        "action": action,
        "targets": found.get(action, []),
    }


def dispatch(decision: dict, cfg: dict) -> None:
    """Run route.dispatch with the action and its targets, unless the
    action is none."""
    command = cfg["route"]["dispatch"]
    if command and decision["action"] != "none":
        subprocess.run([*shlex.split(command), decision["action"], *decision["targets"]])
