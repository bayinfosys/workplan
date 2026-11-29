# Workplan 2026-11-29-command-protocol-backlog: command protocol backlog

## Goal

BACKLOG.md holds one Command protocol item in place of Command
responses and Check and act: each command declared as a function, a
response dataclass and, for a protocol command, a check, with contract
tests from one loop over the registry, and no dependency added.

## Context

- workplans/BACKLOG.md: Command responses names a pydantic model per
  command and pydantic as a dependency; Check and act depends on it;
  Ops modules depends on check-and-act; Documents for people and
  agents depends on command-responses
- measured import cost per `wp` call, against 116 ms for
  `wp --version`: dataclasses and json +21 ms, msgspec +25 ms,
  pydantic +52 ms, and +145 ms with one model defined and dumped
- src/workplan/registry.py reads each command's parameters from its
  annotations; protocol commands take `ready`

## Findings

- the two items change every command's declaration, and done apart
  would touch each command twice (0000)
- pydantic would more than double the start-up of each `wp` call;
  the standard library covers the declared shape, the runtime check
  and the schema (0000)

## Decisions

1. Command protocol replaces Command responses and Check and act, at
   the place of Command responses.
2. Responses are stdlib dataclasses; the response type is the
   function's return annotation; no dependency is added.
3. `ready` becomes `check`, which returns a plan.
4. The contract tests are a subtest per command over
   registry.commands, with a table of one minimal call per command.
5. Ops modules and Documents for people and agents depend on
   command-protocol.

## Tasks

0000  Command protocol item in BACKLOG.md

## Dropped
