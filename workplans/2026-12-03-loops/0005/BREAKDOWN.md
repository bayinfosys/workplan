# Breakdown

1. ops.status: when `refs/remotes/<remote>/<branch>` exists, `git
   rev-list --left-right --count` against the branch gives behind and
   ahead; the remote from the command context's config.
2. The status header prints the line.
3. README.md: the line, and that `status` reads the last fetch.
4. Tests, with a bare repository as the remote.
