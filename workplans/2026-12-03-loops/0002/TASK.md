# A hook that changes the tree fails

The library compares the tree before and after each hook, and fails
the hook when it changed.

Effects:

- a hook that leaves a tracked file changed, or an untracked file that
  is not ignored, fails as a hook that exits non-zero does, naming the
  paths
- a pre hook that fails this way stops the command; a post hook fails
  the command after its change, which stays
- the hook's changes are left in the tree
- writing an ignored file does not fail the hook

Depends: none
Change: feat
Audience: users
Breaking: a hook that writes tracked or unignored files now fails
