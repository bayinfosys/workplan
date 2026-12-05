# Workplan 2026-12-05-reply-format: reply format

A refactoring and a command change: one module reads and writes the
reply format, and `--prompt` and `--reply` are formats on the gen
commands, alike in the CLI and the API.

## Goal

`--prompt` writes one stream for a chat: the instructions and the
files they name. `--reply` reads one stream back: files under their
path lines, or a commit message line and a diff. Each gen command
takes the agent, `--prompt` or `--reply`, and the page calls the same
route with the same option.

## Context

- From the backlog item: src/workplan/reply.py holds FILE_HEADER,
  the block writer in `agent.context()` and `commands.read_reply`,
  with round-trip tests; reuse, modularity and testability go in the
  Decisions
- src/workplan/agent.py: FILE_HEADER, context(), parse_files,
  parse_patch, add_tasks, add_patch, keep_patch, prompt
- src/workplan/commands.py: read_reply; cmd_gen_task (`--prompt`),
  cmd_add_task (`--reply`), cmd_gen_patch (`--prompt`), cmd_add_patch
  (FILE)
- src/workplan/web/: api.js (genTaskPrompt, addTaskReply,
  genPatchPrompt, addPatch); app.js and review.js call them
- PROTOCOL.md section 3, Replies; section 12, `wp task add`,
  `wp task gen`, `wp patch add`, `wp patch gen`
- README.md: the command tables, The loops; GETTING_STARTED.md: the
  first workplan by hand
- tests/test_protocol.py lists the protocol commands; tests/test_llm.py
  checks the message that names `task add --reply` and `patch add`

## Findings

- the reply format is written in agent.context() and read in
  agent.parse_files, agent.parse_patch and commands.read_reply: four
  places for one format (0000)
- a chat round trip uses two verbs: `gen --prompt` out, `add --reply`
  or `patch add FILE` back; the page's Copy prompt and Paste reply
  call two routes (0001)

## Decisions

1. reply.py reads and writes the format: the path line, the files
   written as one stream, the files parsed back, the commit line and
   diff parsed, and a reply read from a file, standard input or a
   request. agent.py and commands.py import it. Its tests are round
   trips with no repository.
2. `--prompt` and `--reply` are formats. On `task gen` and `patch
   gen`, the configured agent, `--prompt` and `--reply FILE` are the
   three sources; one at a time. `--reply` with no FILE, or `-`,
   reads standard input.
3. `task add --reply` and `patch add` go. `task add TITLE` stays for
   one task by hand. The post-patch-add hook goes with its command.
4. The API: the gen route takes `{"prompt": true}` or `{"reply":
   text}`; the page's Copy prompt and Paste reply call it.
5. `wp new NAME --reply` stays; `wp new NAME --prompt` waits for Gen
   workplan.
6. The item's Depends on issue-protocol is not needed: the format
   exists, and the issue commands use this module later.

## Tasks

0000  The reply module
0001  --reply on the gen commands
0002  The round trip in the documents

## Dropped
