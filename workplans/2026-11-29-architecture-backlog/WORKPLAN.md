# Workplan 2026-11-29-architecture-backlog: architecture backlog

## Goal

BACKLOG.md holds the architecture and documentation work agreed in
review, as items in the item format: command responses, check and
act, ops modules, routing in the package, fast tests, documents for
people and agents, and names.

## Context

- workplans/BACKLOG.md: Provenance, Item commands, Gen workplan, Gen
  prompts, Prompt log, Review page, Workplan order, Self-hosted loop,
  Examples, Animation, Hosted board, Unwind, Current workplan,
  Program name
- src/workplan/ops.py, 758 lines, in sections: init and plan, status
  and documents, patches, merge, publish and release, changelog;
  apply, diff, accept, reject and commit_paths return strings, the
  other operations dicts
- merge runs ready_to_merge and merge_check; release runs
  release_log and release_check; the registry runs them as `ready`
  and the operations run them again
- src/workplan/plans.py mixes the parsing of documents with
  repository queries
- `wp install` writes git's post-commit and post-merge hooks, which
  run `workplan route --dispatch`; every protocol command now has
  pre and post hooks in the registry
- the suite takes about 95 s; every test runs `python -m workplan`
  and git in a temporary repository; no module takes over 22 s
- README.md is overview, reference and how-to in one file; agents
  read workplans/PRINCIPLES.md
- the code takes `master` 43 times and `parent` 26 times for the
  parent branch; messages name `workplan` commands

## Findings

- the results of the commands have no declared shape (0000)
- checks are run twice, and only merge and release have them (0000)
- ops.py and plans.py each hold several concerns (0000)
- routing depends on git hooks written under .git (0000)
- the suite is slow for a pre-merge hook (0000)
- the documents have no reference an agent can read as data (0000)

## Decisions

1. Seven items join BACKLOG.md, after Program name: Command
   responses, Check and act, Ops modules, Routing in the package,
   Fast tests, Documents for people and agents, Names.
2. Command responses names pydantic as the package's one dependency;
   the item records it, and the workplan for it settles it.
3. Ops modules group by noun, as the commands do.
4. Running the tests twice, before merge and before release, stays.
5. The existing items are unchanged.

## Tasks

0000  Architecture and documentation items in BACKLOG.md

## Dropped
