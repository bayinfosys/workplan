# Workplan 2026-12-12-feedback-backlog: feedback backlog

Backlog items: the server and page features found by using `wp serve`
on another repository, and a document model for the Markdown
documents, recorded in BACKLOG.md.

## Goal

BACKLOG.md holds seven new items agreed in discussion: Serve jobs,
Task card status, Column folds, Workplan bar, Hook stream, Document
model and Backlog edits; Ops modules takes documents.py from Document
model. The bugs found in the same use are fixed by workplans of their
own and are in no item.

## Context

- PROTOCOL.md section 1, BACKLOG.md: each `## ` heading is an item,
  named by the heading as a slug; the first paragraph is the goal,
  `- ` lines are tasks, an optional trailer block ends it, `Depends`
  names other items; an item is the text from its heading to the next
- workplans/BACKLOG.md: Ops modules, whose documents.py bullet gives
  sections, trailers, titles and task lines as pure functions of
  text; Issue commands, whose open question is a `- open:` bullet
- workplans/PRINCIPLES.md: the standard library only; all state is in
  files and git history and no command keeps state of its own; every
  step of the protocol can be carried out by hand with git and an
  editor
- src/workplan/serve.py: a ThreadingHTTPServer with one write lock,
  keeping nothing but the token and the lock; log_message prints
  nothing; each write runs inside its request, hooks included
- src/workplan/commands.py: run_hook prints a hook's start only when
  the context is interactive; merge_ready calls ops.merge_check, which
  the registry runs before pre-merge
- src/workplan/web/review.js: the page works out blocked from the
  task states; Merge is enabled from the task states alone
- src/workplan/web/local.js: no publishWorkplan, though the registry
  gives publish a route
- src/workplan/web/index.html and app.css: the rail and the diff
  column have Hide buttons; the plan column has no height limit
- src/workplan/plans.py and ops.py: the Markdown is read and written
  by sixteen functions, 162 lines, of regular expressions; none knows
  fenced code

## Findings

1. A long operation, such as patch apply with its post-patch-apply
   hook, patch gen with the agent or merge with pre-merge, runs inside
   one request: the page cannot show it, and a reload loses it (0000).
2. The page works out task readiness and merge readiness itself, from
   task states; merge_check is not in the API, and publish has no
   button (0000).
3. The review columns leave the diff narrow; the plan column neither
   folds nor scrolls on its own (0000).
4. A hook's output is discarded on success (0000).
5. Each document is read by its own regular expressions; a `## ` line
   inside a fence is a heading, by PROTOCOL.md section 1 as written
   (0001).
6. Backlog items are added, edited and dropped by hand; only `wp new
   --backlog` removes one (0001).
7. No Python Markdown parser checks a document against a schema;
   mdformat 1.0.0, the formatter nearest to black, escapes `<...>`
   placeholders and rewrites the prompt templates (0001).

## Decisions

1. Long operations run as jobs on a worker thread in serve, with no
   change of server library; the POST returns 202 and the page reads
   the job from `GET /api/status`; while a job runs, every write on
   the page is disabled.
2. The server works out task status and the readiness of merge and
   publish; the page reads them and works out neither.
3. Task status is one of busy, failed, complete, blocked and waiting,
   the first that holds; its icons are SVG files.
4. Hook output is not kept; a stream of it to the page, while the
   hook runs, is an item to explore.
5. Workplan operations sit in one bar above the columns; there are no
   toolbars per column, and no unmerge.
6. The document model uses the standard library only, reads what
   PROTOCOL.md allows and is no stricter; `wp check` reports the
   protocol's rules only; formatting is chosen in config.toml.
7. The document model's first step reports the line count before and
   after, and the rest goes ahead on that count.
8. Open questions are `- open:` bullets in their items.
9. A work queue across the task cards is parked, in no item.
10. No item names another project.

## Tasks

0000  Server and page items in BACKLOG.md
0001  Document model and Backlog edits in BACKLOG.md

## Dropped
