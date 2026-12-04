# Workplan 2026-12-04-reject-fix: reject fix

## Goal

`patch reject`, `patch drop` and `patch apply` refuse a task whose
patch is committed, name its commit, and leave the tree and the index
unchanged; `patch accept` names any staged path it commits that the
patch does not hold.

## Context

- reported from wardmap 84ed847, on 0.5.0, reproduced on master
  9091b52: `wp patch reject NNNN` on an accepted task prints
  "rejected" and exits 0, and stages the reverse of its patch; the
  next `wp patch accept` commits that revert under the next task's
  message, and the first task still reads `complete`
- src/workplan/ops.py: `reject` and `drop_patch` check only
  `patch_applied`; `drop_patch` points to reject for a committed
  patch; `apply` says "already applied"; `accept` refuses `merged`
  and `complete` through `state`
- src/workplan/plans.py: `patch_applied` is `git apply --cached -R
  --check` or `git apply -R --check`; both hold when the patch is in
  HEAD and nothing is staged
- the reporter relies on accept committing the whole index: after
  `wp patch apply`, a build writes files from the patch, they are
  staged, and accept commits them with it
- PROTOCOL.md section 12: `wp patch apply`, `wp patch accept`,
  `wp patch reject`, `wp patch drop`
- tests/test_fixes.py: Guards, with `ready()` accepting 0000

## Findings

- `state` gives `complete` or `merged` before it looks at the patch,
  so a check on `state` first separates a committed patch from a
  staged one with no change to `patch_applied` (0000)
- the commit accept makes holds whatever is staged; a path the patch
  does not hold reaches the task's commit without a word (0001)
- the reporter also asks to undo an accepted task whose commit is
  still local (0002)

## Decisions

1. `apply`, `reject` and `drop_patch` call one check before anything
   else: a task that is `complete` or `merged` is refused with
   "<id> is <state>: <commit>", the message accept already gives;
   accept uses the same check.
2. `patch_applied` is unchanged.
3. Accept still commits the whole index. It names each staged path
   outside the patch, the task's directory and WORKPLAN.md, and
   refuses none; `--json` carries them as `also`.
4. PROTOCOL.md gives the refusals in the four commands' sections, and
   says accept commits the whole index.
5. Undoing an accepted task goes to BACKLOG.md as Unaccept; it is not
   built here.
6. A release follows this workplan: master also holds the loops
   features, so it is 0.6.0.

## Tasks

0000  Refuse apply, reject and drop on a committed task
0001  Accept names staged paths outside the patch
0002  Unaccept in BACKLOG.md

## Dropped
