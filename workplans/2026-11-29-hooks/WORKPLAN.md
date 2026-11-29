# Workplan 2026-11-29-hooks: hooks

## Goal

Every protocol command runs a pre hook before it and a post hook after
it, named after the command: `pre-merge`, `post-patch-accept`. A hook
is a shell command in the `[hooks]` table of config.toml. With no hook
set, nothing runs. A pre hook that exits non-zero stops the command
before it changes anything; a post hook that exits non-zero makes the
command fail after its change, which stays. `test.command` becomes the
`pre-merge` and `pre-release` hooks.

## Context

- src/workplan/registry.py: `@registry.command(..., protocol=True)`
  declares a command; Registry.call(command, ctx, values) runs it for
  the CLI (run_cli) and for HTTP (serve.py)
- the protocol commands: init, new, edit, merge, publish, release,
  task add, task gen, task edit, task drop, patch add, patch gen,
  patch apply, patch accept, patch reject, patch drop
- `--show` (merge, release) and `--prompt` (task gen, patch gen)
  print and write nothing
- src/workplan/config.py: DEFAULTS, OVERRIDES of one environment
  variable per key; `test.command` and WORKPLAN_TEST_COMMAND
- src/workplan/ops.py: merge(..., test_command, on_test) runs the test
  command on the workplan branch, which must be checked out when one
  is set; release(..., test_command, on_test) runs it on the parent
  branch after its checks; run_tests(command, branch, stopped); both
  return "tested"
- src/workplan/commands.py: cmd_merge_workplan and cmd_release pass
  test.command and print "running test.command: <command>";
  render_merge and render_release print "test.command passed"
- src/workplan/templates/project/config.toml: `[test] command`
- workplans/config.toml: `[test] command = "python -m unittest
  discover -s tests -q"`
- tests/test_fixes.py and tests/test_release.py: the test command on
  merge and release, through WORKPLAN_TEST_COMMAND
- README.md: Commands (the merge and release rows), Configuration
  (the `test.command` row), Development; PROTOCOL.md: section 5 on
  the tests, section 12's `wp merge` and `wp release` blocks with
  `<the project's test command>`
- route.dispatch and agent.setup are unchanged

## Findings

- the only hook is `test.command`, run by merge and release; no
  other stage can run anything before or after it (0000)
- each command that runs `test.command` carries its own code for it,
  and its own output (0001)
- merge runs the tests on the checked-out branch, and needs the
  workplan's branch checked out only when a test command is set
  (0001)

## Decisions

1. Hook names are `pre-<command>` and `post-<command>`, the command's
   words joined by `-`: `pre-new`, `post-merge`, `pre-task-add`,
   `post-patch-accept`. Every protocol command has both. A key in
   `[hooks]` that is not one of these names fails the command, naming
   it.
2. `[hooks]` in workplans/config.toml holds each hook as a shell
   command, run from the repository root. `WORKPLAN_HOOK_<NAME>`
   overrides a hook, the name upper-case with `_` for `-`:
   WORKPLAN_HOOK_PRE_MERGE. An empty value is no hook.
3. The registry runs the hooks in Registry.call, for the CLI and HTTP
   alike: for a protocol command, the command's readiness check when
   it declares one, then the pre hook, then the command, then the
   post hook. A command run with `--show` or `--prompt` runs no
   hooks.
4. A command may declare `ready`, a function with the command's
   arguments that refuses as the command would and writes nothing,
   so its pre hook does not run for a command that would refuse.
   merge and release declare one.
5. A hook is given WP_HOOK, WP_COMMAND, WP_BRANCH, and WP_WORKPLAN,
   WP_TASK, WP_COMMIT and WP_TAG where the arguments (pre) or the
   result (post) hold them; its standard input is the arguments or
   the result as JSON.
6. A hook's output is captured. On the CLI, "running <hook>:
   <command>" goes to standard error before it runs. A pre hook that
   fails stops the command: "<hook> failed (exit N): <command>", the
   end of its output, and "nothing done". A post hook that fails
   fails the command with the same, and "<command> is done; nothing
   is undone".
7. `test.command`, WORKPLAN_TEST_COMMAND, run_tests and the "tested"
   results are removed, with no alias. This repository's config sets
   `pre-merge` and `pre-release` to its unittest command; the init
   template shows both, commented.
8. merge runs with the workplan's branch checked out, always, so
   pre-merge runs on that branch.
9. README.md gains a Hooks section: the names, the order, the
   variables, the failure rules, and a table from the stages to their
   hooks (a workplan created: post-new; a task completed:
   post-patch-accept; a workplan completed: post-merge). PROTOCOL.md
   section 12 says each protocol command runs its hooks in the
   `workplan` command, and its blocks no longer list the test command.
   Hooks run code from the repository's config, as test.command did;
   README.md says so.

## Tasks

0000  Hooks around the protocol commands
0001  test.command becomes the pre-merge and pre-release hooks

## Dropped
