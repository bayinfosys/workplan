# Older history in the GitHub provider

Workplans merged before the Workplan trailer show their squash commit,
and task titles match wp serve's.

Effects:

- github.js: a merged workplan with no Workplan trailer takes its diff
  from the commit holding its task lines
- github.js: a task's title is its TASK.md's title line, read from the
  raw file; WORKPLAN.md's task line when there is no TASK.md or title
  line

Depends: 0002
Change: fix
Audience: users
