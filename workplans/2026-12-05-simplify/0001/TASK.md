# patch reject takes in patch drop

`patch reject` takes a patch away, applied or not, and `patch drop`
goes.

Effects:

- ops.reject: out of the tree and the index when applied, then
  output.patch and COMMIT_MSG deleted; returns task, applied, removed
- ops.drop_patch and cmd_drop_patch removed; next_steps gives `patch
  reject NNNN && patch gen NNNN` for a stale task
- the page: Reject wherever a patch exists; Drop and Drop patch and
  api.dropPatch removed
- README, GETTING_STARTED and PROTOCOL: one reject, with the rm in its
  git commands; no patch drop
- tests: test_drop rejects an applied and an unapplied patch;
  test_cycle, test_by_hand, test_fixes, test_manual and test_protocol
  follow

Depends: none
Change: feat
Audience: users
Breaking: patch drop is removed; patch reject deletes the patch, applied or not
