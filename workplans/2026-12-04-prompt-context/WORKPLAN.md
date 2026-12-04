# Workplan 2026-12-04-prompt-context: prompt context

A protocol change and documentation: WORKPLAN.md opens with an intent
line that conditions every reader and prompt, and the documents say
what each gen prompt reads and how a project shapes it.

## Goal

Every WORKPLAN.md states its intent, the kind of work and its effect,
in one sentence under its title; the task and patch prompts read it
first; and README.md and PROTOCOL.md say which files each prompt
carries, with PRINCIPLES.md as the place for a team's goals.

## Context

- PROTOCOL.md section 1: PRINCIPLES.md "holds project-level guidance
  for workplans, task definitions and review"; section 3, WORKPLAN.md:
  the title, then Goal, Context, Findings, Decisions, Tasks, Dropped;
  the template table (`documents/WORKPLAN.md`: `$id`, `$title`,
  `$goal`); section 12, `wp new`: "replace $id, $title, $goal"
- src/workplan/templates/documents/WORKPLAN.md; src/workplan/ops.py:
  GOAL_PLACEHOLDER and plan(), which renders the template
- src/workplan/plans.py: sections() reads a WORKPLAN.md by its `## `
  headings, so a paragraph between the title and `## Goal` is read by
  nothing and breaks nothing
- src/workplan/agent.py: task_prompt and patch_prompt; both carry
  PRINCIPLES.md and WORKPLAN.md, task gen every task's TASK.md,
  BREAKDOWN.md and NOTES.md, patch gen the task's; context() embeds
  those files, and the files outside workplans/ that they name, for an
  agent without tools, and lists their paths for one with tools
- src/workplan/templates/prompts/: task-gen.md, task-gen-none.md,
  patch-gen.md, patch-gen-none.md
- README.md, Templates: overrides in workplans/templates/<kind>/, and
  the prompts' values
- tests/test_by_hand.py renders the WORKPLAN.md template with
  Template.substitute
- workplans/PRINCIPLES.md: this project's principles

## Findings

- a WORKPLAN.md says what is true at the end and why, and not what
  kind of work it is; a reader, or an agent, takes new commands for a
  refactoring (0000, 0001)
- no document says which files a prompt carries, or that
  PRINCIPLES.md is in every task and patch prompt, so a team does not
  know where its goals reach the agent (0002)

## Decisions

1. The intent is the paragraph between the title and `## Goal`: one
   sentence naming the kind of work and its effect. PROTOCOL.md
   section 3 defines it; the template holds `$intent`, with a
   placeholder from ops.plan as the goal has.
2. No code reads the intent: the prompts carry WORKPLAN.md whole, and
   their wording points the agent to it first.
3. README.md's Templates gains what each prompt carries, for an agent
   with tools and without; PROTOCOL.md says PRINCIPLES.md is in every
   prompt that writes tasks or patches, and is where a project's goals
   and taste go.
4. This project's PRINCIPLES.md asks every workplan for its intent
   line, an example of a team goal held in that file.
5. Workplans already merged keep their WORKPLAN.md as it is.

## Tasks

0000  The intent line in WORKPLAN.md
0001  The prompts read the intent first
0002  What the prompts read
0003  Intent in this project's PRINCIPLES.md

## Dropped
