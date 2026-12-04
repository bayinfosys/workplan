# Accept names staged paths outside the patch

`patch accept` names each path it commits that was staged and is not
in the patch, the task's directory or WORKPLAN.md.

Effects:

- the CLI prints the commit, then "also committed, staged and not in
  the patch: <path>" for each such path; nothing is refused
- `--json` carries the paths as `also`, beside `commit`
- PROTOCOL.md's `wp patch accept` says the commit holds the whole
  index; README.md's command table says accept names the paths
- a test stages a file after apply and accepts

Depends: 0000
Change: feat
Audience: users
