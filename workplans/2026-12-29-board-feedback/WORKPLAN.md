# Workplan 2026-12-29-board-feedback: board feedback

Backlog items: what a visitor to the hosted board needs, from the
first outside report on it, recorded in BACKLOG.md.

## Goal

BACKLOG.md holds a Board start item; Examples covers a public demo
repository with a workplan in progress; Column folds covers narrow
screens; Issue protocol covers the issues already reported. The bugs in
the same report are fixed by a workplan of their own and are in no
item.

## Context

- PROTOCOL.md section 1, BACKLOG.md: the form of an item
- workplans/BACKLOG.md: Examples, Issue protocol, Column folds
- src/workplan/web/api.js: without `host` the provider is localhost
- src/workplan/web/app.js: the `not-ready` notice, the empty Board and
  the empty Backlog
- src/workplan/web/github.js: tree() keeps the directories of
  workplans/ that hold a WORKPLAN.md; load() reads the open workplans
  from their definition branches
- src/workplan/plans.py: workplans() lists every directory of
  workplans/ but templates

## Findings

1. The hosted page without a query tells the visitor to open the
   address wp serve printed.
2. A repository without workplans/ and one with no workplans yet show
   the same notices, and neither names a next step.
3. The page shows open workplans from pushed definition branches; no
   public repository has one, so the states before merged are not seen.
4. Below 60rem the columns stack, and the open rail stands above the
   first workplan.
5. A workplans/issues/ directory is listed as a workplan until the name
   is reserved.

## Decisions

1. The start panel and the notices are in the page, since the site
   serves it unchanged.
2. The demo is a repository of its own, so this repository's board
   shows its own work only.
3. The examples script writes the demo repository, so it can be made
   again.
4. Issues stay outside the tree until Issue protocol is merged.

## Tasks

0000  Board start, the demo, narrow screens and issues in BACKLOG.md

## Dropped
