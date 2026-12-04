# Breakdown

- ops: a function from a status result to `next`, used by status and
  ref_status; a workplan read from another branch gives no `next`
- commands: status renders as render_workplan's head, then the task
  table or "no tasks", then `next:`
- tests: no tasks; refinement; development; testing; stale; all
  complete
- README.md's status row
