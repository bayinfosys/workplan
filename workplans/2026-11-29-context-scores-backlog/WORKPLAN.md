# Workplan 2026-11-29-context-scores-backlog: context and scores backlog

## Goal

BACKLOG.md records how problems are gathered as contexts with their
evidence, stored in git refs, and how items are scored from them to
keep work focused on need; PRINCIPLES.md holds that scores inform and
work is a human choice; the READMEs describe BACKLOG.md and this
repository's workplans/ as they stand.

## Context

- workplans/BACKLOG.md: Context curation, added by
  2026-11-29-review-context-backlog with the archive's storage left to
  decide; Item commands; Gen prompts; Self-hosted loop
- workplans/PRINCIPLES.md: the principles every task and review holds
  to
- workplans/README.md and src/workplan/templates/project/README.md
  line 9: "candidate workplans, in order of priority"
- PROTOCOL.md section 3 and the BACKLOG.md template: "The order of the
  items carries no meaning", decided in 2026-11-28-docs-references/0004
- README.md, the paragraph on the workplan's commands: "`new`,
  `list`, `show`, `edit` and `merge`; `new` and `merge` are the two
  that change branches"
- this repository's workplans/ has no dispatch.sh; config.toml sets
  `dispatch = ""`; workplans/README.md lists dispatch.sh
- the record from 2026-11-23 to 2026-11-29: six releases (v0.1.0 to
  v0.5.0), 27 workplans, 21 backlog items, much of the backlog raised
  in review chats
- git behaviour, tested against a local bare remote: a push to
  refs/workplan/contexts/<name> succeeds; a fresh clone does not fetch
  it; `ls-remote` lists it; an explicit refspec fetches it;
  `update-ref` with an old value refuses a stale write;
  `update-ref --stdin` updates several refs in one transaction; a ref
  may point at a blob
- git 2.43: two `%(trailers:key=...)` atoms in one `for-each-ref`
  format return the same values; `git log` handles them correctly
- hosts: GitHub refuses only branch and tag names starting refs/ and
  reserves refs/pull/; GitLab rejects pushes to its hidden refs
  (refs/merge-requests/, refs/keep-around/, refs/environments/,
  refs/pipelines/) and applies commit-message push rules to custom
  refs; Gitea and Forgejo accept non-standard refs; Bitbucket Data
  Center guards refs/pull-requests/; Azure DevOps has no atomic push;
  Azure DevOps, Bitbucket Cloud and AWS CodeCommit are untested
- GitHub warns on files above 50 MB and refuses files above 100 MB

## Findings

- AI-assisted work meets no cost that limits it, and with no usage
  data or feedback there is no record of need to choose work by
  (0000, 0001)
- the Context curation item leaves storage open, and holds no record
  of problems apart from their solutions (0000)
- workplans/README.md and the init template's README.md say BACKLOG.md
  is in order of priority, against PROTOCOL.md (0002)
- README.md lists five of the workplan's bare verbs and says two
  commands change branches, where it means the checked-out branch
  (0002)
- workplans/README.md lists dispatch.sh, which this repository does
  not have (0002)

## Decisions

1. A context is a problem with its evidence, kept apart from items,
   which are solutions; an item names the contexts it answers, and a
   context can support several items.
2. A context lives in up to three places: a manifest in the tree at
   workplans/contexts/<name>.md; files git handles well as a commit
   under refs/workplan/contexts/<name>; data lakes, databases and
   large logs outside git, as references.
3. The refs are a general store of named entries in git, of which
   contexts are one instance: a ref prefix is a store, a ref a key, a
   commit holding a tree of files the value.
4. Evidence is pinned by commit hash; a context named without a hash
   means its latest version.
5. Scores inform the maintainer; no command refuses work by score.
   The appetite is a threshold drawn as a line in the item list.
6. A score is impact, which the maintainer writes, times problem
   confidence, computed from the kinds and number of a context's
   references; solution clarity, on the item, is shown beside it.
7. No personal data goes into the tree or the refs; deleting a ref
   does not purge a host's copies.
8. BACKLOG.md's order carries no meaning, as PROTOCOL.md says; the
   READMEs follow it.

## Tasks

0000  Ref store, Context curation and Item scores in BACKLOG.md
0001  Scores inform in PRINCIPLES.md
0002  BACKLOG.md order and the workplan's commands in the READMEs

## Dropped
