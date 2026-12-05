"""The workplan commands, declared once for the CLI and for HTTP.

Commands are over three nouns, workplan, task and patch. On the CLI the
workplan's commands are top-level verbs, as `new` and `merge`, and the
others are noun then verb, as `task add`; see registry.py for how a
declaration gives a CLI subcommand and an HTTP route. Each command returns data; its renderer gives the CLI's text.
"""

import os
import sys
from dataclasses import dataclass
from typing import Annotated

from workplan import __version__, agent, config, git, hooks, ops, plans, route, serve
from workplan.git import Fail
from workplan.registry import Flag, Positional, Registry

registry = Registry("workplan", "Plan and record development work in git.", __version__,
                    top=("workplan",))

WORKPLAN = Annotated[str, Positional("ID", "the workplan; the current one when left out",
                                     optional=True)]
TASK = Annotated[str, Positional("[ID/]NNNN", "the task")]
DOCS = ("TASK.md", "BREAKDOWN.md", "NOTES.md")


@dataclass
class Context:
    cfg: dict
    master: str
    interactive: bool


def cli_context() -> Context:
    """The context of a CLI run: the repository's root, its config."""
    os.chdir(git.toplevel())
    cfg = config.load()
    return Context(cfg, cfg["parent"], interactive=True)


def http_context() -> Context:
    """The context of an HTTP request: the config as it is now."""
    cfg = config.load()
    return Context(cfg, cfg["parent"], interactive=False)


def run_hook(ctx: Context, name: str, command, args: dict, result) -> None:
    """Run the hook of that name from [hooks], if one is set."""
    hooks.check(registry.hook_names(), ctx.cfg["hooks"])
    shell = ctx.cfg["hooks"].get(name)
    if not shell:
        return

    def running(hook: str, text: str) -> None:
        print(f"running {hook}: {text}", file=sys.stderr, flush=True)

    hooks.run(name, command.name, shell, args, result,
              on_run=running if ctx.interactive else None)


registry.hooks = run_hook


def read_reply(ctx: Context, reply: str | None) -> str:
    """A pasted reply: on the CLI, the file named, or standard input when
    none is; over HTTP, the text itself. A request never names a file."""
    if not ctx.interactive:
        if not reply:
            raise Fail("the reply is empty")
        return reply
    if reply and reply != "-":
        try:
            return open(reply).read()
        except OSError as e:
            raise Fail(f"{reply}: {e.strerror}") from e
    return sys.stdin.read()


# ---------------------------------------------------------------------------
# rendering

def lines(items: list[str]) -> str:
    return "\n".join(items)


def task_table(data: dict) -> str:
    return lines(f"{t['id']:<28} {t['state']:<12} {t['detail'] or t['title']}".rstrip()
                 for t in data["tasks"])


def render_status(data: dict) -> str:
    if "branch" not in data:
        return task_table(data)
    title = f"{data['workplan']}: {data['title']}" if data["title"] else data["workplan"]
    where = "" if data["editable"] else f" ({data['source']}, read-only)"
    out = [title, data["branch"] + where]
    if remote := data["remote"]:
        if data["ahead"] is None:
            out.append(f"not on {remote}")
        elif data["ahead"] == data["behind"] == 0:
            out.append(f"up to date with {remote}")
        else:
            out.append(f"{remote}: {data['ahead']} ahead, {data['behind']} behind")
    out += ["", task_table(data) if data["tasks"] else "no tasks"]
    if data["next"]:
        out += ["", "next: " + " or ".join(data["next"])]
    return lines(out)


def agent_report(result: dict) -> list[str]:
    return [result["report"], ""] if result.get("report") else []


def render_workplans(rows: list[dict]) -> str:
    return lines(f"{r['id']:<36} {'editable' if r['editable'] else 'read-only':<10} "
                 f"{r['source']}" + (f"  merged {r['merged']}" if r["merged"] else "") for r in rows)


def render_items(rows: list[dict]) -> str:
    return lines(f"{r['name']:<36} {len(r['tasks']):>2} task{'' if len(r['tasks']) == 1 else 's'}"
                 + (f"   depends: {', '.join(r['depends'])}" if r["depends"] else "") for r in rows)


def render_workplan(data: dict) -> str:
    where = data["source"] + ("" if data["editable"] else ", read-only")
    head = [data["title"] or data["workplan"], f"{data['branch']} ({where})", ""]
    if data["goal"]:
        head += [data["goal"], ""]
    return lines(head) + "\n" + task_table(data) + ("\n" + data["diff"] if data.get("diff") else "")


def render_task(data: dict) -> str:
    head = f"{data['id']}  {data['state']}  {data['detail']}".rstrip()
    return head + "\n\n" + data["documents"]["TASK.md"].rstrip()


def render_gen_task(result: dict) -> str:
    return lines(agent_report(result) + [f"defined {tid}" for tid in result["tasks"]]
                 + [f"committed {result['commit']}"])


def render_gen_patch(result: dict) -> str:
    out = agent_report(result) + [
        f"{result['patch']}: against {result['base']}, by {result['agent']}",
        f"COMMIT_MSG: {result['commit_msg']}",
    ]
    if result["note"]:
        out.append(f"note: {result['note']}")
    return lines(out + ["the tree is unchanged", "", "next:"] + [f"  {n}" for n in result["next"]])


def render_patch(data: dict) -> str:
    depends = ", ".join(f"{d['id'].split('/')[1]} {d['state']}" for d in data["depends"])
    head = [f"{data['task']}  {data['state']}  {data['title']}",
            f"commit   {data['commit_msg'] or '(none)'}",
            f"depends  {depends or 'none'}",
            "", data["stat"].rstrip()]
    return lines(head) + "\n\n" + data["text"]


def committed(result: dict) -> str:
    return f"committed {result['commit']}" if result.get("commit") else "nothing to commit"


def render_changelog(log: dict) -> str:
    sections = log["sections"] if "sections" in log else [log]
    return "\n".join(ops.changelog_text(s) for s in sections).rstrip("\n")


def render_release(result: dict) -> str:
    if "section" in result:
        return result["section"].rstrip("\n")
    return lines([f"committed {result['commit']}", f"tagged {result['tag']}", "",
                  "next:"] + [f"  {n}" for n in result["next"]])


def render_merge(result: dict) -> str:
    if "message" in result:
        return result["message"].rstrip()
    return lines([result["commit"], "", "next:"] + [f"  {n}" for n in result["next"]])


def merge_ready(ctx, *, workplan=None, **_) -> None:
    ops.merge_check(workplan, ctx.master)


def release_ready(ctx, *, version, **_) -> None:
    ops.release_check(version, ctx.master)


# ---------------------------------------------------------------------------
# workplan

@registry.command(help="create workplans/ in this repository, and commit it",
                  render=lines, cli_only=True, protocol=True)
def cmd_init(ctx):
    return ops.init()


@registry.command(help="every workplan, in the order they were merged, then the rest",
                  render=render_workplans)
def cmd_list_workplan(ctx):
    return ops.workplans(ctx.master)


@registry.command(help="a workplan: its goal, its tasks and WORKPLAN.md", render=render_workplan)
def cmd_show_workplan(ctx, *, workplan: WORKPLAN = None,
                      diff: Annotated[bool, Flag("add the workplan's diff: its squash commit "
                                                 "once merged, else the branch against the "
                                                 "parent")] = False):
    data = ops.status(workplan, ctx.master)
    data["text"] = ops.document(data["workplan"], "WORKPLAN.md")["text"]
    if diff:
        data["diff"] = ops.workplan_diff(data["workplan"], ctx.master)
    return data


@registry.command(help="a workplan on a new branch; the editor opens on WORKPLAN.md; "
                       "it is committed",
                  render=lambda r: f"switched to {r['branch']}\ncreated {r['created']}\n"
                  + (f"took {r['item']} from BACKLOG.md\n" if r["item"] else "")
                  + committed(r), protocol=True)
def cmd_new_workplan(ctx, *, name: Annotated[str, Positional(
                         "NAME", "lower-case words joined by -; the item's name with --backlog",
                         optional=True)] = None,
                     goal: Annotated[str, Flag("the goal; skips the editor", short="-m")] = None,
                     reply: Annotated[str, Flag("a whole WORKPLAN.md, from a chat or a file; "
                                                "- reads standard input")] = None,
                     backlog: Annotated[str, Flag("start from this BACKLOG.md item, which "
                                                  "leaves BACKLOG.md")] = None):
    if goal and reply:
        raise Fail("give a goal or a reply, not both")
    if reply is not None:
        return ops.plan(name, ctx.master, text=read_reply(ctx, reply), item=backlog)
    if not goal and not backlog and not ctx.interactive:
        raise Fail("a new workplan needs a goal")
    return ops.plan(name, ctx.master, goal=goal, item=backlog)


@registry.command(help="edit WORKPLAN.md: the editor, or the text given; it is committed",
                  render=lambda r: f"saved {r['saved']}\n" + committed(r), protocol=True)
def cmd_edit_workplan(ctx, *, workplan: WORKPLAN = None,
                      text: Annotated[str, Flag("the new text; skips the editor")] = None):
    wid = plans.workplan_id(workplan)
    if text is None:
        if not ctx.interactive:
            raise Fail("edit needs the text")
        return ops.edit_document(wid, "WORKPLAN.md")
    return ops.save_document(wid, "WORKPLAN.md", text)


@registry.command(help="squash the workplan into master, with its branch checked out; the "
                       "editor opens on the message",
                  render=render_merge, protocol=True, ready=merge_ready)
def cmd_merge_workplan(ctx, *, workplan: WORKPLAN = None,
                       message: Annotated[str, Flag("the message; skips the editor",
                                                    short="-m")] = None,
                       show: Annotated[bool, Flag("print the message; merge nothing")] = False):
    if show:
        return {"message": ops.merge_message(workplan, ctx.master)}
    return ops.merge(workplan, ctx.master, edit=ctx.interactive, message=message)


@registry.command(help="push the parent branch and each tag on HEAD, then delete the "
                       "workplan's branches on the remote",
                  render=lambda r: lines([f"pushed {r['pushed']}"]
                                         + [f"pushed tag {t}" for t in r["tags"]]
                                         + [f"deleted {b}" for b in r["deleted"]]),
                  protocol=True)
def cmd_publish_workplan(ctx, *, workplan: WORKPLAN = None):
    return ops.publish(workplan, ctx.master, ctx.cfg["remote"])


# ---------------------------------------------------------------------------
# task

@registry.command(help="the items of BACKLOG.md, in file order", render=render_items)
def cmd_list_backlog(ctx):
    return plans.items()


@registry.command(help="one item of BACKLOG.md, as written", render=lambda r: r["text"].rstrip("\n"))
def cmd_show_backlog(ctx, *, item: Annotated[str, Positional("NAME", "the item's name")]):
    return plans.item(item)


@registry.command(help="the workplan and its branch, each task's state, and the next step",
                  aliases=("status",), render=render_status)
def cmd_list_task(ctx, *, workplan: WORKPLAN = None):
    return ops.status(workplan, ctx.master, ctx.cfg["remote"])


@registry.command(help="a task: its state and its documents", render=render_task)
def cmd_show_task(ctx, *, task: TASK):
    tid = plans.task_id(task)
    wid, nnnn = tid.split("/")
    data = next((t for t in ops.status(wid, ctx.master)["tasks"] if t["id"] == tid), None)
    if data is None:
        raise Fail(f"{tid}: no such task")
    data["documents"] = {name: ops.document(wid, f"{nnnn}/{name}")["text"] for name in DOCS}
    data["editable"] = ops.document(wid, "WORKPLAN.md")["editable"]
    return data


@registry.command(help="the next task, from its templates; the editor opens on TASK.md; "
                       "it is committed",
                  render=lambda r: lines([*(f"added {t}" for t in r["tasks"]), committed(r)])
                  if "tasks" in r else f"{r['task']}: listed in {r['listed']}\n"
                  + lines([*(f"created {p}" for p in r["created"]), committed(r)]), protocol=True)
def cmd_add_task(ctx, *, title: Annotated[str, Positional("TITLE", "the task's title",
                                                         optional=True, many=True)] = None,
                 workplan: Annotated[str, Flag("the workplan; the current one when left out")] = None,
                 depend: Annotated[list[str], Flag("a task it depends on; repeat for more")] = None,
                 change: Annotated[str, Flag("the change; skips the editor", short="-m")] = None,
                 reply: Annotated[str, Flag("a task gen reply from a chat: a file, or - for "
                                            "standard input; its new tasks are added")] = None):
    wid = plans.workplan_id(workplan)
    if reply is not None:
        return agent.add_tasks(wid, read_reply(ctx, reply))
    return ops.add_task(wid, title, depend, change, edit=change is None and ctx.interactive)


@registry.command(help="the agent writes the tasks; WORKPLAN.md and the tasks are committed",
                  render=lambda r: r["prompt"] if "prompt" in r else render_gen_task(r),
                  protocol=True)
def cmd_gen_task(ctx, *, workplan: WORKPLAN = None,
                 prompt: Annotated[bool, Flag("print the prompt for a chat; change nothing")] = False):
    if prompt:
        return agent.prompt("task-gen", workplan)
    return agent.gen_task(workplan, ctx.cfg)


@registry.command(help="edit a task's document: the editor, or the text given; it is committed",
                  render=lambda r: f"saved {r['saved']}\n" + committed(r),
                  method="PUT", route="/api/task/{task}/{doc}", protocol=True)
def cmd_edit_task(ctx, *, task: TASK,
                  doc: Annotated[str, Flag("TASK.md, BREAKDOWN.md or NOTES.md")] = "TASK.md",
                  text: Annotated[str, Flag("the new text; skips the editor")] = None):
    tid = plans.task_id(task)
    wid, nnnn = tid.split("/")
    if text is None:
        if not ctx.interactive:
            raise Fail("task edit needs the text")
        return ops.edit_document(wid, f"{nnnn}/{doc}")
    return ops.save_document(wid, f"{nnnn}/{doc}", text)


@registry.command(help="move the task to Dropped in WORKPLAN.md, and commit it",
                  render=lambda r: r["commit"], protocol=True)
def cmd_drop_task(ctx, *, task: TASK):
    return ops.drop_task(task, ctx.master)


# ---------------------------------------------------------------------------
# patch

@registry.command(help="the patch for review: the task, its commit, its dependencies, and "
                       "the staged change if applied, else output.patch; a committed task's "
                       "commit",
                  render=render_patch)
def cmd_show_patch(ctx, *, task: TASK):
    return ops.review(task, ctx.master)


@registry.command(help="a reply from a chat becomes output.patch and COMMIT_MSG",
                  render=render_gen_patch, protocol=True)
def cmd_add_patch(ctx, *, task: TASK,
                  reply: Annotated[str, Positional("FILE", "the reply; standard input when "
                                                   "left out", optional=True)] = None):
    return agent.add_patch(task, read_reply(ctx, reply), ctx.cfg)


@registry.command(help="the agent writes output.patch and COMMIT_MSG",
                  render=lambda r: r["prompt"] if "prompt" in r else render_gen_patch(r),
                  protocol=True)
def cmd_gen_patch(ctx, *, task: TASK,
                  prompt: Annotated[bool, Flag("print the prompt for a chat; change nothing")] = False):
    if prompt:
        return agent.prompt("patch-gen", task)
    return agent.gen_patch(task, ctx.cfg)


@registry.command(help="stage the patch in the tree and the index", render=lambda r: r["stat"],
                  protocol=True)
def cmd_apply_patch(ctx, *, task: TASK):
    return {"stat": ops.apply(task, ctx.master)}


@registry.command(help="commit the patch with COMMIT_MSG and the task's files",
                  render=lambda r: lines([r["commit"]] + [f"also committed, staged and not in "
                                                          f"the patch: {p}" for p in r["also"]]),
                  protocol=True)
def cmd_accept_patch(ctx, *, task: TASK):
    return ops.accept(task, ctx.master)


@registry.command(help="delete an unapplied patch and its COMMIT_MSG",
                  render=lambda r: lines(f"removed {p}" for p in r["removed"]), protocol=True)
def cmd_drop_patch(ctx, *, task: TASK):
    return ops.drop_patch(task, ctx.master)


@registry.command(help="take an applied patch back out", render=lambda r: r["result"],
                  protocol=True)
def cmd_reject_patch(ctx, *, task: TASK):
    return {"result": ops.reject(task, ctx.master)}


# ---------------------------------------------------------------------------
# routing, hooks and the server

@registry.command(help="the changelog from the squash commits between two tags or commits; "
                       "--all, a section per tag",
                  render=render_changelog, method="GET", route="/api/changelog")
def cmd_changelog(ctx, *, start: Annotated[str, Positional("FROM", "a tag or commit; the latest "
                                                           "tag before TO when left out",
                                                           optional=True)] = None,
                  end: Annotated[str, Positional("TO", "a tag or commit; HEAD when left out",
                                                 optional=True)] = None,
                  audience: Annotated[str, Flag("keep the tasks for this audience, and those "
                                                "with none")] = None,
                  version: Annotated[str, Flag("head the section VERSION, dated today")] = None,
                  all: Annotated[bool, Flag("a section per tag, newest first")] = False):
    if all:
        if start or end:
            raise Fail("--all takes no FROM or TO")
        return ops.changelogs(audience, version)
    return ops.changelog(start, end, audience, version)


@registry.command(help="write the changelog section for VERSION into CHANGELOG.md, commit it "
                       "and tag the commit",
                  render=render_release, cli_only=True, protocol=True, ready=release_ready)
def cmd_release(ctx, *, version: Annotated[str, Positional("VERSION", "the new tag, such as "
                                                                      "v1.2.0")],
                show: Annotated[bool, Flag("print the section; write nothing")] = False):
    return ops.release(version, ctx.master, show=show)


@registry.command(help="the next step after a commit",
                  render=lambda d: " ".join([d["action"], *d["targets"]]),
                  method="GET", route="/api/route")
def cmd_route(ctx, *, rev: Annotated[str, Positional("REV", "the commit")] = "HEAD",
              dispatch: Annotated[bool, Flag("run route.dispatch with the result")] = False):
    decision = route.decide(rev, ctx.cfg)
    if ctx.interactive:
        print(f"route: {decision['source']} chose {decision['action']}; "
              f"the rules chose {decision['rule']}", file=sys.stderr)
    if dispatch:
        if not ctx.interactive:
            raise Fail("dispatch runs from the CLI")
        route.dispatch(decision, ctx.cfg)
    return decision


@registry.command(help="hooks that run route after each commit", render=lines, cli_only=True)
def cmd_install(ctx):
    return ops.install()


@registry.command(help="the board, in a local web page", cli_only=True)
def cmd_serve(ctx, *, port: Annotated[int, Flag("the port")] = 8765):
    server = serve.Server(port, registry, http_context)
    print(f"workplan serve: {server.url}", flush=True)
    print("Ctrl-C stops it.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return {}
