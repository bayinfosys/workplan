# Workplan

A git-native tool for planning, dispatching and reviewing work, for
AI-assisted development with human oversight.

[Site](https://workplan.bayis.co.uk) |
[PyPI](https://pypi.org/project/workplan/) |
[GitHub](https://github.com/bayinfosys/workplan) |
[Board](https://workplan.bayis.co.uk/board/?host=github.com&repo=bayinfosys/workplan)

![The Board: one workplan's tasks by state](https://raw.githubusercontent.com/bayinfosys/workplan/master/docs/images/board.png)

A unit of work starts as an item in the backlog. Once accepted, the
item is promoted to a workplan, broken down into tasks, and completed
by patch submissions. Each patch is a diff against the workplan's
branch, forked from the parent branch when the workplan starts, and is
reviewed before it is committed. Each step - workplan definition, task
identification and patch creation - can be done by a person, by an AI,
or by any combination of the two: "manual", "semi-automatic" or
"full-auto".

The state of the project and its work is held in the repository's git
history, as [PROTOCOL.md](PROTOCOL.md) describes. The Python package
implements the protocol; a repository can follow the protocol without
it. Any repository that follows the protocol can be reviewed with the
workplan UI, and any public GitHub repository that follows it can be
viewed in the browser with nothing installed:
[workplan's own board](https://workplan.bayis.co.uk/board/?host=github.com&repo=bayinfosys/workplan).

[![workplan's board: its backlog, the workplans in progress and those merged](https://raw.githubusercontent.com/bayinfosys/workplan/master/workplans/board.svg)](https://workplan.bayis.co.uk/board/?host=github.com&repo=bayinfosys/workplan)

This tool supports decentralised, AI-assisted teamwork by building on
git. It adds a protocol defining the steps and how people and agents
take part in them, and nothing else.

## Install

```bash
pipx install workplan
```

Python 3.11 or later and git. No other dependencies. It runs on
Linux; the hooks and dispatch.sh need a POSIX shell.

The command is `wp`; `workplan` is its full name, for use where
WP-CLI, the WordPress command line, also installs `wp`.

## Try it

```bash
git clone https://github.com/bayinfosys/workplan && cd workplan
wp serve                                # prints the page's address
```

The page shows this repository's workplans: the Review view, the Board
and the Backlog. [GETTING_STARTED.md](GETTING_STARTED.md) then runs a
first workplan, by hand and with an agent.

![The Review view: a workplan, its tasks and a staged patch](https://raw.githubusercontent.com/bayinfosys/workplan/master/docs/images/review.png)

![The Backlog view: the items of BACKLOG.md](https://raw.githubusercontent.com/bayinfosys/workplan/master/docs/images/backlog.png)

## Documents

- [GETTING_STARTED.md](GETTING_STARTED.md): a first workplan
- [PROTOCOL.md](PROTOCOL.md): the files, states and git steps
- [REFERENCE.md](REFERENCE.md): commands, configuration, hooks, agents
  and the page
- [CHANGELOG.md](CHANGELOG.md)

## Licence

MIT. See [LICENSE](LICENSE).
