# Review page and Context curation in BACKLOG.md

The Review page item is rewritten as agreed, and a Context curation
item is added at the end of workplans/BACKLOG.md.

Effects:

- Review page: the left rail of backlog, current and merged workplans
  in merge order; WORKPLAN.md; the task cards; the diff, the patch in
  development and review and the task's commit once accepted; a
  merged workplan's tasks and squash diff; `wp show ID --diff`; the
  rail and the diff column collapse and expand; the board secondary
  or gone; Depends: workplan-order
- Context curation: `wp context NAME|ID`; curated text in the tree;
  a `Context:` trailer of paths and URLs; the archive to decide among
  workplans/context/<name>/, refs/workplan/context/<name>, and Git
  LFS; refinement prompts, a reply format for items, `wp discuss` and
  a Discuss panel; Depends: item-commands, gen-prompts
- no other item changes; both trailer blocks parse with
  `git interpret-trailers --parse`

Depends: none
Change: docs
Audience: internal
