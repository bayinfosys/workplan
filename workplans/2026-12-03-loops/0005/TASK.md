# wp status gives the branch against the remote

`wp status` says where the workplan's branch stands against the
remote, as of the last fetch.

Effects:

- the header from 0001 gains one line: "not on origin", "up to date
  with origin", or "origin: 2 ahead, 1 behind", naming the remote
  config.toml sets
- the counts come from `refs/remotes/<remote>/<branch>`, read
  directly; no upstream is needed, and publish sets none
- `status` does not fetch; README.md says the line is as of the last
  fetch
- `--json` carries the remote, ahead and behind on the workplan
- tests against a local bare remote: a branch not on the remote, up
  to date, ahead, and behind

Depends: 0001
Change: feat
Audience: users
