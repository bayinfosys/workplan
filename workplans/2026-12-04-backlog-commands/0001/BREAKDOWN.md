# Breakdown

1. Template: $context in place of the Context placeholder;
   CONTEXT_PLACEHOLDER in ops.py beside GOAL_PLACEHOLDER.
2. ops.plan takes item; reads it, fills goal and context, removes
   its text from BACKLOG.md and commits both paths.
3. commands.py: `--backlog` on cmd_new_workplan; NAME optional.
4. PROTOCOL.md's `wp new`; tests in tests/test_backlog.py and
   test_by_hand.py.
