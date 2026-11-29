# Command protocol item in BACKLOG.md

One Command protocol item replaces Command responses and Check and act
in workplans/BACKLOG.md, and the items that depended on them depend on
it.

Effects:

- Command protocol, where Command responses stood: a response
  dataclass per command on a base `Response` with workplan, task,
  commit, tag and next; the return annotation as the response type;
  `check` returning a plan; Registry.call checking the result's type
  and fields; `--show` on every protocol command; a schema generator
  and `wp schema`; the contract tests over registry.commands with a
  table of minimal calls; the standard library only, with mypy or
  pyright in CI; tasks by area
- Command responses and Check and act are removed
- Ops modules and Documents for people and agents: Depends:
  command-protocol; each parses with `git interpret-trailers --parse`
- no other item changes

Depends: none
Change: docs
Audience: internal
