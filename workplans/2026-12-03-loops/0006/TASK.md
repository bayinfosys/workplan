# Hook tree check in BACKLOG.md

BACKLOG.md holds the check that a hook leaves the tree unchanged, with
the conflict that keeps it out of this workplan.

Effects:

- a Hook tree check item: a hook that changes the tree fails, so a
  check must reproduce the committed files; the library reads `git
  status --porcelain --untracked-files=all` before and after each
  hook, and a difference fails the hook, naming the paths, with the
  changes left in place; open: a project that builds files after
  `patch apply` and commits them with `accept` fails this, so either
  the built files go in the patch or are ignored, or the rule is
  dropped
- no other item changes; every Depends name resolves to an item; the
  file is ASCII

Depends: none
Change: docs
Audience: internal
