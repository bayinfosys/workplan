# test.command becomes the pre-merge and pre-release hooks

merge and release lose their test command; they declare `ready`, so
their pre hooks run only for a merge or release that would go ahead,
and this repository runs its tests as the pre-merge and pre-release
hooks.

Effects:

- src/workplan/ops.py:
  - merge_check(arg, master): ready_to_merge, then "merge runs with
    <branch> checked out" unless it is; merge calls it, and takes no
    test command
  - release_log(version): the tag name, the tag, and nothing to
    release; release_check(version, parent): release_log, the parent
    branch and the tracked files; release(version, parent, show)
    takes no test command
  - run_tests and the "tested" results are removed
- src/workplan/commands.py: merge declares ready from merge_check,
  release from release_check; neither passes or prints a test
  command; their help no longer names test.command
- src/workplan/config.py: `test.command` and WORKPLAN_TEST_COMMAND
  are removed
- src/workplan/templates/project/config.toml: no `[test]` table;
  `pre-merge` and `pre-release` among the commented hooks
- workplans/config.toml: no `[test]` table; `pre-merge` and
  `pre-release` run `python -m unittest discover -s tests -q`
- tests/test_fixes.py: the pre-merge hook runs on the branch; a merge
  refused before it runs no hook; its failure stops the merge; merge
  needs its branch checked out
- tests/test_release.py: the pre-release hook; a release that would be
  refused runs no hook; post-release has WP_TAG
- README.md: the merge and release rows; the Hooks section on
  readiness and the two hooks; Development; no `test.command` row
- PROTOCOL.md: section 5 names the two hooks; `wp merge` and
  `wp release` lose `<the project's test command>`, and say the tests
  run as the hooks
- workplans/BACKLOG.md: Unwind names the pre-merge hook
- no file outside workplans/ and CHANGELOG.md names test.command

Depends: 0000
Change: feat
Audience: users
Breaking: test.command and WORKPLAN_TEST_COMMAND are removed; set the pre-merge and pre-release hooks; merge runs with the workplan's branch checked out
