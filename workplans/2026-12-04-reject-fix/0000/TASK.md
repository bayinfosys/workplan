# Refuse apply, reject and drop on a committed task

`patch apply`, `patch reject` and `patch drop` refuse a task that is
complete or merged, naming its commit.

Effects:

- each of the three prints "<id> is <state>: <commit>" and exits
  non-zero; the tree, the index and HEAD are unchanged, and
  output.patch stays
- accept refuses through the same check, with the same message
- PROTOCOL.md's `wp patch apply`, `wp patch accept`, `wp patch
  reject` and `wp patch drop` give the refusal; apply, reject and drop
  show the `git log --grep` that finds the commit
- a test accepts a task, then runs apply, reject and drop on it

Depends: none
Change: fix
Audience: users
