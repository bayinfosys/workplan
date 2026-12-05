# Workplans in merge order

`wp list` lists workplans in the order they reached the parent branch,
then the rest.

Effects:

- plans.merges(master): each merged workplan's squash commit, oldest
  first, from the Workplan trailers on the first-parent history
- ops.workplans orders by it, then by id; each row has `merged`
- `wp list` prints "merged <commit>" for a merged workplan
- README.md's `list` row
- a test: two squash commits in the reverse of their ids' order, and
  an unmerged workplan last

Depends: none
Change: feat
Audience: users
