# wp new --backlog

`wp new --backlog NAME` starts a workplan from an item, and the item
leaves BACKLOG.md in the workplan's first commit.

Effects:

- NAME is optional with `--backlog`, and defaults to the item's name
- WORKPLAN.md: Goal is the item's goal; Context holds "From the
  backlog item" and the item's tasks and Depends; the intent,
  Findings and Decisions keep their placeholders
- `-m` replaces the item's goal; `--reply` gives WORKPLAN.md as is;
  in every case BACKLOG.md loses the item in the same commit
- the WORKPLAN.md template gains $context; with no item it holds the
  placeholder paragraph it holds today
- refused for an unknown item, naming `wp backlog list`, with nothing
  created
- PROTOCOL.md's `wp new` gives the item's removal in its git steps,
  and $context among the values replaced
- tests: the commit holds WORKPLAN.md and BACKLOG.md, the item is
  gone, the goal and context are the item's; `-m`; `--reply`; an
  unknown item; test_by_hand renders $context

Depends: 0000
Change: feat
Audience: users
