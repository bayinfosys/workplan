# Document model and Backlog edits in BACKLOG.md

Two items describe one module for the Markdown documents, with a
schema for each kind, and the backlog commands built on it; Ops
modules takes documents.py from it.

Effects:

- Document model: documents.py, standard library only; parse into
  blocks with line spans; a dataclass for each kind as its schema;
  reads what PROTOCOL.md allows; first, the sixteen readers and
  writers replaced with no change of behaviour, a round-trip test and
  the line count before and after; `wp check`; `wp fmt`, chosen in
  config.toml; WORKPLAN.md edits keep the title and the task lines;
  fences in PROTOCOL.md section 1; the API's shapes; mdformat as
  weighed; an open bullet on moving task lines by edit
- Backlog edits: `wp backlog add`, `edit` and `drop`, each committed;
  the Backlog page's Add, Edit and Drop; PROTOCOL.md's git steps; an
  open bullet on the branch they commit to; Depends: document-model
- Ops modules: its documents.py bullet names document-model, and its
  Depends adds document-model
- no other item changes; every Depends name resolves to an item; the
  file is ASCII

Depends: 0000
Change: docs
Audience: internal
