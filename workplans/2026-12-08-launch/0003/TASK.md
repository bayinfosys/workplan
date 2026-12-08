# Quitting the pager is not a failure

`wp patch show` exits 0 when the pager is quit before the end of the
diff, so a chain of commands joined by && goes on.

Effects:

- src/workplan/cli.py: page() ignores SIGPIPE while the pager runs and
  restores the handler after it; main() still sets the default handler
- tests/test_manual.py: `patch show` of a 20,000-line diff, on a
  terminal, with a pager that reads nothing, exits 0

Depends: none
Change: fix
Audience: users
