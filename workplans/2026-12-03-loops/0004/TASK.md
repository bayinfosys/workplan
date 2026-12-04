# The loops in README.md

README.md gives the workplan, task and patch loops as one block of
commands, with the check before accept and the way round after a
failed check.

Effects:

- README.md's Manual mode with a chat becomes The loops: one block
  from `wp new` to `wp publish`, a comment on each line, with `wp
  status` at the start of each round, and the task loop `wp patch gen
  NNNN --prompt`, `wp patch add`, `wp patch show`, `wp patch apply`
  (the check runs as `post-patch-apply`), `wp patch accept`
- after a failed check: `wp patch reject NNNN`, `wp task edit NNNN
  --doc NOTES.md` with the output, `wp patch gen NNNN`, `wp patch
  apply NNNN`; `wp patch drop` discards an unapplied patch
- it says `wp task edit` before `wp patch gen` changes a task's scope
- README.md's Hooks shows `post-patch-apply` as the check, and
  workplans/config.toml sets it to the unittest command
- GETTING_STARTED.md's With an agent gives `wp patch drop` after
  `patch show`, and `patch reject` after `patch apply`

Depends: 0000, 0001, 0003, 0005
Change: docs
Audience: users
