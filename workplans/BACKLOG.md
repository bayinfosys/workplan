# Backlog

Each `## ` heading is an item: a candidate workplan, named by its
heading as a slug. Under it, the first paragraph is the goal, `- `
lines are the tasks in view, and an optional trailer block, such as
`Depends: <item>`, ends it.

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
- a Backlog page: a card per item, in file order, with its title,
  goal and task count, expanding to its tasks; Depends names link to
  their cards; a text filter; Start
- the cards are read-only; editing items from the page is later work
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
- a Start with the agent button beside Start on the Backlog page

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
- the claude-code and codex presets get read-only permissions for
  `new --gen` and `task gen`, and write and shell for `patch gen`

Depends: context-build

## Prompt log

Each agent run, by agent or by `--prompt`, writes its rendered prompt,
its context and the agent's reply to workplans/logs/, for debugging.

- one file per run: `<time>-<action>-<target>.md`
- `logs` joins `templates` as a name no workplan may take: a list of
  reserved names in plans.py
- whether the logs are ignored by git

## Review page

The page reads left to right, in the order work is created: the
project's workplans, a workplan, its tasks, a task's diff.

- the header chooses the view: Review, the default; Board, the
  current page, unchanged; Backlog
- a left rail: a link to the Backlog view with the item count, the
  current workplans, and the merged workplans in merge order, newest
  first
- WORKPLAN.md beside it, rendered, edited in place
- the tasks as cards beside it, two per screen, scrolling: title,
  state, effects, trailers, and the steps the state allows;
  uncommitted changes marked; no Reject once the task is complete
- a card opens its diff column on the right: before a patch exists,
  Copy prompt, then Paste reply, for work with a chat in the browser;
  the patch with Apply, Accept, Reject and Drop in development and
  testing; the post-patch-apply hook's output when it fails; the
  task's commit once accepted
- a patch is not edited in the page: it is rejected, the task's
  documents are edited, and the patch is produced again
- a merged workplan shows its tasks as they stood at the merge, and
  the diff of its squash commit, found by its Workplan trailer
- `wp show ID --diff` prints a workplan's diff, for the page and the
  CLI
- the rail and the diff column collapse and expand

Depends: workplan-order, item-commands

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
the pre-merge hook, and send the failure to the task after it.

- test each task commit, newest first, in a worktree; reset to the
  last that passes, with --keep
- the failure goes into the next task's NOTES.md; its patch is
  dropped, so `patch gen` writes it again with the notes in its
  prompt; the later tasks are accepted again from their saved patches
- refuse when document commits follow the last passing commit
- the route sends a NOTES.md change to patch-gen, for full auto
- the by-hand steps in PROTOCOL.md; a how-to with a demo workplan of
  eight tasks and a regression in the fifth

## Unaccept

A task commit that is still only local can be taken back, so a patch
accepted by mistake returns to `testing` with no revert.

- `wp patch unaccept NNNN`: allowed only when HEAD is that task's
  commit and the commit is not on the remote; a soft reset to HEAD~1
  leaves the patch applied, in `testing`
- refused once the commit is pushed: pushed history is not rewritten,
  and the change goes back out as a new task
- PROTOCOL.md gives its git steps

## Current workplan

Off a workplan branch, a command that writes acts on a workplan named
by id, and never on a guess.

- commands that write need an explicit id off a workplan branch
- commands that read keep the fallback to the newest dated workplan
- README.md's Commands says so

## Program name

The help names the command as it was run.

- `--help` and the usage line print `wp` or `workplan`, as typed

## Command protocol

Every command is declared once, as a function and a response type,
and protocol commands also as a check; the registry runs and checks
them, and the contract tests come from one loop over the registry.

- a `<Command>Response` dataclass per command, `MergeResponse`,
  `PatchAcceptResponse`, on a base `Response` with the shared fields
  workplan, task, commit, tag and next; the response type is the
  function's return annotation, and a protocol command without one
  is refused when it is declared
- each protocol command declares `check`: it reads, refuses as the
  command would, and returns a plan, a dataclass; the action takes
  the plan and returns the response; ready_to_merge, merge_check,
  release_log and release_check become checks, run once
- Registry.call runs the check, the pre hook, the action and the post
  hook, and fails when the result is not the declared type or a field
  does not match its annotation
- `--show` on any protocol command prints the plan and writes nothing
- a JSON Schema generator from the annotations; `wp schema [COMMAND]`
  prints a response's schema; hooks read the shared fields
- the contract tests, a subtest per command: a response dataclass, a
  schema, a check for protocol commands, a PROTOCOL.md section, a
  place in the reference; and a table of one minimal call per command
  whose responses match their schemas
- the standard library only: no dependency is added; mypy or pyright
  checks the types in CI
- tasks by area: the registry machinery, the workplan commands, the
  task commands, the patch commands, release and changelog, the
  documents

## Ops modules

The operations live one module per noun, as the commands do, and the
parsing of documents is apart from the repository.

- src/workplan/ops/: workplan.py, task.py, patch.py, and release.py
  with the changelog
- documents.py: sections, trailers, titles and task lines, as pure
  functions of text, with tests that need no repository
- plans.py keeps the repository queries

Depends: command-protocol

## Routing in the package

Routing runs after each protocol command, in the package, with no git
hooks.

- after the post hook, the registry decides the next step from HEAD
  and runs route.dispatch with it, in the background
- `wp install`, the git hooks it writes and their text are removed;
  nothing writes under .git
- a commit made by hand is routed with `wp route --dispatch`
- README.md's Routing and PROTOCOL.md change with it

## Hook tree check

A hook that changes the tree fails, so a check must reproduce the
committed files.

- the library reads `git status --porcelain --untracked-files=all`
  before and after each hook; a difference fails the hook, naming the
  paths, and the changes stay
- open: a project that builds files after `patch apply` and commits
  them with `accept` fails this; either the built files go in the
  patch or are ignored, or the rule is dropped

## Fast tests

The suite runs in a fraction of its time.

- the test modules run in parallel
- most tests call the CLI in-process; a few end-to-end tests keep a
  subprocess
- the documents.py tests need no repository

Depends: ops-modules

## Documents for people and agents

Each document has one purpose, and an agent reads the command
reference as data.

- README.md: what workplan is, install, a short example, links
- GETTING_STARTED.md: the first run, as now
- REFERENCE.md: the commands, their arguments and responses, the
  configuration and the hooks, generated from the registry; a test
  fails when it drifts
- docs/: how-to pages: an agent (Claude Code, Codex, a chat), hook
  recipes (tickets, notifications, CI), a self-hosted loop with
  marigold
- AGENTS.md at the root, for agents working in a repository planned
  with workplan, and its counterpart written by init
- `wp help --json`: the commands, their arguments and their response
  schemas
- PROTOCOL.md stays the specification

Depends: command-protocol

## Names

The code says parent where it means the parent branch, and `wp` where
it names the command.

- ops and the command context take parent in place of master
- messages and next steps name `wp` commands

## Ref store

A store of named entries in git refs, on no branch: a ref prefix is a
store, a ref is a key, and a commit holding a tree of files is the
value, with its subject and trailers as metadata.

- put, get by name or by commit hash, list with each entry's subject
  and trailers read from the commits alone, and delete
- compare-and-swap through update-ref's old value; several refs in
  one transaction with `update-ref --stdin`
- an entry's history by parent links when asked; with none, a put
  replaces the entry
- fetch and push by explicit refspec, with nothing written to
  .git/config; publish pushes the stores in a push of its own after
  the branch, without `--atomic` where the host lacks it
- an orphan branch per store as the fallback for a host that refuses
  custom refs
- the first task verifies pushes to refs/workplan/ on GitHub, on
  GitLab with a commit-message push rule, and on Codeberg; Azure
  DevOps and Bitbucket Cloud when accounts exist
- one trailers atom per `for-each-ref` format: git 2.43 returns the
  same values for several

## Context curation

Problems observed in the project are recorded as contexts, each with
its evidence; items and workplans name the contexts they answer, and
`wp context get` assembles them for people in discussion and for the
agent.

- a context is a problem, kept apart from items, which are solutions:
  an item names one or more contexts, and a context can support
  several items
- a manifest in the tree at workplans/contexts/<name>.md: the problem
  statement, its source, its references and its trailers
- files git handles well, such as text, logs of moderate size and
  small images, as a commit under refs/workplan/contexts/<name> in the
  ref store
- data lakes, databases and large logs outside git, as a URI, the
  query that reproduces the figure, and a digest of the result
- evidence pinned by commit hash; a context named without a hash
  means its latest version
- `wp context get NAME...` fetches the named refs and prints the
  contexts; `wp context fetch [NAME]`
- `wp context add --reply FILE` takes a context from any source: a
  chat, a script or a data-collection tool
- a report of each context's cost and place: the compressed size of
  its objects, and the host file limits (GitHub warns above 50 MB and
  refuses above 100 MB); it refuses nothing
- no personal data in the tree or the refs, only aggregates and
  references; deleting a ref does not purge a host's copies
- retiring a context, marked in its manifest, apart from deleting its
  ref
- refinement prompts that read contexts and propose items, new or
  rescored, as replies for the maintainer to accept; `wp discuss` and
  a Discuss panel on the page over the same prompts

Depends: ref-store, item-commands, gen-prompts

## Item scores

Each item shows a score from the contexts it names, and the item list
shows items in score order with the appetite drawn as a line; scores
inform the maintainer's choice of work and refuse nothing.

- `Impact` on a context, written by the maintainer: the reach and
  severity of the problem
- problem confidence, computed from the kinds and number of a
  context's references, weighted by the date of the newest
- evidence kinds: an idea from review or chat; friction observed in
  own use; repeated friction; an external report; external use
- `Clarity` on an item, written by the maintainer: how clear the
  solution is
- the score is impact times problem confidence, with clarity shown
  beside it
- the appetite, a threshold in config.toml, drawn as a line by
  `wp item list`, the board and the site

Depends: context-curation, item-commands

## Issue protocol

PROTOCOL.md defines issues: reports of problems, kept in the tree with
their evidence and open until a resolution is written beside them.

- the layout: workplans/issues/<id>/, holding ISSUE.md, RESOLVED.md
  and evidence; `issues` a reserved name beside `templates`
- ISSUE.md: Reported, Reporter (a git URL and a commit) and Version
  lines, then Observed, Expected, Reproduce and Notes; its template;
  it is not edited once reported
- RESOLVED.md: Resolution (completed, declined or duplicate, naming
  the other issue), Workplan, and a short text; a deferred issue stays
  open; a reopened issue is a new issue naming the old
- states from the files and git: open; taken, named by WORKPLAN.md on
  an unmerged workplan branch; resolved, a RESOLVED.md exists
- references are paths from the repository root: bare, in backticks,
  or a Markdown link whose target starts with `/`; relative links are
  not followed
- the reply format: `===== <path> =====` blocks; `--reply` is a
  format, read by a command that takes a reply and written by a
  command that prints one
- the protocol version is stated apart from the package version

## Reply format

One module reads and writes the reply format, and every command that
takes or prints a reply uses it.

- src/workplan/reply.py: FILE_HEADER, the block writer in
  `agent.context()` and `commands.read_reply`
- round-trip tests: files written as a reply and parsed back are the
  same files
- `patch add NNNN --reply [FILE]` in place of the FILE argument
- reuse, modularity and testability recorded in the workplan's
  Decisions

Depends: issue-protocol

## Issue commands

The `wp issue` commands report, list, show and resolve issues.

- `issue add NAME`: ISSUE.md from its template, in the editor; commit
- `issue add --reply [FILE]`: ISSUE.md and evidence from a reply;
  refuses paths outside the issue's directory and existing ids; commit
- `issue list [--state open|taken|resolved]`, with `--json`: id,
  title, state, resolution, and the workplans that name each issue
- `issue show ID [--reply]`: the issue, its evidence and its
  resolution; `--reply` prints them as a reply
- `issue resolve ID KIND [-m TEXT]`: writes RESOLVED.md, with Workplan
  set to the checked-out workplan if there is one; commit
- open: evidence that arrives after the report, added to the issue by
  `issue add ID --reply` with ISSUE.md untouched, or reported as a new
  issue

Depends: issue-protocol, reply-format

## Context build

`wp context build ID` gathers the documents a workplan or a task
references, for an agent or a chat.

- a workplan id gives WORKPLAN.md and its references; a task id adds
  TASK.md, BREAKDOWN.md, NOTES.md and theirs
- references read from the root, a leading `/` stripped, no `../`;
  links into workplans/issues/ followed; a link to an issue's
  directory brings ISSUE.md and its evidence
- by default one path per line with the document that names it; with
  `--reply`, the contents in the reply format, binary and oversized
  files listed as left out
- `task gen` and `patch gen` build their context through it
- GETTING_STARTED.md: the round trip with a chat, `context build
  --reply` out and `--reply` back

Depends: issue-protocol, reply-format

## Issues page

The page shows the issues as the Backlog page shows the items.

- an Issues view in the page's header
- a card per issue: title, state, resolution, and the workplans that
  name it; it opens ISSUE.md and lists the evidence
- a filter by state and a text filter
- the cards are read-only, as the Backlog page's are

Depends: issue-commands, item-commands
