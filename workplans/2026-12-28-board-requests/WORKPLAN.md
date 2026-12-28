# Workplan 2026-12-28-board-requests: board requests

The page sends GitHub few requests, stops when GitHub limits it, and
shows each reply as it arrives.

## Goal

The board of a public repository opens with a fixed number of requests,
whatever the number of tasks. A limited or failed request is reported
as an error, nothing more is sent to a limited host until the limit
ends, and the page keeps what it has already read.

## Context

- src/workplan/web/github.js: get() calls api.github.com; raw() reads
  files from raw.githubusercontent.com, at addresses that name a commit
- src/workplan/web/app.js: refresh() reads listWorkplan, listTask,
  showWorkplan and listBacklog in turn, and renders once at the end
- GitHub limits requests without a token by address: 60 an hour for the
  API, and an unpublished number for raw files, answered with 429
- of the 134 tasks in this repository, 131 have the same title in
  WORKPLAN.md as in TASK.md; 124 have the same text in their commit
  line

## Findings

- a 429 from the API without x-ratelimit-remaining: 0 is not reported
  as a limit; raw() returns null for every failure, so a limited file
  shows as empty and an empty WORKPLAN.md stays in memory; the page
  goes on sending (0000)
- opening a workplan reads every TASK.md, in parallel, for its title
  line; WORKPLAN.md, already read, holds a title for each task (0001)
- raw files are read again on each use, and a task's three documents
  are requested whether or not they exist (0002)
- without branch in the address, one API call reads the name of the
  default branch, which the commit list uses when none is named (0003)
- nothing is drawn until the last reply; a failed backlog read shows as
  0 items; a slow reply for one workplan can be drawn under another
  selected since (0004)

## Decisions

1. A limit is kept per host, in memory and in sessionStorage, so
   reloading the page does not send more. It ends at retry-after, else
   at x-ratelimit-reset when no calls remain, else after 60 seconds.
   Nothing is retried on a timer: the next use of the page after the
   limit sends again.
2. Titles come from WORKPLAN.md, which the page reads in any case and
   which matches TASK.md more often than the commit lines do. State and
   commit still come from the commit messages.
3. No queue: with 0001 and 0002 no step sends a batch of requests.
4. The provider interface is unchanged. Providers return promises of
   data; only the views touch the page.
5. A refresh of a workplan already shown draws once, as before, so the
   localhost page does not redraw more often.

## Tasks

0000  Stop at a rate limit, and report failed reads
0001  Task titles from WORKPLAN.md
0002  Keep raw files, and read only those that exist
0003  The default branch without a call
0004  Draw each reply as it arrives, and keep what was read

## Dropped
