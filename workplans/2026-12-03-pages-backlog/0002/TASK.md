# Issue items in BACKLOG.md

The issue work agreed in discussion is in BACKLOG.md as items, with
an Issues page that looks and behaves like the Backlog page.

Effects:

- Issue protocol: workplans/issues/<id>/ with ISSUE.md, RESOLVED.md
  and evidence; `issues` reserved; ISSUE.md's lines and sections,
  never edited once reported; RESOLVED.md's resolutions; the states
  open, taken and resolved; references from the root; the reply
  format with `--reply` as a format; the protocol version apart from
  the package's
- Reply format: src/workplan/reply.py with round-trip tests;
  `patch add NNNN --reply [FILE]`; Depends: issue-protocol
- Issue commands: `issue add`, `issue add --reply`, `issue list`,
  `issue show`, `issue resolve`; the open question on evidence that
  arrives after the report; Depends: issue-protocol, reply-format
- Context build: `wp context build ID [--reply]`; references from the
  root and into workplans/issues/; `task gen` and `patch gen` build
  their context through it; GETTING_STARTED.md's chat round trip;
  Depends: issue-protocol, reply-format
- Issues page: an Issues view in the page's header, a card per issue
  as the Backlog page has per item, read-only, filtered by state and
  by text; Depends: issue-commands, item-commands
- Gen prompts: the context bullet removed; Depends: context-build
- no other item changes; every Depends name resolves to an item

Depends: 0001
Change: docs
Audience: internal
