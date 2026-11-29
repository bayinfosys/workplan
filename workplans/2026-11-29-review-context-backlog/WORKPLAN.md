# Workplan 2026-11-29-review-context-backlog: review and context backlog

## Goal

BACKLOG.md's Review page item describes the page agreed in
discussion, with the project's history in the left rail and the diff
of merged workplans; a Context curation item records how context is
gathered for items and workplans, with the archive's storage left to
decide.

## Context

- workplans/BACKLOG.md: Review page (WORKPLAN.md, task cards, the
  patch, left to right); Workplan order; Item commands; Gen prompts
- src/workplan/web/: the board, unchanged since
  2026-11-24-command-interface; the Patch tab shows output.patch only,
  in development and review
- ops.workplans() sorts by id, so workplans of one date list by name;
  master holds the merge order, one squash commit per workplan with
  its Workplan trailer
- merge deletes the workplan branch and publish deletes it on the
  remote; the squash commit is the lasting record of a workplan's
  diff
- measured on this repository: workplans/ holds 180 files, 183 KB of
  text (1.2 MB on disk in 4 KB blocks); src/ 155 KB tracked; the whole
  pack is 277 KB

## Findings

- the page has no view of the project's history, and no diff once a
  task is accepted or a workplan merged (0000)
- context for an item has nowhere to live before it becomes a
  workplan; text records stay small, and the risk to the history is
  large files such as logs (0000)

## Decisions

1. Review page: a left rail of the backlog, the current workplans and
   the merged workplans in merge order; the diff of an accepted
   task's commit; the squash diff of a merged workplan;
   `wp show ID --diff`; the rail and the diff column collapse and
   expand; Depends: workplan-order.
2. The squash commit stays the only record of a merged workplan's
   diff; no tag keeps the task commits.
3. Context curation joins the backlog with three kinds of context,
   curated text in the tree, links, and an archive whose storage is
   to decide among workplans/context/<name>/, a ref per context, and
   Git LFS; with `wp context` and refinement over the same prompts;
   Depends: item-commands, gen-prompts.

## Tasks

0000  Review page and Context curation in BACKLOG.md

## Dropped
