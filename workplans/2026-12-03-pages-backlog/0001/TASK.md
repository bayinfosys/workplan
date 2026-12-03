# Review page and Backlog page in BACKLOG.md

The Review page, Item commands and Gen workplan items describe the
page as agreed: views chosen from the header, a read-only Backlog
page, and a diff column that works with a chat.

Effects:

- Review page: the header chooses the view, Review the default, Board
  the current page unchanged, Backlog; the rail links the Backlog view
  with the item count; task cards show the steps their state allows,
  with no Reject once complete; the diff column holds Copy prompt then
  Paste reply before a patch exists, the patch with its steps in
  development and testing, the post-patch-apply hook's output when it
  fails, and the commit once accepted; no editing of the patch in the
  page; Depends: workplan-order, item-commands
- Item commands: a Backlog page in place of the Backlog column: a card
  per item in file order, title, goal and task count, expanding to its
  tasks; Depends names link to their cards; a text filter; Start;
  read-only, editing from the page later
- Gen workplan: the Start with the agent button on the Backlog page
- no other item changes; every Depends name resolves to an item

Depends: none
Change: docs
Audience: internal
