# Workplan 2026-12-05-simplify: simplify

A removal of three complexities, with a tidy: commands that write
never guess their workplan, `patch reject` takes in `patch drop`, and
routing keeps its rules alone.

## Goal

Off a workplan branch, a command that writes acts on a workplan named
by id, and never on a guess. `patch reject` takes a patch away whether
applied or not, and `patch drop` goes. The route classifier goes. The
page, BACKLOG.md and CHANGELOG.md match.

## Context

From the backlog item "Current workplan":

- commands that write need an explicit id off a workplan branch
- commands that read keep the fallback to the newest dated workplan
- README.md's Commands says so

- src/workplan/plans.py: current_workplan gives the branch's workplan,
  else the newest dated one, else the only one; workplan_id and
  task_id call it
- src/workplan/registry.py: call runs a protocol command's ready
  check, pre hook, action and post hook; commands.py sets its hooks
- src/workplan/ops.py: reject takes an applied patch out of the tree
  and the index; drop_patch deletes an unapplied output.patch and
  COMMIT_MSG; next_steps gives `patch drop` for a stale task
- src/workplan/route.py: decide takes the rules' action, or a model's
  with route.classifier = "llm"; config.py, both config.toml files,
  templates/prompts/route.md, README Configuration, Routing and
  Templates, and tests/test_llm.py carry the classifier
- src/workplan/web/: review.js offers Reject in testing and Drop in
  development; app.js offers Drop patch; api.js has dropPatch; the
  reply step's button reads "Add patch"
- CHANGELOG.md: the 0.7.0 section names no break, though
  reply-format removed `patch add` and `task add --reply`
- BACKLOG.md: "Workplan order" remains, though
  2026-12-05-workplan-order merged

## Findings

- on master, `wp patch add 0000` took the newest dated workplan, and
  its refusal named a workplan the user never named (0000)
- reject and drop each take a patch away, one applied and one not, and
  the loop needs only one of them; drop needs a confirmation on the
  page (0001)
- the classifier adds a prompt, three config keys and four tests, and
  the rules decide every case it may decide (0002)
- the page says "Add patch" where the dialog says "Use reply"; the
  0.7.0 changelog misses a break; BACKLOG.md holds a done item (0003)

## Decisions

1. Each protocol command runs in a scope that commands.py sets on the
   registry: plans.named_only. Within it, off a workplan branch,
   current_workplan refuses: "on <branch>, a command that writes needs
   the workplan's id". The check, the hooks and the action all run in
   it. Reading commands, `--show` and `--prompt` keep the guess.
2. `patch reject` takes an applied patch out of the tree and the
   index, then deletes output.patch and COMMIT_MSG; an unapplied patch
   is deleted. The task returns to refinement. A stale task's next
   step is `patch reject NNNN && patch gen NNNN`.
3. `patch drop` and its route go. The page offers Reject, with no
   confirmation, wherever a patch exists: waiting, stale, development
   and testing.
4. route.decide returns rev, branch, action and targets. route.classifier,
   route.model, route.timeout, WORKPLAN_ROUTE_CLASSIFIER,
   WORKPLAN_ROUTE_MODEL and prompts/route.md go.
5. The 0.7.0 section of CHANGELOG.md gains a Breaking entry by hand.
6. Each of 0000, 0001 and 0002 carries a Breaking trailer.

## Tasks

0000  A command that writes names its workplan
0001  patch reject takes in patch drop
0002  Routing by the rules alone
0003  The page's reply button, BACKLOG.md and CHANGELOG.md

## Dropped
