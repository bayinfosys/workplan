# Changelog

## v0.8.3 (2026-12-28)

### Added

- The board page's description and preview (board preview, 2026-12-08-board-preview/0000)

### Fixed

- Stop at a rate limit, and report failed reads (board requests, 2026-12-28-board-requests/0000)
- Task titles from WORKPLAN.md (board requests, 2026-12-28-board-requests/0001)
- Keep raw files, and read only those that exist (board requests, 2026-12-28-board-requests/0002)
- The default branch without a call (board requests, 2026-12-28-board-requests/0003)
- Draw each reply as it arrives, and keep what was read (board requests, 2026-12-28-board-requests/0004)

### Changed

- REFERENCE.md: HEAD in the card snippet, and board previews (board preview, 2026-12-08-board-preview/0001)
- Server and page items in BACKLOG.md (feedback backlog, 2026-12-12-feedback-backlog/0000)
- Document model and Backlog edits in BACKLOG.md (feedback backlog, 2026-12-12-feedback-backlog/0001)

## v0.8.2 (2026-12-08)

### Added

- The card renderer (board card, 2026-12-08-board-card/0000)
- merge writes the card (board card, 2026-12-08-board-card/0001)

### Fixed

- The write lock is free when a reply is sent (serve lock, 2026-12-08-serve-lock/0000)

### Changed

- REFERENCE.md and README.md show the card (board card, 2026-12-08-board-card/0002)

## v0.8.1 (2026-12-08)

### Fixed

- Placeholder trailers are absent (launch, 2026-12-08-launch/0000)
- Quitting the pager is not a failure (launch, 2026-12-08-launch/0003)

### Changed

- README.md introduces; REFERENCE.md holds the reference (launch, 2026-12-08-launch/0001)
- The protocol's own version (launch, 2026-12-08-launch/0002)

## v0.8.0 (2026-12-06)

### Breaking

- off a workplan branch, a command that writes needs the workplan's id (simplify, 2026-12-05-simplify/0000)
- patch drop is removed; patch reject deletes the patch, applied or not (simplify, 2026-12-05-simplify/0001)
- route.classifier, route.model and route.timeout are removed; routing uses the rules (simplify, 2026-12-05-simplify/0002)

### Added

- A command that writes names its workplan (simplify, 2026-12-05-simplify/0000)
- patch reject takes in patch drop (simplify, 2026-12-05-simplify/0001)
- The GitHub provider (page providers, 2026-12-05-page-providers/0001)
- The repository in the header (page providers, 2026-12-05-page-providers/0002)

### Fixed

- Older history in the GitHub provider (page providers, 2026-12-05-page-providers/0003)

### Changed

- Routing by the rules alone (simplify, 2026-12-05-simplify/0002)
- The page's reply button, BACKLOG.md and CHANGELOG.md (simplify, 2026-12-05-simplify/0003)
- The provider interface and the local provider (page providers, 2026-12-05-page-providers/0000)
- Providers in the documents and the backlog (page providers, 2026-12-05-page-providers/0004)

## v0.7.1 (2026-12-05)

### Fixed

- Hook input from a file (fast tests, 2026-12-05-fast-tests/0002)

### Changed

- The version from _version.py (fast tests, 2026-12-05-fast-tests/0000)
- The server and the model client load on use (fast tests, 2026-12-05-fast-tests/0001)
- The parallel runner (fast tests, 2026-12-05-fast-tests/0003)

## v0.7.0 (2026-12-05)

### Breaking

- wp patch add and wp task add --reply are removed; wp patch gen --reply and wp task gen --reply take a chat's reply (reply format, 2026-12-05-reply-format/0001)

### Added

- The intent line in WORKPLAN.md (prompt context, 2026-12-04-prompt-context/0000)
- The prompts read the intent first (prompt context, 2026-12-04-prompt-context/0001)
- wp backlog list and wp backlog show (backlog commands, 2026-12-04-backlog-commands/0000)
- wp new --backlog (backlog commands, 2026-12-04-backlog-commands/0001)
- The Backlog page (backlog commands, 2026-12-04-backlog-commands/0002)
- Workplans in merge order (workplan order, 2026-12-05-workplan-order/0000)
- Effects and trailers on task rows (review page, 2026-12-05-review-page/0000)
- The diff of a commit and of a workplan (review page, 2026-12-05-review-page/0001)
- The Review view: header, rail and WORKPLAN.md (review page, 2026-12-05-review-page/0002)
- The task cards (review page, 2026-12-05-review-page/0003)
- The diff column (review page, 2026-12-05-review-page/0004)
- --reply on the gen commands (reply format, 2026-12-05-reply-format/0001)

### Changed

- What the prompts read (prompt context, 2026-12-04-prompt-context/0002)
- Intent in this project's PRINCIPLES.md (prompt context, 2026-12-04-prompt-context/0003)
- The chain from item to patch in README.md (backlog commands, 2026-12-04-backlog-commands/0003)
- BACKLOG.md after the backlog commands (backlog commands, 2026-12-04-backlog-commands/0004)
- The Review view in README.md (review page, 2026-12-05-review-page/0005)
- The reply module (reply format, 2026-12-05-reply-format/0000)
- The round trip in the documents (reply format, 2026-12-05-reply-format/0002)

## v0.6.0 (2026-12-04)

### Added

- patch add and patch gen give the next steps (the loops, 2026-12-03-loops/0000)
- wp status names the next step (the loops, 2026-12-03-loops/0001)
- wp status gives the branch against the remote (the loops, 2026-12-03-loops/0005)
- Accept names staged paths outside the patch (reject fix, 2026-12-04-reject-fix/0001)

### Fixed

- Refuse apply, reject and drop on a committed task (reject fix, 2026-12-04-reject-fix/0000)

### Changed

- Architecture and documentation items in BACKLOG.md (architecture backlog, 2026-11-29-architecture-backlog/0000)
- Command protocol item in BACKLOG.md (command protocol backlog, 2026-11-29-command-protocol-backlog/0000)
- Review page and Context curation in BACKLOG.md (review and context backlog, 2026-11-29-review-context-backlog/0000)
- Ref store, Context curation and Item scores in BACKLOG.md (context and scores backlog, 2026-11-29-context-scores-backlog/0000)
- Scores inform in PRINCIPLES.md (context and scores backlog, 2026-11-29-context-scores-backlog/0001)
- BACKLOG.md order and the workplan's commands in the READMEs (context and scores backlog, 2026-11-29-context-scores-backlog/0002)
- No order for backlog items (pages backlog, 2026-12-03-pages-backlog/0000)
- Review page and Backlog page in BACKLOG.md (pages backlog, 2026-12-03-pages-backlog/0001)
- Issue items in BACKLOG.md (pages backlog, 2026-12-03-pages-backlog/0002)
- Replies and NOTES.md in PROTOCOL.md (the loops, 2026-12-03-loops/0003)
- The loops in README.md (the loops, 2026-12-03-loops/0004)
- Hook tree check in BACKLOG.md (the loops, 2026-12-03-loops/0006)
- Unaccept in BACKLOG.md (reject fix, 2026-12-04-reject-fix/0002)

## v0.5.0 (2026-11-29)

### Breaking

- test.command and WORKPLAN_TEST_COMMAND are removed; set the pre-merge and pre-release hooks; merge runs with the workplan's branch checked out (hooks, 2026-11-29-hooks/0001)

### Added

- Hooks around the protocol commands (hooks, 2026-11-29-hooks/0000)
- test.command becomes the pre-merge and pre-release hooks (hooks, 2026-11-29-hooks/0001)

## v0.4.0 (2026-11-29)

### Added

- wp changelog --version and --all (release, 2026-11-28-release/0000)
- wp release, and wp publish pushes the tag (release, 2026-11-28-release/0001)

### Changed

- The release workflow, README.md and PROTOCOL.md (release, 2026-11-28-release/0002)

## v0.3.1 (2026-11-28)

### Changed

- GETTING_STARTED.md, and README.md as overview and reference (docs, 2026-11-27-docs/0000)
- A Code section in PRINCIPLES.md, for agents (docs, 2026-11-27-docs/0001)
- The Review page in the backlog (docs, 2026-11-27-docs/0002)
- PROTOCOL.md for SPEC.md, master as the parent branch, and wp throughout the documents (docs references, 2026-11-28-docs-references/0000)
- The current workplan in README.md's Commands (docs references, 2026-11-28-docs-references/0001)
- PRINCIPLES.md on the parent branch and publish (docs references, 2026-11-28-docs-references/0002)
- Links to the site and PyPI in pyproject.toml and README.md (docs references, 2026-11-28-docs-references/0003)
- The BACKLOG.md item format in PROTOCOL.md and the init template (docs references, 2026-11-28-docs-references/0004)
- BACKLOG.md in the item format, with the current candidates (docs references, 2026-11-28-docs-references/0005)

## v0.3.0 (2026-11-27)

### Breaking

- SPEC.md is removed; the protocol is in PROTOCOL.md (protocol, 2026-11-26-protocol/0004)
- the config key master is now parent, and WORKPLAN_MASTER is now WORKPLAN_PARENT (launch, 2026-11-27-launch/0000)

### Added

- TASK.md ends with a trailer block (change kinds, 2026-11-26-change-kinds/0001)
- The squash message carries breaking changes (change kinds, 2026-11-26-change-kinds/0002)
- wp changelog (change kinds, 2026-11-26-change-kinds/0003)
- wp publish (publish, 2026-11-27-publish/0000)

### Fixed

- The parent branch is the config key parent, written by init (launch, 2026-11-27-launch/0000)
- With no agent, the failure says how to go on (launch, 2026-11-27-launch/0001)

### Changed

- Read a task's trailer block with git (change kinds, 2026-11-26-change-kinds/0000)
- Trailer blocks for the tasks since v0.1.0 (change kinds, 2026-11-26-change-kinds/0004)
- README and PRINCIPLES.md on sequence and git; release and provenance in the backlog (sequence, 2026-11-26-sequence/0000)
- Mark the protocol commands in the registry (protocol, 2026-11-26-protocol/0000)
- PROTOCOL.md: files, formats, states and branches (protocol, 2026-11-26-protocol/0001)
- PROTOCOL.md: each protocol command as git commands (protocol, 2026-11-26-protocol/0002)
- README.md: protocol and supporting commands, and the library's features (protocol, 2026-11-26-protocol/0003)
- Remove SPEC.md (protocol, 2026-11-26-protocol/0004)
- README.md for a new user (launch, 2026-11-27-launch/0002)
- PROTOCOL.md: glossary, version and the parent branch (launch, 2026-11-27-launch/0003)

## v0.2.0 (2026-11-26)

### Breaking

- the commands are named verb-noun: plan is now add-workplan, define-tasks gen-task, produce-patch gen-patch, apply apply-patch, diff show-patch, accept accept-patch, reject reject-patch and merge merge-workplan; status is kept (command interface, 2026-11-24-command-interface/0001)
- the route actions and WORKPLAN_ACTION define-tasks and produce-patch are now gen-task and gen-patch, and the prompt templates are renamed to match (command interface, 2026-11-24-command-interface/0004)
- the commands are noun then verb, with the workplan's as top-level verbs: add-task is now task add, show-patch patch show, add-workplan new, merge-workplan merge, and so on for every command but init, install, serve, route and status (command groups, 2026-11-25-command-groups/0000)
- the route actions and WORKPLAN_ACTION gen-task and gen-patch are now task-gen and patch-gen, and the prompt templates are renamed to match (command groups, 2026-11-25-command-groups/0001)

### Added

- Read workplans held on other branches (serve, 2026-11-24-serve/0000)
- Write documents of the editable workplan, and merge with a given message (serve, 2026-11-24-serve/0001)
- Serve the operations over HTTP on 127.0.0.1 (serve, 2026-11-24-serve/0002)
- The board page (serve, 2026-11-24-serve/0003)
- add-task: a task from its templates (command interface, 2026-11-24-command-interface/0005)
- Manual mode: prompts and pasted replies (command interface, 2026-11-24-command-interface/0006)
- drop-task and drop-patch (command interface, 2026-11-24-command-interface/0007)
- Delete the local definition branch in merge-workplan (follow-ups, 2026-11-25-follow-ups/0001)
- init writes BACKLOG.md and dispatch.sh (follow-ups, 2026-11-25-follow-ups/0003)
- show-patch heads the diff with the task, its commit and its dependencies (review patch, 2026-11-25-review-patch/0000)
- A patch is the diff from the worktree as the agent receives it (workplan patches, 2026-11-25-workplan-patches/0000)
- Commands commit the documents they change (command commits, 2026-11-25-command-commits/0000)
- new takes a whole WORKPLAN.md with --reply (intake, 2026-11-26-intake/0000)
- merge runs test.command before squashing (test command, 2026-11-26-test-command/0000)
- merge says it is running test.command (merge progress, 2026-11-26-merge-progress/0000)

### Fixed

- Clear git's hook variables before running workplan (follow-ups, 2026-11-25-follow-ups/0000)
- Write editor drafts in the temporary directory (follow-ups, 2026-11-25-follow-ups/0002)
- Fences in a reply open and close at the start of a line (reply fences, 2026-11-25-reply-fences/0000)
- Task lines follow one another in WORKPLAN.md (task lines, 2026-11-25-task-lines/0000)
- patch add refuses a reply whose commit line names another task (reply task, 2026-11-26-reply-task/0000)
- patch accept refuses a task WORKPLAN.md does not list (intake, 2026-11-26-intake/0001)

### Changed

- The command registry (command interface, 2026-11-24-command-interface/0000)
- The commands, named verb-noun, on the CLI (command interface, 2026-11-24-command-interface/0001)
- The API from the registry (command interface, 2026-11-24-command-interface/0002)
- The page through api.js (command interface, 2026-11-24-command-interface/0003)
- Route actions and agent actions named for the commands (command interface, 2026-11-24-command-interface/0004)
- Describe BACKLOG.md in SPEC.md, and the task commit as optional (follow-ups, 2026-11-25-follow-ups/0004)
- Record the departures of 2026-11-24-command-interface in NOTES.md (follow-ups, 2026-11-25-follow-ups/0005)
- The CLI takes the new names (command groups, 2026-11-25-command-groups/0000)
- Route actions named task-gen and patch-gen (command groups, 2026-11-25-command-groups/0001)
- README.md in the new names (command groups, 2026-11-25-command-groups/0002)
- SPEC.md and PRINCIPLES.md in the new names (command groups, 2026-11-25-command-groups/0003)
- The last old names in comments, and the commands that commit in README.md (old names, 2026-11-26-old-names/0000)
- PRINCIPLES.md, SPEC.md and README.md on the tests; the backlog item (test command, 2026-11-26-test-command/0001)

## v0.1.0 (2026-11-23)

First release, extracted from marigold's tasks/ process (task.py at
89cb0be).

- `workplans/` directory, `workplan` command with `wp` as a short name,
  `WORKPLAN_` variables
- the flow: `init`, `plan`, `define-tasks`, `produce-patch`, `apply`,
  `diff`, `accept`, `reject`, `merge`; the commands commit what they
  complete, so no step needs `git add`
- `plan` opens the editor git uses, on WORKPLAN.md rendered from its
  template; `-m` writes the goal and skips it
- `define-tasks` and `produce-patch` run an agent (`none`, `command`,
  `claude-code`, `codex`) in a worktree owned by workplan
- `accept` commits the patch with the task's directory and WORKPLAN.md,
  and refuses on master
- `merge` renders the message from the SQUASH_COMMIT_MSG template and
  opens the editor; it requires the branch to contain master and
  restores the tree on failure
- workplan branches are `workplan/<id>/definition`
- `status` with layout problems and `--json`; the `dropped` state
- `route` with the rules or an OpenAI-compatible classifier; action
  names match the commands; `install` writes hooks into .git/hooks
- SPEC.md with a "By hand" block for each step
