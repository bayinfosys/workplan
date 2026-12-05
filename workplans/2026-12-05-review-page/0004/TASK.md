# The diff column

The diff column shows the selected task's work and the steps on it.

Effects:

- before a patch: Copy prompt, then Paste reply and Add patch; Gen
  patch for the agent
- development and testing: the patch, with Apply, Accept, Reject and
  Drop as the state allows
- complete: the commit's diff; a merged workplan: its squash diff
- a failed hook's output, from the error, until the task's next step
  or a reload
- it collapses

Depends: 0001, 0003
Change: feat
Audience: users
