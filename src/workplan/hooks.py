"""Hooks: shell commands from the [hooks] table of config.toml, run
before and after each protocol command. A pre hook that fails stops
the command before it changes anything; a post hook that fails makes
the command fail after its change, which stays."""

import json
import os
import re
import subprocess
import tempfile
from collections.abc import Callable
from typing import Any

from workplan import git, plans
from workplan.git import Fail

COMMIT = re.compile(r"([0-9a-f]{7,40}) ")


def check(names: set[str], hooks: dict) -> None:
    """Fail on a hook that names no protocol command."""
    unknown = sorted(set(hooks) - names)
    if unknown:
        raise Fail(f"unknown hook {', '.join(unknown)} in [hooks]; a hook is pre- or post- "
                   f"and a protocol command, such as pre-merge or post-patch-accept")


def environment(name: str, command: str, args: dict, result: Any) -> dict:
    """WP_HOOK, WP_COMMAND and WP_BRANCH; WP_WORKPLAN and WP_TASK from
    the result or the arguments; WP_COMMIT and WP_TAG from the result."""
    env = dict(os.environ, WP_HOOK=name, WP_COMMAND=command)
    if git.ok("rev-parse", "--verify", "-q", "HEAD"):
        env["WP_BRANCH"] = git.branch()
    found = result if isinstance(result, dict) else {}
    task = found.get("task") or args.get("task")
    if isinstance(task, str) and task:
        try:
            env["WP_TASK"] = plans.task_id(task)
        except Fail:
            env["WP_TASK"] = task
    workplan = found.get("workplan") or args.get("workplan")
    if isinstance(workplan, str) and workplan:
        env["WP_WORKPLAN"] = workplan
    elif "WP_TASK" in env and "/" in env["WP_TASK"]:
        env["WP_WORKPLAN"] = env["WP_TASK"].split("/")[0]
    else:
        try:
            env["WP_WORKPLAN"] = plans.workplan_id(None)
        except Fail:
            pass
    commit = found.get("commit") if found else result
    if isinstance(commit, str) and (m := COMMIT.match(commit + " ")):
        env["WP_COMMIT"] = m.group(1)
    if isinstance(found.get("tag"), str):
        env["WP_TAG"] = found["tag"]
    return env


def run(name: str, command: str, shell: str, args: dict, result: Any,
        on_run: Callable[[str, str], None] | None = None) -> None:
    """Run one hook from the repository root, with the arguments (pre) or
    the result (post) as JSON on its standard input; fail with the end
    of its output when it fails."""
    if on_run:
        on_run(name, shell)
    data = args if name.startswith("pre-") else result
    # The input comes from a file: a hook that exits without reading a
    # pipe would end wp with SIGPIPE, since the CLI restores its default.
    with tempfile.TemporaryFile("w+") as given:
        given.write(json.dumps(data, default=str))
        given.seek(0)
        done = subprocess.run(shell, shell=True, stdin=given,
                              capture_output=True, text=True,
                              env=environment(name, command, args, result))
    if done.returncode != 0:
        output = (done.stdout + done.stderr).strip()
        after = "nothing done" if name.startswith("pre-") else \
            f"{command} is done; nothing is undone"
        lines = [f"{name} failed (exit {done.returncode}): {shell}", output[-3000:], after]
        raise Fail("\n".join(line for line in lines if line))
