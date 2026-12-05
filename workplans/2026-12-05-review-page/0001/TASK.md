# The diff of a commit and of a workplan

`patch show` gives a committed task's diff, and `wp show ID --diff`
gives a workplan's.

Effects:

- `patch show` on a complete or merged task: its commit's diff, from
  git, with no output.patch needed
- `wp show ID --diff`: the squash commit's diff once merged, else
  `<parent>...<branch>`; `--json` carries it as `diff`
- README.md's rows for `show` and `patch show`
- tests: patch show after accept with output.patch removed; show
  --diff before and after merge

Depends: none
Change: feat
Audience: users
