# Server and page items in BACKLOG.md

Five items describe the server and page work agreed in discussion:
jobs in serve, task status on the cards, column folds, the workplan
bar and the hook stream.

Effects:

- Serve jobs: jobs on a worker thread for patch apply, patch accept,
  patch gen and task gen with the agent, merge and publish; 202 with
  the job record; the step as it runs; `GET /api/status`; task_status
  and its route, carried by the listings; a stderr line per write and
  per hook; Ctrl-C with a job running; REFERENCE.md; an open bullet on
  the server's state and PRINCIPLES.md
- Task card status: the icons and their files; the busy step and time
  elapsed; writes disabled while a job runs; Copy prompt's feedback
  and the prompt section; Set up agent; no status from the GitHub
  provider; Depends: serve-jobs
- Column folds: the rail, the plan column and the diff column fold to
  strips; kept in localStorage; the plan column scrolls on its own
- Workplan bar: Tasks n/m, Gen tasks, Merge and Publish; readiness
  from merge_check and publish_check; `wp publish --show`; Depends:
  serve-jobs
- Hook stream: a hook's output in a pane while it runs, kept nowhere;
  Depends: serve-jobs
- the items are added after Issues page; no other item changes; every
  Depends name resolves to an item; the file is ASCII

Depends: none
Change: docs
Audience: internal
