# Workplan 2026-12-04-backlog-commands: backlog commands

New commands and a page view: a backlog item becomes a workplan with
one command, and the page shows the backlog as cards.

## Goal

An item on the backlog becomes a workplan, as a workplan becomes tasks
and a task becomes a patch: `wp backlog list` and `wp backlog show`
read the items of BACKLOG.md, `wp new --backlog` starts a workplan
from one, and the page shows the backlog as cards with Start.

## Context

- PROTOCOL.md section 1, BACKLOG.md: each `## ` heading is an item,
  named by the heading as a slug; the first paragraph is the goal,
  `- ` lines are tasks, an optional trailer block ends it, `Depends`
  names other items; an item chosen for work leaves BACKLOG.md in the
  workplan's first commit
- PROTOCOL.md section 12, `wp new`: "from a BACKLOG.md item: remove it
  there, and add BACKLOG.md below"
- src/workplan/plans.py: ROOT, NAME (the workplan name pattern),
  plan_path, render, template_text
- src/workplan/ops.py: plan(name, master, goal, today, text), which
  renders the template, switches to the new branch and commits
  WORKPLAN.md; GOAL_PLACEHOLDER
- src/workplan/commands.py: cmd_new_workplan (NAME, -m, --reply);
  read_reply; WORKPLAN, the workplan parameter
- src/workplan/registry.py: NOUNS gives each noun its collection and
  item routes; a command's verb and noun give its route
- src/workplan/templates/documents/WORKPLAN.md: $id, $title, $intent,
  $goal; Context holds a placeholder paragraph
- src/workplan/web/: index.html (the header: brand, picker, New
  workplan), app.js (view, refresh, renderPlan, renderBoard, ask,
  operation), api.js (one function per command), app.css
- tests/test_by_hand.py renders the WORKPLAN.md template with
  Template.substitute; tests/test_serve.py drives the API
- workplans/BACKLOG.md: 30 items, Item commands among them; Gen
  workplan and Item scores name `--item` and `wp item list`; Review
  page, Context curation, Item scores and Issues page depend on
  item-commands
- PROTOCOL.md calls an entry in BACKLOG.md an item

## Findings

- nothing reads BACKLOG.md: an item is copied into WORKPLAN.md and
  removed by hand, two edits that `wp new` could make in its one
  commit (0000, 0001)
- the page has no view of the backlog, so work not yet started is
  out of sight where the work in progress is shown (0002)
- README.md lists no backlog commands, and no document gives the
  chain from item to patch in one place (0003)
- BACKLOG.md still holds Item commands, and other items name its
  commands and depend on it (0004)

## Decisions

1. plans.py parses BACKLOG.md: an item is its name, title, goal,
   tasks, trailers and depends, and its text from heading to the next;
   text before the first heading is not an item. A heading whose slug
   does not match NAME, or a second item with the same name, is
   refused when read.
2. The noun is `backlog`, after the file: `wp backlog list` prints one
   line per item in file order, name, task count and depends; `wp
   backlog show NAME` prints the item's text. `--json` gives the
   parsed items. Routes: `GET /api/backlog` and
   `GET /api/backlog/{item}`. "Item" stays PROTOCOL.md's word for an
   entry.
3. `wp new --backlog NAME`: the workplan's name defaults to the item's;
   WORKPLAN.md's Goal is the item's goal paragraph, and its Context
   holds the item's tasks and Depends under "From the backlog item";
   the intent, Findings and Decisions keep their placeholders. The
   item leaves BACKLOG.md in the same commit as WORKPLAN.md.
4. With `-m`, the goal given replaces the item's goal; with
   `--reply`, the reply is WORKPLAN.md as given, and the item still
   leaves BACKLOG.md. `--gen` waits for Gen workplan.
5. The WORKPLAN.md template gains $context; ops.plan gives the
   placeholder paragraph when there is no item.
6. The page's header gets a Board and Backlog switch. Backlog shows a
   card per item in file order: title, goal, task count, expanding to
   its tasks; Depends names link to their cards; a text filter over
   title, goal and tasks; Start. Cards are read-only. Review, from
   review-page, later joins the switch.
7. Start asks first, naming the branch it creates, then runs `wp new
   --backlog NAME` and shows the new workplan on the board.
8. This workplan's last task takes Item commands out of BACKLOG.md,
   renames `--item` and `wp item list` in other items, and drops
   item-commands from their Depends, so the backlog reads right once
   it merges.

## Tasks

0000  wp backlog list and wp backlog show
0001  wp new --backlog
0002  The Backlog page
0003  The chain from item to patch in README.md
0004  BACKLOG.md after the backlog commands

## Dropped
