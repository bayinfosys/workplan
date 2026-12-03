# Workplan 2026-12-03-pages-backlog: pages backlog

## Goal

BACKLOG.md describes the review page, the Backlog page and the Issues
page as agreed in discussion, and records the issue work as items;
nothing in the protocol, the backlog or its template states an order
for backlog items.

## Context

- PROTOCOL.md section 1, BACKLOG.md: "The order of the items carries
  no meaning."; the same sentence ends the preamble of
  workplans/BACKLOG.md and of src/workplan/templates/project/BACKLOG.md
- workplans/BACKLOG.md: Review page (Depends: workplan-order), Item
  commands (a Backlog column on the board), Gen workplan (a Start with
  the agent button in the Backlog column), Gen prompts (the context
  each prompt is built from)
- src/workplan/web/: the board, with a column per state and a
  slide-in panel; unchanged since 2026-11-24-command-interface
- PROTOCOL.md section 6: apply, read the diff, take it back out,
  adjust TASK.md or BREAKDOWN.md, produce it again; `wp patch apply`
  stages the patch, `wp patch reject` takes an applied, uncommitted
  patch back out
- src/workplan/agent.py: TASK_FILES holds TASK.md, BREAKDOWN.md and
  NOTES.md, so `patch gen` reads NOTES.md
- the issue log, the reply format and `wp context build` were agreed
  in discussion and are in no item

## Findings

- a statement of order in BACKLOG.md is read as a priority order
  whatever it says; with none, nothing contradicts it (0000)
- the review page lists the backlog in its rail but does not depend
  on item-commands, which gives the page its items (0001)
- the apply, check, reject loop exists: `patch apply`, the
  post-patch-apply hook, `patch reject`; editing a patch in the page
  needs that loop to be safe first (0001)
- the Issues page depends on commands no item describes (0002)

## Decisions

1. The order sentence is removed from PROTOCOL.md, BACKLOG.md and the
   init template; nothing replaces it.
2. The page has views chosen from its header: Review, the default;
   Board, the current page, unchanged; Backlog; and Issues once its
   commands exist.
3. The Backlog page shows a card per item, read-only, with Start;
   editing items from the page is later work.
4. The diff column of a task with no patch holds Copy prompt, then
   Paste reply, so the page works with a chat in the browser.
5. A patch is not edited in the page; it is changed by producing it
   again, and failing check output goes into NOTES.md by hand.
6. What the page does with failed hook output, beyond showing it, is
   left to decide.
7. The issue work becomes five items: Issue protocol, Reply format,
   Issue commands, Context build and Issues page; Gen prompts' context
   bullet moves to Context build.
8. Context curation and Item scores still describe contexts in the
   tree and in refs; aligning them with issues is left to a later
   workplan.

## Tasks

0000  No order for backlog items
0001  Review page and Backlog page in BACKLOG.md
0002  Issue items in BACKLOG.md

## Dropped
