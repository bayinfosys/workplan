# The reply module

src/workplan/reply.py reads and writes the reply format, and
agent.py and commands.py use it.

Effects:

- reply.py: FILE_HEADER; the files written as one stream; the files
  parsed back; the commit line and diff parsed; a reply read from a
  file, standard input or a request
- agent.context, parse_files, parse_patch and commands.read_reply
  move there or call it; their behaviour is unchanged
- tests/test_reply.py: files written and parsed back are the same
  files; a patch reply in each form the prompts allow; no repository

Depends: none
Change: refactor
Audience: developers
