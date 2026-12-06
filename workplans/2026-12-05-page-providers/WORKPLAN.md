# Workplan 2026-12-05-page-providers: page providers

The page reads through a provider chosen by its address: wp serve on
localhost, or a public GitHub repository read in the browser.

## Goal

One page, with one provider interface, shows a project from wp serve or
from a public repository on github.com.

## Context

- src/workplan/web/api.js: one function per command the page uses,
  each calling wp serve's route; the token comes from the address
- src/workplan/web/app.js and review.js call api.js; the controls that
  write follow each workplan's editable flag, except New workplan and
  Start; refresh runs every 5 s; api.token gates loading
- src/workplan/web/index.html loads /app.css, /api.js, /review.js and
  /app.js by absolute path
- src/workplan/serve.py serves a fixed map of page files
- PROTOCOL.md section 7: patches are working files, so a remote shows
  only unspecified, refinement, complete, merged and dropped
- GitHub without a token: api.github.com and raw.githubusercontent.com
  answer browser requests; the API allows 60 calls an hour from one
  address and raw files are not counted
- the examples: bayinfosys/workplan, bayinfosys/wardmap (one open
  workplan) and bayinfosys/marigold

## Findings

- the page has one provider, wp serve, and assumes it in api.token,
  the refresh and the notices (0000)
- nothing reads a repository the page is not served from (0001)

## Decisions

1. api.js reads host (default localhost), repo and branch from the
   address and makes one provider; every view uses it.
2. Every provider has the same members and shapes. A field a provider
   cannot know is null; [] and "" mean none. The writes reject when
   capabilities.write is false, and the views hide them.
3. capabilities: write, refresh (ms, or 0 for none) and states, the
   columns the Board shows.
4. The GitHub provider reads only what PROTOCOL.md defines as text:
   the task lines of WORKPLAN.md, task id lines in commit messages,
   which TASK.md files exist and the items of BACKLOG.md. Goals,
   effects, trailers and depends are null: no second implementation
   of the library's parsers.
5. No tokens. A private repository is read by cloning it and running
   wp serve.
6. Replies named by a commit are kept in sessionStorage; nothing else
   is cached.
7. The page files load by relative path, so the site can serve them
   under any path.

## Tasks

0000  The provider interface and the local provider
0001  The GitHub provider
0002  The repository in the header
0003  Older history in the GitHub provider
0004  Providers in the documents and the backlog

## Dropped
