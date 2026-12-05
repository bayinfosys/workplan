# The parallel runner

tests/parallel.py runs the test modules in parallel.

Effects:

- tests/parallel.py [-j N] [MODULE ...]: each module as `python -m
  unittest` in its own process, -j at once, default the CPU count; one
  line per module, a failed module's output whole, then a summary;
  exit 1 on a failure
- workplans/config.toml: pre-merge, pre-release and post-patch-apply
  run it
- README Development and the CI workflow run it
- BACKLOG.md: "In-process tests", the item's remaining bullets,
  depending on ops-modules

Depends: 0002
Change: test
Audience: developers
