# Hook input from a file

A hook that ignores its input fails the command with its output.

Effects:

- hooks.run writes the JSON input to a temporary file and gives it as
  the hook's standard input
- test_hooks.py: a pre hook that exits without reading 100 kB of
  input gives "pre-new failed (exit 4)"

Depends: none
Change: fix
Audience: users
