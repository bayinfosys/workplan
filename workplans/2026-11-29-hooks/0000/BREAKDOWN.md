# Breakdown

1. Add `ready`, the hook runner, the call order and hook_names to the
   registry.
2. Write src/workplan/hooks.py.
3. Add run_hook to commands.py and set registry.hooks.
4. Add the hooks table and its variables to config.py and the init
   template.
5. Write tests/test_hooks.py and the registry test.
6. README.md's Hooks section and Configuration row; PROTOCOL.md's
   sentence.
7. Run the suite.
