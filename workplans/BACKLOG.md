# Backlog

Each `## ` heading is an item: a candidate workplan, named by its
heading as a slug. Under it, the first paragraph is the goal, `- `
lines are the tasks in view, and an optional trailer block, such as
`Depends: <item>`, ends it. The order of the items carries no meaning.

## Release

A release is one command: the changelog, its commit and its tag, in
order.

- `wp release VERSION`: the changelog from the latest tag to HEAD,
  headed VERSION, prepended to CHANGELOG.md; committed as "release
  VERSION"; that commit tagged VERSION; refuses unless on the parent
  branch with a clean tree and VERSION unused
- pushing the tag stays with the maintainer
- `wp changelog --all`: a section per tag, newest first
- the release workflow writes the GitHub release notes with
  `wp changelog`
- README.md's sequence paragraph names release; PROTOCOL.md gives its
  by-hand block

## Provenance

The squash message records who did what, collected from git.

- Co-authored-by from the task commits' authors
- Suggested-by from the author of the `<id> workplan` commit
- Reported-by from the author of the commit that added the backlog
  item, once items are linked to workplans
- the agent and model named on each task commit; COMMIT_MSG takes
  trailers after its first line
- Signed-off-by left to the maintainer: it certifies the DCO

## Item commands

An item on the backlog becomes a workplan, as a workplan becomes tasks
and a task becomes a patch; the commands read items and start a
workplan from one.

- `wp item list` and `wp item show NAME` over the `## ` headings of
  BACKLOG.md, with `--json` for the board and the site
- `wp new --item NAME` fills WORKPLAN.md from the item, names the
  workplan after it, and removes the item from BACKLOG.md in the
  workplan's first commit; it combines with `-m`, `--reply` and
  `--gen`
- items are added, edited and removed by hand: one edit to BACKLOG.md
  and one commit each
- a Backlog column on the board: a card per item, opening its text,
  with Start
- README.md and PROTOCOL.md describe the chain from item to patch

## Gen workplan

The agent writes WORKPLAN.md, as `task gen` writes the tasks: goal,
context, findings and decisions, from the goal or the item and the
current state of the project.

- `wp new NAME --gen`: a fourth source for WORKPLAN.md beside the
  editor, `-m` and `--reply`; `--prompt` prints the prompt for a chat
- with `--item NAME`, the item is the starting point, and it leaves
  BACKLOG.md in the workplan's first commit
- its route
- a Start with the agent button beside Start in the Backlog column

Depends: gen-prompts

## Gen prompts

The agent works at three scopes, and each needs its own prompt,
context and permissions.

- `new --gen`: the whole project (README.md, PROTOCOL.md,
  PRINCIPLES.md, the item, recent history, past workplans, the code);
  explores and writes WORKPLAN.md; read-only
- `task gen`: WORKPLAN.md and the files it names; writes task files;
  read-only
- `patch gen`: one task and its files; edits, builds, runs the tests
  and repeats; write and shell
- the context each prompt is built from, gathered in steps a reader
  can follow
- the claude-code and codex presets get read-only permissions for
  `new --gen` and `task gen`, and write and shell for `patch gen`

## Prompt log

Each agent run, by agent or by `--prompt`, writes its rendered prompt,
its context and the agent's reply to workplans/logs/, for debugging.

- one file per run: `<time>-<action>-<target>.md`
- `logs` joins `templates` as a name no workplan may take: a list of
  reserved names in plans.py
- whether the logs are ignored by git

## Review page

The page reads left to right, in the order work is created: the
workplan, its tasks, a task's patch.

- WORKPLAN.md on the left, rendered, edited in place
- the tasks as cards beside it, two per screen, scrolling: title,
  state, effects, trailers; uncommitted changes marked
- a card opens its patch on the right: the diff, the files changed,
  and Accept, Reject and Drop beside it
- the board becomes a secondary view, or goes

## Workplan order

Workplans are listed in the order they reached the parent branch. Its
history holds that order, one squash commit per workplan with its
Workplan trailer; the date in an id does not, as several workplans can
share a date.

- `wp list` and the page list workplans in that order

## Self-hosted loop

An AI-assisted code loop with no hosted model: workplan's agents
against marigold, a self-hosted model layer.

- the internal agent: a tool loop over chat completions, with read,
  list, grep, edit and an allowlisted command, every path confined to
  the worktree
- the none agent and the internal agent against marigold and a
  hosted endpoint
- the claude-code and codex presets on a real repository
- what each needs, recorded in README.md

## Examples

A demo repository and a script run one workplan from `wp new` to
`wp publish` with a scripted agent, against a local bare remote.

- the script and its repository under examples/
- the test suite runs the script

## Animation

A recording of the examples run, for README.md and the site.

- the run recorded with VHS from a tape file beside the script
- the recording linked from README.md

Depends: examples

## Hosted board

The board is published from the repository, and work on it goes back
through pull requests.

- a GitHub Action builds the board from `wp status --json` and
  publishes it to Pages
- writes from the hosted board go through pull requests to
  `workplan/<id>/task/<nnnn>`, with a fine-grained token, then OAuth
  through a token-exchange proxy
- the agent in GitHub Actions: a read-only job returns its result as
  an artefact, and a separate job opens the pull request

## Unwind

Step back through a workplan's task commits to the last that passes
test.command, and send the failure to the task after it.

- test each task commit, newest first, in a worktree; reset to the
  last that passes, with --keep
- the failure goes into the next task's NOTES.md; its patch is
  dropped, so `patch gen` writes it again with the notes in its
  prompt; the later tasks are accepted again from their saved patches
- refuse when document commits follow the last passing commit
- the route sends a NOTES.md change to patch-gen, for full auto
- the by-hand steps in PROTOCOL.md; a how-to with a demo workplan of
  eight tasks and a regression in the fifth

## Current workplan

Off a workplan branch, a command that writes acts on a workplan named
by id, and never on a guess.

- commands that write need an explicit id off a workplan branch
- commands that read keep the fallback to the newest dated workplan
- README.md's Commands says so

## Program name

The help names the command as it was run.

- `--help` and the usage line print `wp` or `workplan`, as typed
