# Workplan 2026-12-05-review-page: review page

A page redesign with two API additions: the Review view reads left to
right, from the project's workplans to a task's diff, with no overlay.

## Goal

The page opens on a Review view of four columns: a rail of workplans,
WORKPLAN.md, the task cards and the selected task's diff. Each column
offers the steps its content allows. The Board and Backlog views stay
as they are.

## Context

- From the backlog item: see Decisions; the item leaves BACKLOG.md
  with this workplan
- design: the canvas "workplan serve: Review, Backlog and Issues",
  artboards Review and "Diff column: a task with no patch"
- src/workplan/web/: index.html (header switch Board and Backlog,
  the plan section, the board, the slide-in panel, the dialogs),
  app.js (view, refresh, operation, markdown, diff, renderBoard,
  renderPanel, renderBacklog, ask, copyPrompt, askReply), app.css,
  api.js
- src/workplan/ops.py: task_status (id, state, detail, title,
  depends); status; review and diff, which need output.patch and give
  the staged change when applied; workplans, with `merged`
- src/workplan/hooks.py: a failing hook raises Fail with the last 3000
  characters of its output; nothing keeps it
- src/workplan/commands.py: cmd_show_workplan, cmd_show_patch
- TASK.md: a title, a paragraph, "Effects:" and its bullets, trailers

## Findings

- a task row has no effects or trailers, so a card would load each
  TASK.md on its own (0000)
- `patch show` on a complete task needs output.patch, which a clone
  or a merge does not carry, and then shows the staged change, empty
  once committed; no command gives a workplan's whole diff (0001)
- the page shows a workplan through a board and an overlay, so the
  workplan, its tasks and a diff are never in view together (0002,
  0003, 0004)

## Decisions

1. Task rows gain `effects`, the bullets under "Effects:", and
   `trailers`.
2. `patch show` on a complete or merged task gives its commit's diff,
   with no output.patch needed. `wp show ID --diff` adds the
   workplan's diff: its squash commit once merged, else the parent
   branch against the workplan's branch, three dots.
3. The header switch is Review, Board, Backlog; Review is the
   default, and the address keeps the choice.
4. The rail lists the Backlog view with its item count, the workplans
   not merged, then the merged ones, newest first. It collapses.
5. WORKPLAN.md is rendered and edited in place while editable, with
   Gen tasks, Copy prompt, Paste reply and Merge.
6. Cards show two per screen: number, state, title, effects, trailers,
   and the steps the state allows. A testing card marks its staged
   change. A complete card offers no Reject.
7. The diff column shows the selected card's work: Copy prompt, Paste
   reply and Gen patch before a patch; the patch with Apply, Accept,
   Reject and Drop in development and testing; the commit's diff once
   complete. A merged workplan shows its squash diff. It collapses.
8. A failed hook's output, from the error, stays in the diff column
   until the task's next step or a reload; nothing stores it.
9. No patch is edited in the page.
10. The Review view lives in review.js, loaded before app.js; app.js
    keeps the shared helpers and the Board.
11. At phone width the columns stack.

## Tasks

0000  Effects and trailers on task rows
0001  The diff of a commit and of a workplan
0002  The Review view: header, rail and WORKPLAN.md
0003  The task cards
0004  The diff column
0005  The Review view in README.md

## Dropped
