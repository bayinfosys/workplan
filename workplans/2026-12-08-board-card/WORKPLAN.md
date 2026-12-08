# Workplan 2026-12-08-board-card: board card

merge writes the board as a picture, workplans/board.svg, into the
squash commit, so a README, a page or a site can show it.

## Goal

With `card = true` in config.toml, each `wp merge` writes
workplans/board.svg in the squash commit: the repository's name and
three columns, Backlog, In progress and Merged, each with its count and
up to five cards. `wp init` writes `card = true`; a repository without
the key writes no card. REFERENCE.md describes the card and how to show
it in a README or a page, and workplan's README shows its own.

## Context

- src/workplan/ops.py: merge() switches to the parent branch, runs
  `git merge --squash BRANCH`, then `git commit -F` the message, inside
  a try that runs `git reset --merge` and switches back on any Fail;
  workplans(master) gives each workplan's id, title and squash commit,
  merged first in merge order, then the rest by id, from the tree and
  from the definition branches, local and origin's
- src/workplan/plans.py: items() reads the BACKLOG.md items, each with
  name and title; workplans() lists only folders whose names are
  workplan ids, so a file in workplans/ is not a workplan
- src/workplan/commands.py: cmd_merge_workplan calls ops.merge with
  ctx.master; ctx.cfg holds the loaded config
- src/workplan/config.py: DEFAULTS, then config.toml's keys, then the
  environment
- src/workplan/templates/project/config.toml: the file `wp init` writes
- PROTOCOL.md section 1: an implementation may keep files of its own
  under workplans/; they have no meaning in the protocol
- src/workplan/web/app.css: the page's colours, --paper, --sheet,
  --ink, --muted, --rule, --plan, --work and --done, and its --serif,
  --sans and --mono stacks
- REFERENCE.md: Configuration lists each key; Serve describes the page
  and its providers
- raw.githubusercontent.com serves an .svg as image/svg+xml, so an
  `<img>` on any page shows a card from a public repository

## Findings

- `wp list --json` and `wp backlog list --json` hold everything the card
  shows; a prototype from them, 1200x630, reads at a glance
- during merge, after `git merge --squash`, the workplan being merged
  has no squash commit yet, so workplans() lists it unmerged; the card
  moves it to Merged, newest
- an SVG shown through `<img>` loads no fonts and runs no script; the
  card's text uses the page's font stacks and falls back to what the
  viewer has
- X, Facebook and LinkedIn take PNG, JPEG, WebP or GIF as og:image, not
  SVG; a PNG of the card needs a rasteriser, which the package does not
  carry

## Decisions

1. card.py renders the SVG from plain values: the repository's label,
   the backlog titles, the titles in progress, the merged titles newest
   first, and the date. It reads nothing and writes nothing. Standard
   library only.
2. The label is OWNER/NAME from the remote's URL, else the name of the
   repository's top-level folder; the large heading is NAME.
3. merge writes the card after `git merge --squash` and before the
   commit, and adds it to the index, so it is in the squash commit. A
   failure to build it is a failure of merge, which restores the
   parent branch and the tree as for any other failure.
4. The key is `card`, top level, default false; the init template sets
   it true. Existing repositories add the line.
5. The card carries no version: a tag comes after the merge it would
   describe.
6. In progress means not merged on the parent branch: a workplan
   started after the last merge appears at the next.
7. PNG cards and og:image tags belong to the site, which rasterises the
   SVG; this workplan writes SVG only.

## Tasks

0000  The card renderer
0001  merge writes the card
0002  REFERENCE.md and README.md show the card

## Dropped
