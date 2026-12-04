# The Backlog page

The page shows the backlog as cards, beside the board, with Start.

Effects:

- the header has a Board and Backlog switch; Backlog hides the
  workplan and the board and shows the cards; the choice survives a
  refresh of the data
- a card per item, in file order: title, goal, task count; it expands
  to its tasks; each Depends name links to its card, which scrolls
  into view and is marked
- a text filter over title, goal and tasks
- Start asks first, naming the branch, then runs `wp new --backlog`, and
  the board shows the new workplan
- read-only: no editing of items
- api.js: listBacklog, showBacklog, and the item on addWorkplan
- a test in test_serve.py starts a workplan from an item through the
  route the page calls

Depends: 0000, 0001
Change: feat
Audience: users
