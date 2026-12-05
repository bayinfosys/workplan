# A command that writes names its workplan

Off a workplan branch, a protocol command refuses to guess its
workplan.

Effects:

- plans.named_only(): a context in which current_workplan refuses off
  a workplan branch
- Registry.scope, set by commands.py to plans.named_only, wraps a
  protocol command's check, hooks and action
- README Commands: a command that reads guesses; one that writes needs
  the id
- test_fixes.py: on master, task drop, edit and patch apply with a
  bare number or no id give the refusal; status still guesses

Depends: none
Change: feat
Audience: users
Breaking: off a workplan branch, a command that writes needs the workplan's id
