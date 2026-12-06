# The GitHub provider

?host=github.com&repo=OWNER/NAME shows a public repository's
workplans, tasks, diffs and backlog, read-only.

Effects:

- github.js: githubProvider, from refs, one tree per commit, the
  parent branch's commits (paged until every workplan has its squash
  commit, at most 5 pages), compare, raw files and diffs
- branch names the parent branch; without it, the default branch
- states: merged and complete from task id lines, dropped and
  unspecified from WORKPLAN.md, refinement from TASK.md; claimed tasks
  from task branches
- ids are checked against the identifier rules before they reach the
  page
- replies named by a commit are kept in sessionStorage; a used-up
  limit says when it resets
- index.html loads github.js; serve.py serves it; test_serve.py
  fetches it

Depends: 0000
Change: feat
Audience: users
