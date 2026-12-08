# Workplan 2026-12-08-launch: launch

README.md introduces workplan with screenshots and the board link, the
command reference moves to REFERENCE.md, template placeholders stay out
of the history, and the protocol states its own version.

## Goal

A visitor to the repository, PyPI or the site reads what workplan is,
sees the page and tries it; a first workplan leaves no placeholder in
the parent branch's history.

## Context

- README.md: 594 lines: an introduction, Install, Getting started,
  then Commands to Removing workplan, and Licence; the site builds it
  as its home page, and PyPI shows it as the long description
  (pyproject.toml, readme)
- PROTOCOL.md names README.md for usage: the opening (its usage),
  section 5 (the pre-merge and pre-release hooks), section 12 (the
  supporting commands, hooks, Changelog) and wp task gen and wp patch
  gen (Agents); its other mentions of README.md are examples and the
  workplans/ layout
- GETTING_STARTED.md ends: the commands and their options are in
  README.md
- src/workplan/templates/project/config.toml names the workplan README
  twice, for Configuration and for Hooks
- PROTOCOL.md opens "Version 0.3 ... Its version follows the minor
  version of the `workplan` package"; twelve workplans have changed
  PROTOCOL.md since 0.3 was set by 2026-11-26-protocol
- src/workplan/plans.py: trailers() reads a document's trailer block
  with git interpret-trailers and trailer() its first value of a key;
  ops.squash_message adds BREAKING-CHANGE from the Breaking trailer,
  ops.changelog reads Change, Audience and Breaking, and show and
  status return the trailers to the page
- src/workplan/templates/documents/TASK.md: the values of Change,
  Audience and Breaking are placeholders such as
  `<users | developers | internal>`; `task add -m` skips the editor
  and keeps them
- the screenshots, from the maintainer, 3200 px wide: the Board of
  2026-12-05-fast-tests, the Review view with 0002's patch, and
  the Backlog view
- raw.githubusercontent.com serves a file on master to GitHub, PyPI
  and the site alike; the site's build copies the documents only

## Findings

- GETTING_STARTED.md's first workplan, run as written, puts
  `BREAKING-CHANGE: <what breaks, in a sentence; or remove this line>`
  in the squash commit, and `wp changelog` lists it under Breaking
  (0000)
- README.md opens on the command reference; the board, the GitHub
  provider and a picture of the page come after it, or not at all
  (0001)
- PROTOCOL.md ties its version to the package's, and has stayed at 0.3
  through twelve changes (0002)

## Decisions

1. A trailer value that is a whole template placeholder, `<...>`, is
   absent. plans.trailers() leaves it out, so the squash message, the
   changelog and the page all read it so.
2. README.md: the maintainer's introduction, the Board screenshot,
   Install, Try it with the Review and Backlog screenshots, Documents
   and Licence. Commands to Removing workplan move to REFERENCE.md
   unchanged.
3. The screenshots are docs/images/board.png, review.png and
   backlog.png, 1600 px wide with 256 colours; README.md links them by
   absolute URL on raw.githubusercontent.com.
4. The protocol is 0.4. Its version is its own, and changes with a file
   format, a state or a command's git steps.
5. The site builds REFERENCE.md in a workplan of workplan-web; this
   workplan changes nothing there.

## Tasks

0000  Placeholder trailers are absent
0001  README.md introduces; REFERENCE.md holds the reference
0002  The protocol's own version
0003  Quitting the pager is not a failure

## Dropped
