# wp status names the next step

`wp status` prints the workplan and its branch, says when there are no
tasks, and gives the next command.

Effects:

- `wp status` on a workplan with no tasks prints its id, its branch,
  "no tasks", and `next:` with `wp task gen` and `wp task add`
- with tasks, a `next:` line gives the command for the first task, in
  WORKPLAN.md order, whose state has a step, as WORKPLAN.md decision
  2 lists; with every task complete, `wp merge`
- `--json` carries `next` on the workplan

Depends: none
Change: feat
Audience: users
