# Ref store, Context curation and Item scores in BACKLOG.md

workplans/BACKLOG.md holds a Ref store item and an Item scores item,
and its Context curation item is rewritten around problem contexts
stored in refs, as decided in WORKPLAN.md.

Effects:

- Ref store, new, before Context curation: the store's model (a ref
  prefix is a store, a ref a key, a commit holding a tree of files the
  value, its subject and trailers the metadata); put, get by name or
  commit hash, list from the commits alone, delete, compare-and-swap
  through update-ref's old value, history by parent links when asked;
  fetch and push by explicit refspec with nothing written to
  .git/config; publish pushes the stores in a push of its own after
  the branch, without --atomic where the host lacks it; an orphan
  branch as the fallback for a host that refuses custom refs; the
  first task verifies refs/workplan/ on GitHub, GitLab with a
  commit-message push rule, and Codeberg; one trailers atom per
  for-each-ref format, for git 2.43; no trailer block, since it
  depends on no item
- Context curation, rewritten: a context is a problem, apart from
  items; the three places, with the manifest at
  workplans/contexts/<name>.md; refs/workplan/contexts/; references to
  data outside git as a URI, the query that reproduces the figure and
  a digest of the result; pinned hashes; `wp context get NAME...` and
  `wp context fetch [NAME]`; `wp context add --reply FILE` from any
  source; a cost and placement report that refuses nothing, with the
  host file limits; no personal data, and deletion not purging a
  host's copies; retiring apart from deleting; refinement prompts that
  propose items as replies, `wp discuss` and a Discuss panel; Depends:
  ref-store, item-commands, gen-prompts
- Item scores, new, after Context curation: Impact on a context,
  written by the maintainer; problem confidence from the kinds and
  number of a context's references, weighted by the date of the
  newest; the evidence kinds; Clarity on an item, written by the
  maintainer; the score as impact times confidence, with clarity
  beside it; the appetite in config.toml, drawn as a line by
  `wp item list`, the board and the site; scores inform and refuse
  nothing; Depends: context-curation, item-commands
- no other item changes; the trailer blocks of Context curation and
  Item scores parse with `git interpret-trailers --parse`; the file
  is ASCII

Depends: none
Change: docs
Audience: internal
