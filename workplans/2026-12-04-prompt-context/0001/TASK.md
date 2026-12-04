# The prompts read the intent first

The task and patch prompts point the agent to WORKPLAN.md's intent
before its goal.

Effects:

- task-gen.md and task-gen-none.md: read the intent in WORKPLAN.md
  first, and keep each task within it
- patch-gen.md and patch-gen-none.md: the change serves the
  workplan's intent
- the prompts' values are unchanged

Depends: 0000
Change: feat
Audience: users
