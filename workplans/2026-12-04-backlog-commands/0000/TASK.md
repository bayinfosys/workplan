# wp backlog list and wp backlog show

The commands read the items of BACKLOG.md.

Effects:

- plans.items() parses workplans/BACKLOG.md into items: name, title,
  goal, tasks, trailers, depends and text, in file order; plans.item
  (name) gives one, or fails naming `wp backlog list`
- a heading whose slug is not a workplan name, or a repeated name,
  fails when read; text before the first heading is skipped
- `wp backlog list`: one line per item, name, task count, depends;
  `wp backlog show NAME`: the item's text; both with `--json`
- the noun `backlog`, with routes `GET /api/backlog` and
  `GET /api/backlog/{item}`
- tests: the parse of PROTOCOL.md's BACKLOG.md example, the CLI
  output, a bad heading, a repeated name, and the routes

Depends: none
Change: feat
Audience: users
