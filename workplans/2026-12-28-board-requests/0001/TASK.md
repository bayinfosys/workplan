# Task titles from WORKPLAN.md

Opening a workplan in the GitHub provider reads WORKPLAN.md and no
TASK.md.

Effects:

- src/workplan/web/github.js: a task's title is its line in WORKPLAN.md;
  readWorkplan() no longer reads each TASK.md
- a title changed only in TASK.md shows in the task's document, and not
  on its card

Depends: 0000
Change: fix
Audience: users
