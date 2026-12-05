# --reply on the gen commands

`task gen` and `patch gen` take `--reply`, and `task add --reply` and
`patch add` go.

Effects:

- `wp task gen --reply [FILE]` adds the new tasks in a reply;
  `wp patch gen NNNN --reply [FILE]` keeps the patch in a reply; no
  FILE, or `-`, reads standard input
- `--prompt` and `--reply` together are refused
- `task add` loses `--reply`; `patch add` is removed, with its route
  and the post-patch-add hook
- the gen routes take `{"reply": text}`; api.js and the page's Paste
  reply call them
- messages that named `task add --reply` or `patch add` name the gen
  commands
- PROTOCOL.md: Replies and section 12 give `gen --reply`; `wp patch
  add` goes; tests/test_protocol.py's list follows
- the tests that used `task add --reply` and `patch add` use the gen
  commands

Depends: 0000
Change: feat
Audience: users
