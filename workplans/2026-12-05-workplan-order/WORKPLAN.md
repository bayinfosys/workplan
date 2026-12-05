# Workplan 2026-12-05-workplan-order: workplan order

A small feature: `wp list` and the page list workplans in the order
they reached master.

## Goal

`wp list` and the page list workplans in the order they reached the
parent branch, each with its squash commit, then the workplans not
merged, by id.

## Context

- From the backlog item: `wp list` and the page list workplans in
  that order
- src/workplan/ops.py: workplans() sorts by id
- src/workplan/plans.py: master_ref; the squash commit's trailer
  `Workplan: workplans/<id>/WORKPLAN.md`, written by ops.merge_message
- src/workplan/commands.py: cmd_list_workplan, render_workplans
- src/workplan/web/app.js: the picker lists workplans as the list
  route returns them
- all 33 merged workplans have their squash commit on master with the
  trailer

## Findings

- an id's date does not order workplans: several share a date, and
  ids on one date sort by name (0000)

## Decisions

1. The order is the first-parent history of the parent branch, oldest
   first, read from each commit's Workplan trailer.
2. Each row gains `merged`, the squash commit, or null; the CLI prints
   it after the source.
3. Workplans not merged follow, by id.
4. The page needs no change: the picker keeps the order it is given.

## Tasks

0000  Workplans in merge order

## Dropped
