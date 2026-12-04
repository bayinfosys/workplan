# Replies and NOTES.md in PROTOCOL.md

PROTOCOL.md specifies the task reply and the patch reply, and NOTES.md
holds the output of a failed check for the next attempt.

Effects:

- PROTOCOL.md section 3 has Replies: the task reply, its
  `===== <path> =====` headers and the paths allowed, with a two-task
  example; the patch reply, its commit message line and its diff, with
  an example
- section 12's `wp task add` and `wp patch add` refer to Replies
- section 3's NOTES.md: review questions about the task and their
  answers, and the output of a failed check, written by hand after
  `patch reject`; `patch gen` reads NOTES.md on its next attempt
- section 6, step 3: the failure is recorded in NOTES.md, beside
  adjusting TASK.md or BREAKDOWN.md, before the patch is produced
  again
- a test reads both examples from PROTOCOL.md and parses them with
  parse_files and parse_patch

Depends: none
Change: docs
Audience: users
