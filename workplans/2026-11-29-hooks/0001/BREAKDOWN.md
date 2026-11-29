# Breakdown

1. ops.merge_check, and merge without the test command.
2. ops.release_log and release_check, and release without it.
3. Remove run_tests, "tested", and their rendering.
4. Declare ready on merge and release in commands.py.
5. Remove test.command from config.py, the template and this
   repository's config; set the two hooks.
6. Rewrite the merge and release tests for the hooks.
7. README.md, PROTOCOL.md and BACKLOG.md.
8. grep for test.command; run the suite.
