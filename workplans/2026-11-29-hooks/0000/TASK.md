# Hooks around the protocol commands

The registry runs `pre-<command>` before each protocol command and
`post-<command>` after it, from the `[hooks]` table of config.toml or
WORKPLAN_HOOK_<NAME>, for the CLI and HTTP alike.

Effects:

- src/workplan/registry.py:
  - Command and `@registry.command` take `ready`, a function with the
    command's arguments that refuses as the command would and writes
    nothing
  - Registry.hooks, set by commands.py, runs a hook: (ctx, name,
    command, arguments, result or None)
  - Registry.call, for a protocol command: `ready` when declared, the
    pre hook, the command, the post hook; with `show` or `prompt`
    true, or with no hook runner, the command alone
  - Registry.hook_names(): pre- and post- for each protocol command,
    its words joined by `-`
- src/workplan/hooks.py:
  - check(names, hooks) fails on a key that is not a hook name,
    naming it
  - run(name, command, shell, args, result, on_run) runs the shell
    command from the repository root, with the arguments (pre) or the
    result (post) as JSON on standard input, and its output captured
  - the environment: WP_HOOK, WP_COMMAND, WP_BRANCH (when HEAD
    exists), WP_WORKPLAN and WP_TASK from the result or the
    arguments, WP_COMMIT from the result's commit or a result that
    starts with a commit, WP_TAG from the result
  - a failing pre hook: "<hook> failed (exit N): <command>", the end
    of its output, "nothing done"; a failing post hook: the same, and
    "<command> is done; nothing is undone"
- src/workplan/commands.py: run_hook checks the table, runs the hook
  when set, and on the CLI prints "running <hook>: <command>" to
  standard error first
- src/workplan/config.py: DEFAULTS has `hooks = {}`; each
  WORKPLAN_HOOK_<NAME> sets hooks.<name>, lower-case with `-` for
  `_`; an empty value is no hook
- src/workplan/templates/project/config.toml: a commented `[hooks]`
  table
- tests/test_hooks.py: no hook; the post hook's variables and input;
  the pre hook's input; a failing pre hook changes nothing; a failing
  post hook keeps the change; the config table and its override;
  post-patch-accept's task and commit; an unknown name; `--prompt`
  and reads run no hooks
- tests/test_registry.py: the order, `ready` refusing before the pre
  hook, and `show` and a read-only command running no hooks
- README.md: a Hooks section (names, table, override, order, failure
  rules, variables, input, the stages and their hooks, hooks run the
  repository's code, commits by hand run none); the hooks row in
  Configuration
- PROTOCOL.md section 12: the `workplan` command runs a configured
  hook before and after each protocol command

Depends: none
Change: feat
Audience: users
