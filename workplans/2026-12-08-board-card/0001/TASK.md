# merge writes the card

With `card = true`, merge writes workplans/board.svg after the squash
and before the commit, so the squash commit carries it.

Effects:

- src/workplan/config.py: `card` in DEFAULTS, false
- src/workplan/templates/project/config.toml: `card = true`, with its
  comment
- src/workplan/ops.py: label(remote) gives OWNER/NAME from the
  remote's URL, else the top-level folder's name; board(master,
  merging, remote) gives the SVG from workplans(), items() and today,
  with the workplan being merged moved to Merged; merge(..., card,
  remote) writes and adds the file between the squash and the commit
- src/workplan/commands.py: cmd_merge_workplan passes ctx.cfg's card
  and remote
- workplans/config.toml: `card = true`
- tests/test_card.py: a merge with card on commits board.svg in the
  squash commit, the merged workplan under Merged and a backlog item
  under Backlog, and leaves the tree clean; with card off, no file;
  the label from an origin URL in https and ssh forms

Depends: 0000
Change: feat
Audience: users
