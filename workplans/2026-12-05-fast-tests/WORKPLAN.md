# Workplan 2026-12-05-fast-tests: fast tests

A speed-up with one fix: each command starts in less time, the test
modules run in parallel, and a hook that ignores its input no longer
ends wp with SIGPIPE.

## Goal

The suite runs in a fraction of its time.

## Context

From the backlog item:

- the test modules run in parallel
- most tests call the CLI in-process; a few end-to-end tests keep a
  subprocess
- the documents.py tests need no repository

Depends: ops-modules

- the suite: 155 tests, 85 s, one process; 578 wp subprocesses
- one wp subprocess: Python start-up 13 ms; importing
  workplan.commands 78 ms, of which importlib.metadata is 44 ms and
  urllib, http and email 26 ms; one git command 1 ms
- src/workplan/__init__.py reads the version with
  importlib.metadata; pyproject.toml configures setuptools-scm
- commands.py imports serve, and agent.py and route.py import llm, at
  the top
- hooks.run passes a hook's input through a pipe; cli.main restores
  the default SIGPIPE handler
- workplans/config.toml, README Development and the CI workflow run
  `python -m unittest discover -s tests`

## Findings

- every wp process pays 44 ms for importlib.metadata to read its
  version (0000)
- every wp process loads the HTTP server and the model client, which
  serve and the agents alone use (0001)
- a hook that exits before reading its input ends wp with SIGPIPE,
  with no error and no output; under parallel load the hook tests
  fail this way (0002)
- the modules run one after another on one CPU (0003)

## Decisions

1. setuptools-scm writes src/workplan/_version.py when the package is
   built or installed; importlib.metadata stays the fallback for a
   source tree never installed.
2. serve and llm are imported inside the functions that use them.
3. A hook's input comes from a temporary file.
4. tests/parallel.py runs each module in its own process, as many at
   once as there are CPUs; the hooks, README and CI use it.
5. The in-process CLI waits for ops-modules, and the documents.py
   bullet goes with it: both return to BACKLOG.md as "In-process
   tests", depending on ops-modules.

## Tasks

0000  The version from _version.py
0001  The server and the model client load on use
0002  Hook input from a file
0003  The parallel runner

## Dropped
