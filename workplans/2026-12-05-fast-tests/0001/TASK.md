# The server and the model client load on use

wp loads serve and llm only in the commands that use them.

Effects:

- commands.py imports serve inside cmd_serve
- agent.py and route.py import llm where they call llm.chat
- test_startup.py: `import workplan.commands` loads no workplan.llm,
  workplan.serve, urllib.request or http.server

Depends: 0000
Change: refactor
Audience: developers
