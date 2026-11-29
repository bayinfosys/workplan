# BACKLOG.md order and the workplan's commands in the READMEs

The READMEs describe BACKLOG.md as PROTOCOL.md does, README.md names
the workplan's bare verbs and the commands that check out a branch,
and workplans/README.md lists the files this repository has.

Effects:

- workplans/README.md and src/workplan/templates/project/README.md:
  "`BACKLOG.md`: candidate workplans", without "in order of priority"
- workplans/README.md: the dispatch.sh line removed; the template
  keeps it, since `init` writes dispatch.sh
- README.md: the workplan's commands are `new`, `list`, `show`,
  `edit`, `merge` and `publish`; `new` and `merge` are the two that
  check out another branch
- the test suite passes; the files are ASCII

Depends: none
Change: docs
Audience: users
