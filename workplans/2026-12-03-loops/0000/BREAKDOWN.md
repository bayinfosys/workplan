# Breakdown

- agent.keep_patch adds `next`, with the task's number as given on
  the command line or its NNNN
- commands.render_gen_patch prints "the tree is unchanged" after
  COMMIT_MSG, then the `next:` lines as render_merge does
- tests: patch add of a reply prints the three commands, and the tree
  and index are unchanged
- README.md's `patch add` and `patch gen` rows say the tree is
  unchanged
