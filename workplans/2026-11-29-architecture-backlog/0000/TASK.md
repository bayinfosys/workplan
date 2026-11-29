# Architecture and documentation items in BACKLOG.md

Seven items join workplans/BACKLOG.md after Program name, in the item
format.

Effects:

- Command responses: a pydantic `<Command>Response` per command with
  the shared fields workplan, task, commit, tag and next; ops return
  them; the registry renders and serialises them; `wp schema`;
  pydantic as the one dependency
- Check and act: check(arguments) returns a plan, act(plan) the
  response; the merge and release checks run once; `--show` on any
  protocol command; Depends: command-responses
- Ops modules: src/workplan/ops/ by noun; documents.py of pure
  functions; plans.py keeps the repository; Depends: check-and-act
- Routing in the package: route.dispatch after each protocol
  command's post hook, in the background; `wp install` and its git
  hooks removed; a commit by hand routed with `wp route --dispatch`
- Fast tests: modules in parallel, the CLI in-process, documents.py
  tests with no repository; Depends: ops-modules
- Documents for people and agents: README.md, GETTING_STARTED.md,
  REFERENCE.md generated from the registry, docs/ how-to pages,
  AGENTS.md, `wp help --json`, PROTOCOL.md; Depends:
  command-responses
- Names: parent in place of master in the code; `wp` in messages
- the existing items are unchanged; each Depends trailer parses with
  `git interpret-trailers --parse`

Depends: none
Change: docs
Audience: internal
