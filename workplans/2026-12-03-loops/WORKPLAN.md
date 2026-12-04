# Workplan 2026-12-03-loops: the loops

## Goal

A person working with a chat can follow the protocol from the
commands' output alone: each command that changes something says what
changed and what is next, `wp status` names the next step and where
the branch stands against the remote, the project's check runs on
each patch before it is accepted, a failed check goes into NOTES.md
for the next attempt, and the reply formats are specified. README.md
gives the three nested loops, workplan, task and patch, as one block
of commands.

## Context

- src/workplan/commands.py: render_gen_patch (patch add, patch gen),
  task_table and render_workplan (status), render_merge and
  render_release, which print `next:` lines from the result's `next`
- src/workplan/agent.py: add_patch, gen_patch, keep_patch;
  parse_files and parse_patch, the two reply formats; FILE_HEADER;
  TASK_FILES, which gives `patch gen` TASK.md, BREAKDOWN.md and
  NOTES.md
- src/workplan/templates/prompts/task-gen-none.md and
  patch-gen-none.md: the reply formats as the prompts state them
- src/workplan/ops.py: status, task_status, ref_status; publish,
  which pushes the parent branch with no upstream set
- src/workplan/plans.py: state, the states in PROTOCOL.md section 7;
  current_workplan
- src/workplan/hooks.py and src/workplan/registry.py: hooks run in
  Registry.call; a pre hook that fails stops the command, a post hook
  that fails fails the command after its change
- src/workplan/templates/project/config.toml and workplans/config.toml:
  the `[hooks]` table; `remote`
- PROTOCOL.md: section 3 (documents), section 5 (steps), section 6
  (the patch loop), section 12 (`wp task add`, `wp patch add`)
- README.md: Manual mode with a chat, Hooks; GETTING_STARTED.md: With
  an agent
- tests/

## Findings

- `patch add` prints the patch path, its base and COMMIT_MSG; a
  reader takes it to have applied the patch, and runs the project
  against an unchanged tree (0000)
- `patch apply` and `patch reject` let a patch be tried before it is
  committed; no output points to them, and a chat-driven loop accepts
  first and tests after (0000, 0004)
- `wp status` prints nothing for a workplan with no tasks, and never
  names the next command (0001)
- no upstream is set on a workplan branch, so `git status` says
  nothing of the remote; the branch's place against it is seen only
  with git by hand (0005)
- PROTOCOL.md defines NOTES.md as review questions and their answers;
  the output of a failed check has no stated place, though `patch gen`
  already reads NOTES.md (0003, 0004)
- the task reply format (`===== <path> =====` headers) and the patch
  reply format (a commit message line and a diff) are stated in the
  prompt templates and in error messages, and not in PROTOCOL.md
  (0003)
- GETTING_STARTED.md gives `wp patch reject 0000` after `patch show`;
  reject takes out an applied patch, and show does not apply one
  (0004)
- README.md's Manual mode with a chat lists four commands; the loop
  used in practice, from `wp new` to `wp publish` with the check in
  the task loop, is in no document (0004)
- a check that writes files, such as `make data && make test`, is
  used by a project that builds files after `patch apply` and commits
  them with `accept`; a rule that a hook must leave the tree unchanged
  would fail it (0002, dropped; 0006)

## Decisions

1. A command that changes something returns `next`, the commands for
   the steps that follow, as merge and release do; the CLI prints
   them under `next:`. `patch add` and `patch gen` say the tree is
   unchanged, and give `wp patch show NNNN`, `wp patch apply NNNN`
   and `wp patch accept NNNN`.
2. `wp status` always prints the workplan id and its branch. With no
   tasks it says so, and gives `wp task gen` and `wp task add`. It
   gives one `next:` line: the command for the first task, in
   WORKPLAN.md order, whose state has a step: refinement, `wp patch
   gen NNNN`; development, `wp patch apply NNNN`; testing, `wp patch
   accept NNNN` or `wp patch reject NNNN`; stale, `wp patch drop NNNN`
   then `wp patch gen NNNN`. With every task complete, `wp merge`.
   `--json` carries `next` on the workplan.
3. `wp status` gives the branch's place against the remote from
   `refs/remotes/<remote>/<branch>`, read directly: "not on origin",
   "up to date with origin", or "origin: 2 ahead, 1 behind". It does
   not fetch; fetching is one git command and stays by hand.
4. The check on a patch is the `post-patch-apply` hook: it runs on
   the patched tree, and a failure leaves the patch applied, in
   `testing`, for `patch reject`. No code changes for this; README.md
   and this repository's config.toml set it.
5. PROTOCOL.md section 3 gains Replies: the task reply and the patch
   reply, each with an example; the task reply example holds two
   tasks. Section 12's `wp task add` and `wp patch add` refer to it.
   A test parses both examples with parse_files and parse_patch.
   NOTES.md also holds the output of a failed check, written by hand
   after `patch reject`, for `patch gen`'s next attempt.
6. README.md's Manual mode with a chat becomes The loops: one block of
   commands, workplan, then task, then patch, with a comment on each
   line, `wp status` at the start of each round, the check as `wp
   patch apply` before `wp patch accept`, the round after a failed
   check (reject, NOTES.md, gen, apply), and `wp task edit` before
   `wp patch gen` as the way to change a task's scope. PROTOCOL.md
   sections 5 and 6 keep the steps in prose.
7. Whether a hook may change the tree is out of this workplan: 0002
   is dropped, and the rule goes to BACKLOG.md as Hook tree check,
   with the conflict stated.

## Tasks

0000  patch add and patch gen give the next steps
0001  wp status names the next step
0003  Replies and NOTES.md in PROTOCOL.md
0004  The loops in README.md
0005  wp status gives the branch against the remote
0006  Hook tree check in BACKLOG.md

## Dropped

0002  A hook that changes the tree fails
