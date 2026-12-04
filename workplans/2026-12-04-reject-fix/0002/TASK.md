# Unaccept in BACKLOG.md

BACKLOG.md holds the request to undo an accepted task whose commit is
still local.

Effects:

- an Unaccept item: `wp patch unaccept NNNN`, allowed only when HEAD
  is the task's commit and the commit is not on the remote; a soft
  reset to HEAD~1 leaves the patch applied, in `testing`; refused once
  pushed; PROTOCOL.md gives its git steps
- no other item changes; the file is ASCII

Depends: none
Change: docs
Audience: internal
