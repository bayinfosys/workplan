# workplan

Plan and record development work in git, for agent-driven and
AI-assisted development.

[Site](https://workplan.bayis.co.uk) |
[PyPI](https://pypi.org/project/workplan/) |
[GitHub](https://github.com/bayinfosys/workplan)

A workplan breaks one goal into tasks. Each task is one commit; the
workplan reaches the parent branch, master or main, as one squash
commit listing every task. The
plans and the task definitions are Markdown files in `workplans/`, and
every task's state comes from git history. Any clone holds the whole
record, and every step can be done by hand with git and an editor:
[PROTOCOL.md](PROTOCOL.md) defines the protocol and gives each step as
git commands.

An agent, such as Claude Code, Codex, or a model behind any
OpenAI-compatible endpoint, defines the tasks and produces each task's
patch in a separate worktree. The maintainer reads each diff and
accepts or rejects it.

- **Git as state.** Plans, tasks and their states are files and
  commits; there is no other store, and any clone is the whole record.
- **A protocol, not a service.** No server, no account, any agent or
  none; [PROTOCOL.md](PROTOCOL.md) is enough to implement it again.

Every step can be done by hand; PROTOCOL.md gives each as git commands.
Most steps are several git operations in a fixed order: `patch accept`
applies the patch, checks COMMIT_MSG and commits it with the task's
files; `merge` runs the tests, squashes, commits and deletes the
branch. The library ensures that order, checks what a step needs
before it starts, and restores the tree when a step fails. It reads
and changes the repository through git commands only.

## Install

```bash
pipx install workplan
```

Python 3.11 or later and git. No other dependencies. It runs on
Linux; the hooks and dispatch.sh need a POSIX shell.

The command is `wp`; `workplan` is its full name, for use where
WP-CLI, the WordPress command line, also installs `wp`.

## Getting started

[GETTING_STARTED.md](GETTING_STARTED.md): trying it on this repository,
a first workplan without an agent, then with one.

## Commands

`wp` works on the current workplan, its tasks and its patches, as git
works on the checked-out branch. The checked-out branch names the
current workplan: `workplan/<id>/definition` and
`workplan/<id>/task/<nnnn>` both name `<id>`. Switching branch is
switching workplan, one git command, so there is no `wp switch`; for a
workplan held only on the remote, git creates the tracking branch:

```bash
wp list                                   # the workplans, and the branch holding each
git switch workplan/<id>/definition       # that workplan becomes current
```

Off a workplan branch, a command that reads takes the newest dated
workplan by id, else the only workplan; otherwise it needs the id. A
command that writes needs the id there, and never guesses. `list`, `changelog` and `serve` read across every workplan; `new`
and `merge` move between the parent branch and a workplan branch.

The commands that complete a step or change a document commit it:
`init`, `new`, `edit`, `task add`, `task gen`, `task edit`,
`task drop`, `patch accept`, `merge` and `release`. `patch apply`
stages a patch for review and commits nothing. `publish` is the only
command that pushes to a branch the remote already has.

The workplan's commands are verbs on their own: `new`, `list`, `show`,
`edit`, `merge` and `publish`; `new` and `merge` are the two that check
out another branch.
Tasks and patches take a noun, then a verb: `task add`, `patch show`.
`list` and `show` read; `add` is you supplying something; `gen` is the
agent producing it; `edit` changes a document; `apply`, `accept`,
`reject` and `merge` are the protocol's steps. `status` is a second
name for `task list`.

"master", in these documents and in the command's help and prompts,
refers to the parent branch of the workplan branch.

To write tasks yourself in place of `task gen`, use
`task add "Say goodbye" --depend 0000` for each.

`new` opens the editor git uses for commit messages, on WORKPLAN.md
rendered from its template; closing it unchanged creates nothing.
`new greeting -m "app.txt says goodbye"` writes the goal and skips the
editor. `new greeting --reply WORKPLAN.md` takes a whole WORKPLAN.md,
written by a chat or by hand; its heading must name the new id. `edit` and `task edit` open the editor the same way on an
existing document.

Every command that changes a document commits it, on the checked-out
branch and with nothing else that is staged: `new` as `<id> workplan`,
`task add` as `<id> add <nnnn>`, `task gen` as `<id> define tasks`,
and `edit` and `task edit` as
`<id> edit <document>`. An edit that changes nothing commits nothing.

Every command also runs under its full name, `workplan`.

Protocol commands change the repository in the protocol's terms; each
links to its git commands in PROTOCOL.md.

| Command | Does |
|---|---|
| [`init`](PROTOCOL.md#wp-init) | create `workplans/` with README, PRINCIPLES.md, BACKLOG.md, config.toml and dispatch.sh; add the working files to .gitignore; commit |
| [`new NAME [-m GOAL \| --reply FILE]`](PROTOCOL.md#wp-new) | `workplans/<date>-NAME/WORKPLAN.md` from its template, or the whole file given, on a new branch from the parent branch; commit |
| [`new [NAME] --backlog ITEM`](PROTOCOL.md#wp-new) | a workplan from a BACKLOG.md item; the item leaves BACKLOG.md in the same commit |
| [`edit [ID]`](PROTOCOL.md#wp-edit) | WORKPLAN.md in the editor; commit |
| [`merge [ID] [-m MESSAGE] [--show]`](PROTOCOL.md#wp-merge) | with the workplan's branch checked out, squash the workplan into the parent branch, with the message from its template; `--show` prints the message |
| [`publish [ID]`](PROTOCOL.md#wp-publish) | push the parent branch to the remote, then each tag on its head, then delete the workplan's branches there; stops, doing nothing after it, if a push is refused; after `release`, pushes the branch and the tag |
| [`release VERSION [--show]`](PROTOCOL.md#wp-release) | write the changelog section for VERSION under the title of CHANGELOG.md, commit it as `release VERSION` and tag that commit VERSION; refuses unless the parent branch is checked out with no changes to tracked files, VERSION is a new tag, and a workplan was merged since the latest tag; `--show` prints the section |
| [`task add TITLE [--depend N] [-m CHANGE]`](PROTOCOL.md#wp-task-add) | the next task's TASK.md and BREAKDOWN.md from their templates, and its line in WORKPLAN.md; the editor opens on TASK.md; commit |
| [`task gen [ID] [--prompt \| --reply [FILE]]`](PROTOCOL.md#wp-task-gen) | the new tasks, from the agent or from a chat's reply, listed in WORKPLAN.md and committed with it; `--prompt` prints the prompt for the chat |
| [`task edit NNNN [--doc NAME]`](PROTOCOL.md#wp-task-edit) | TASK.md, BREAKDOWN.md or NOTES.md in the editor; commit |
| [`task drop NNNN`](PROTOCOL.md#wp-task-drop) | move the task to `## Dropped` in WORKPLAN.md and commit WORKPLAN.md |
| [`patch gen NNNN [--prompt \| --reply [FILE]]`](PROTOCOL.md#wp-patch-gen) | output.patch and COMMIT_MSG, from the agent or from a chat's reply; `--prompt` prints the prompt for the chat |
| [`patch apply NNNN`](PROTOCOL.md#wp-patch-apply) | stage the patch in the tree and the index |
| [`patch accept NNNN`](PROTOCOL.md#wp-patch-accept) | commit the patch with COMMIT_MSG, together with the task's directory and WORKPLAN.md; names any other staged path it commits |
| [`patch reject NNNN`](PROTOCOL.md#wp-patch-reject) | take an applied patch out of the tree and the index, then delete output.patch and COMMIT_MSG |

Supporting commands read git or run the library; they change nothing
in the protocol.

| Command | Does |
|---|---|
| `list` | every workplan in the order it reached the parent branch, with its squash commit; then those not merged; whether each is editable |
| `backlog list` | the items of BACKLOG.md, in file order |
| `backlog show ITEM` | one item, as written |
| `show [ID] [--diff]` | the workplan's goal and its tasks' states; `--diff` adds its diff: the squash commit once merged, else its branch against the parent branch |
| `task list [ID]`, `status [ID]` | the workplan's id and branch, the branch against the remote, when one is set, as of the last fetch, each task's state, and the next step; a workplan held only on another branch shows its committed states |
| `task show NNNN` | the task's state and TASK.md |
| `patch show NNNN` | the task, its state, COMMIT_MSG, its dependencies and their states, the files changed; then the staged change if applied, else output.patch; a committed task gives its commit |
| `changelog [FROM] [TO] [--audience NAME] [--version VERSION] [--all]` | the changelog in Markdown, from the squash commits between two tags or commits and their tasks' trailers; `--version` heads it VERSION, dated today; `--all` gives a section per tag, newest first; writes nothing |
| `route [REV] [--dispatch]` | the next step after a commit |
| `install` | post-commit and post-merge hooks that run `route --dispatch` |
| `serve [--port N]` | the board in a local web page, on 127.0.0.1 |

A task is `ID/NNNN`, or `NNNN` in the current branch's workplan. Every
command takes `--json` to print its result as JSON.

## The loops

The work runs as three loops, one inside the next: a workplan holds
tasks, and each task goes round its patch until the check passes.
Any chat can do the agent's work. `--prompt` prints one stream: the
instructions and the files they name. Paste it into the chat.
`--reply` reads the chat's answer back: task files under their path
lines, or a commit message line and a diff. With no file, `--reply`
reads standard input. The formats are in
[PROTOCOL.md, Replies](PROTOCOL.md#replies).

```bash
wp backlog list                         # the candidate workplans
wp new --backlog ITEM                   # a workplan from one; or: wp new NAME --reply WORKPLAN.md
wp task gen --prompt > prompt.md        # paste into a chat
wp task gen --reply tasks.md            # its new tasks, committed

# each round
wp status                               # each task's state; next: the step to take
wp patch gen NNNN --prompt > prompt.md  # paste into a chat
wp patch gen NNNN --reply reply.md      # output.patch and COMMIT_MSG; the tree is unchanged
wp patch show NNNN                      # read the diff
wp patch apply NNNN                     # staged; post-patch-apply runs the check
wp patch accept NNNN                    # committed with the task's files

# when the check fails
wp patch reject NNNN                    # the patch comes out and is deleted
wp task edit NNNN --doc NOTES.md        # the check's output
wp patch gen NNNN                       # NOTES.md goes with the task; or --prompt, then --reply
wp patch apply NNNN                     # the check runs again

# when every task is complete
wp merge                                # one squash commit on the parent branch
wp publish                              # push the parent branch, delete the workplan's branches
```

`patch gen --reply` applies the reply's diff to the head of the
workplan's branch in a separate worktree. It refuses a reply with no
diff, or one that does not apply. `patch gen` leaves the tree
unchanged, and prints the next steps. `patch apply` stages the patch and runs the
`post-patch-apply` hook (Hooks); a hook that fails leaves the patch
applied, in `testing`, for `patch reject`. `patch reject` deletes a
patch, applied or not. `wp task edit NNNN` before `wp patch gen
NNNN` changes a task's scope. In the page, Copy prompt and Paste reply
do the same as `--prompt` and `--reply`, beside Gen tasks and Gen
patch.

Items are added, edited and removed by hand: one edit to BACKLOG.md,
one commit. `wp new --backlog` takes an item out. Start on the page's
Backlog view does the same.

## Changelog

Each task ends with git trailers saying what kind of change it makes,
for whom, and what it breaks:

```
Depends: 0000
Change: feat
Audience: users
Breaking: wp add-task is now wp task add
```

`wp changelog` reads the squash commits since the latest tag,
and each of their tasks' trailers, and prints a changelog: breaking
changes first, then Added, Fixed, Changed and Other.

```bash
wp changelog                     # the latest tag to HEAD
wp changelog v0.1.0 v0.2.0       # between two tags or commits
wp changelog --audience users    # leave out developers and internal
wp changelog --version v0.4.0    # headed v0.4.0, dated today, before the tag exists
wp changelog --all               # a section per tag, newest first
```

A section is headed by `--version`, else by a tag at TO, else
"Unreleased". `--all` takes the tags in version order, each section
from the tag before it, with the section since the latest tag first
when a workplan was merged since.

It reads git and writes nothing; its output can go into CHANGELOG.md
or a release. The squash commits in the range with a Workplan trailer
give the workplans, and each task's trailers, as the files stand at
TO, give its section:

```bash
from=v0.1.0; to=HEAD
git log --reverse --format='%(trailers:key=Workplan,valueonly)' $from..$to |
  while read -r plan; do
    [ -n "$plan" ] || continue
    for f in $(dirname "$plan")/[0-9][0-9][0-9][0-9]/TASK.md; do
      echo "$f"; git show "$to:$f" | git interpret-trailers --parse
    done
  done
```

## Configuration

`workplans/config.toml`; `wp init` writes it with every key, and
writes `workplans/dispatch.sh` for `route.dispatch`.
Environment variables override it, and API keys come from the
environment only.

| Key | Variable | Default |
|---|---|---|
| `parent` | `WORKPLAN_PARENT` | `master`; `init` writes the branch checked out |
| `remote` | `WORKPLAN_REMOTE` | `origin` |
| `llm.api_base` | `WORKPLAN_API_BASE` | `http://localhost:8000/v1` |
| `llm.api_key_env` | | `WORKPLAN_API_KEY` |
| `llm.params` | | `{}`, added to each request body |
| `route.dispatch` | `WORKPLAN_ROUTE_DISPATCH` | |
| `agent.name` | `WORKPLAN_AGENT` | `none` |
| `agent.model` | `WORKPLAN_AGENT_MODEL` | |
| `agent.setup` | `WORKPLAN_AGENT_SETUP` | |
| `agent.command` | `WORKPLAN_AGENT_COMMAND` | `[]` |
| `agent.attempts`, `agent.timeout` | | `3`, `1800` |
| `hooks.<name>` | `WORKPLAN_HOOK_<NAME>` | |

## Hooks

Each protocol command runs a hook before it and a hook after it, when
one is set: `pre-<command>` and `post-<command>`, the command's words
joined by `-`, such as `pre-merge` and `post-patch-accept`. A hook is a
shell command in the `[hooks]` table of `workplans/config.toml`, run
from the repository root. `WORKPLAN_HOOK_<NAME>` overrides one, the
name in upper case with `_` for `-`: `WORKPLAN_HOOK_POST_MERGE`. An
empty value is no hook.

```toml
[hooks]
pre-merge = "python -m unittest discover -s tests -q"     # on the workplan branch
pre-release = "python -m unittest discover -s tests -q"   # on the parent branch
post-merge = "notify-send \"merged $WP_WORKPLAN\""
post-patch-apply = "python -m unittest discover -s tests -q"  # the check, on each patch
post-patch-accept = "scripts/ticket-done.sh"
```

`post-patch-apply` is the check on a patch: it runs on the patched
tree, and when it fails the patch stays applied, in `testing`, for
`patch reject` (The loops).

The order is the pre hook, the command, the post hook; `merge` and
`release` first make every check they would refuse on, so a pre hook
that runs the tests does not run for a merge or a release that would
be refused. A pre hook that
exits non-zero stops the command, which changes nothing. A post hook
that exits non-zero makes the command fail after its change, which
stays. A hook's output is shown when it fails. `--show` and `--prompt`
run no hooks, and the commands that only read have none. A key in
`[hooks]` that names no protocol command fails the command.

| Variable | Holds |
|---|---|
| `WP_HOOK`, `WP_COMMAND` | the hook and its command: `post-merge`, `merge` |
| `WP_BRANCH` | the checked-out branch |
| `WP_WORKPLAN`, `WP_TASK` | the workplan and the task, where the command has one |
| `WP_COMMIT` | the commit the command made, in a post hook |
| `WP_TAG` | the tag, in `post-release` |

A pre hook's standard input is the command's arguments as JSON; a post
hook's is the command's result, as `--json` prints it.

The stages of a piece of work, and their hooks:

| Stage | Hook |
|---|---|
| a workplan is created | `post-new` |
| its tasks are written | `post-task-add`, `post-task-gen` |
| a patch is checked | `post-patch-apply` |
| a task is complete | `post-patch-accept` |
| a workplan is complete | `post-merge` |
| the work reaches the remote | `post-publish` |
| a release is made | `post-release` |

Hooks run code from the repository's config: a clone runs the hooks its
config.toml sets. Commits made by hand run no hooks; `route.dispatch`
runs after every commit, by hand or not (Routing).

## Agents

`task gen` and `patch gen` work in a worktree at the head of the
workplan branch, so the maintainer's own tree is never touched:

```bash
git worktree add --detach /tmp/wt $b
cp -r workplans /tmp/wt/                             # uncommitted edits are seen
( cd /tmp/wt && <agent.setup> )
git -C /tmp/wt add -A && base=$(git -C /tmp/wt write-tree)
( cd /tmp/wt && <the agent> )
x=":(exclude)workplans/*/*/output.patch"; y=":(exclude)workplans/*/*/COMMIT_MSG"
git -C /tmp/wt add -A -- . "$x" "$y"
git -C /tmp/wt diff --cached --binary $base -- . "$x" "$y" > $t/output.patch
cp /tmp/wt/$t/COMMIT_MSG $t/
git worktree remove --force /tmp/wt
```

- `task gen`: the new task directories the agent wrote under
  `workplans/<id>/` are copied back; existing tasks are left alone.
- `patch gen`: the worktree's diff from the base, output.patch and
  COMMIT_MSG left out, becomes output.patch; it can change files under
  `workplans/`, and the documents copied in are not part of it.

| `agent.name` | Runs |
|---|---|
| `none` | completions from `llm.api_base`; the plan files and the files they name go in the prompt; the reply holds the task files or a diff, retried with the error up to `agent.attempts` times |
| `claude-code` | `claude -p --allowedTools Read,Edit,Write,Glob,Grep,Bash`, prompt on stdin |
| `codex` | `codex exec --sandbox workspace-write <prompt>` |
| `command` | `agent.command`; a `{prompt}` argument is replaced by the prompt, else it goes on stdin |

`claude-code` and `codex` are presets of `command`; setting
`agent.command` replaces the preset's arguments. Agents with a shell
build the code and run its checks in the worktree. Containers, ports
and other host resources are shared with the host, so integration runs
stay with the maintainer.

A `command` agent receives `WORKPLAN_ACTION` (`task-gen` or
`patch-gen`) and `WORKPLAN_TARGET` (the workplan or task id) in its
environment, and for `patch-gen`, `WORKPLAN_COMMIT_MSG`: the path
to write the commit message to. When it writes none, COMMIT_MSG is the
task id and TASK.md's title.

### Examples

Claude Code, with the project's dependencies installed first:

```toml
[agent]
name = "claude-code"
setup = "uv sync"
```

Codex:

```toml
[agent]
name = "codex"
```

A model behind an OpenAI-compatible endpoint, with no agent:

```toml
[llm]
api_base = "https://api.anthropic.com/v1"     # or https://api.openai.com/v1
api_key_env = "ANTHROPIC_API_KEY"             # or OPENAI_API_KEY

[agent]
name = "none"
model = "<model name>"
```

A local model, through [marigold](https://marigold.run) or Ollama:

```toml
[llm]
api_base = "http://localhost:8000/v1"         # Ollama: http://localhost:11434/v1

[agent]
name = "none"
model = "<model name>"
```

## Routing

`wp route` reads a commit and prints the next step: `complete`,
`review`, `patch-gen`, `task-gen` or `none`, with its targets.
The rules take the first action in this table that has targets:

| Action | When | Targets |
|---|---|---|
| `complete` | a commit on the parent branch with a `Workplan:` trailer | the workplan |
| `review` | code changed in a commit whose subject is a task id | the task |
| `patch-gen` | TASK.md or BREAKDOWN.md changed | each task |
| `task-gen` | WORKPLAN.md changed | the workplan |
| `none` | anything else, such as a change to the protocol's files | -- |

A task's commit, which also carries its files and WORKPLAN.md, leads
to `review`; the commit that defines the tasks leads to `patch-gen`.
The rules read `git show --name-only --format='%s%n%(trailers:key=Workplan)' REV`.

```
$ wp route
patch-gen 2026-11-24-greeting/0000
```

`wp install` adds hooks that run `route --dispatch` in the background
after each commit. `--dispatch` runs `route.dispatch` with the action
and its targets. `wp init` writes a dispatch script,
`workplans/dispatch.sh`: for `task-gen` it runs `task gen`, for
`patch-gen` it runs `patch gen` for each target in parallel, and on
`review` it produces each stale patch again. The hooks and the script
call the command by its full name, `workplan`. Set
`route.dispatch = "workplans/dispatch.sh"` and run `wp install` for
full auto.
The hooks clear the variables git sets for hooks, such as
`GIT_INDEX_FILE`, so that the commands a dispatch script runs work in
their own worktrees.

## Serve

```bash
wp serve                     # http://127.0.0.1:8765/?token=...
```

`serve` starts a web server on 127.0.0.1 and prints its address, with
a token made at startup. The page runs the same operations as the
commands, so the whole flow can run from the browser, for instance
over a screen share while a team refines the tasks. A workplan is
editable while its definition branch is checked out; workplans on
other branches are shown read-only, read from their branches.

The header switches between three views.

Review is the default. It reads left to right in four columns:

- the rail: the Backlog, the workplans in progress, then the merged
  ones, newest first
- WORKPLAN.md: rendered, with Edit in place, Gen tasks, Copy prompt,
  Paste reply and Merge
- the task cards: number, state, title, effects and trailers, with the
  steps the state allows
- the diff column: the selected task's work

The diff column follows the task's state. Before a patch exists, it
holds Copy prompt, a box for the chat's reply, and Gen patch for the
agent. In development and testing, it shows the patch with Apply,
Accept, Reject and Drop. Once accepted, it shows the commit. A failed
step's message, such as a hook's output, stays at its top until the
task's next step. The rail and the diff column fold away.

Board shows a column for each state. A task card opens a panel with
TASK.md, BREAKDOWN.md, NOTES.md and the patch.

Backlog shows a card for each BACKLOG.md item, with a filter and
Start.

New workplan asks for a name and a goal. The page refreshes every five
seconds, so commits made in a terminal appear on their own.

The page and the commands share one API: every command but `init`,
`install` and `serve` has a route, given by its verb and noun.
`task list` is `GET /api/workplan/{id}/task`, `patch accept` is
`POST /api/task/{id}/{nnnn}/patch/accept`, and so on; registry.py
holds the rule.

Every request must name 127.0.0.1 or localhost as its host, and every
API request must carry the token, so another site open in the browser
can neither read nor change anything. Operations that change the
repository run one at a time. The server keeps no state of its own:
everything it shows comes from the files and git.

The page reads through a provider, named by `host` in its address:

```text
/?token=T                                  localhost: wp serve (the default)
/?host=github.com&repo=OWNER/NAME          a public repository on GitHub
/?host=github.com&repo=OWNER/NAME&branch=B with B as the parent branch
```

The GitHub provider reads a public repository from the browser, with
no token and no server: the workplans, the tasks in the states every
clone sees (PROTOCOL.md section 7), the documents, the diffs of
committed tasks and workplans, and the backlog. It is read-only, loads
once, and shows no goals, effects or trailers, which need a clone.
GitHub allows 60 API calls an hour from one address; files come from
raw.githubusercontent.com, which the limit does not count, and replies
named by a commit are kept for the browser session. A private
repository is read by cloning it and running `wp serve`.

## Templates

Documents, prompts and the squash commit message are rendered from
templates with `string.Template`: `$name` is replaced and nothing else
happens. To change one, copy it from `src/workplan/templates/<kind>/`
into `workplans/templates/<kind>/` and edit the copy; the rest keep the
package's version. The document templates are listed in PROTOCOL.md;
the prompts are the library's:

| Template | Values |
|---|---|
| prompts/task-gen.md | `$id`, `$next`, `$context`, `$task_template`, `$breakdown_template` |
| prompts/task-gen-none.md | as task-gen.md |
| prompts/patch-gen.md | `$id`, `$workplan`, `$context`, `$commit_msg` |
| prompts/patch-gen-none.md | as patch-gen.md |

Each gen prompt carries the files that describe the work. An agent
with tools is given their paths and reads them itself; an agent
without tools, or a chat through `--prompt`, is given their contents,
with the files outside `workplans/` that they name:

| Prompt | Carries |
|---|---|
| task gen | workplans/PRINCIPLES.md, WORKPLAN.md, and each task's TASK.md, BREAKDOWN.md and NOTES.md |
| patch gen | workplans/PRINCIPLES.md, WORKPLAN.md, and the task's TASK.md, BREAKDOWN.md and NOTES.md |

PRINCIPLES.md is where a project's goals, taste and constraints reach
the agent: every prompt that writes tasks or patches carries it.
WORKPLAN.md's intent, under its title, sets the stage for each of
them. A prompt's wording changes by overriding its template, as above.

## Development

```bash
python tests/parallel.py            # each module in its own process
python tests/parallel.py test_hooks # one module
```

workplans/config.toml sets this as the `pre-merge`, `pre-release` and
`post-patch-apply` hooks, so `wp merge` runs it on the workplan branch
before squashing, `wp release` on master before a release, and `wp
patch apply` on each patch.

The tests build temporary repositories, compare each command with its
by-hand git sequence, rehearse two clones sharing one origin, and
run the `none` agent against a local fake endpoint.

The version comes from git tags through setuptools-scm. A release is a
`vX.Y.Z` tag on master, on the commit that adds its changelog section:

```bash
wp release v0.4.0 --show         # the section it will write
wp release v0.4.0                # pre-release, CHANGELOG.md, commit, tag
wp publish                       # push master, then the tag
```

`.github/workflows/release.yaml` builds the package on every push to
master; on a `v*` tag it publishes the package to PyPI and creates the
GitHub release, with the tag's changelog section, from `wp changelog`,
as its notes. It runs in the `release` environment and needs the
repository secret `PYPI_API_TOKEN`.

## Removing workplan

```bash
rm .git/hooks/post-commit .git/hooks/post-merge   # if wp install wrote them
$EDITOR .gitignore                                # remove the two workplans/ lines
git rm -r workplans && git commit -m "remove workplans"
pipx uninstall workplan
```

The history keeps every workplan's squash commit and its Workplan
trailer.

## Licence

MIT. See [LICENSE](LICENSE).
