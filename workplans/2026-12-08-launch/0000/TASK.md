# Placeholder trailers are absent

A trailer whose value is a whole template placeholder is read as
absent, so no placeholder reaches a squash commit or the changelog.

Effects:

- src/workplan/plans.py: trailers() leaves out a pair whose value is a
  whole `<...>` placeholder; PLACEHOLDER is the pattern
- tests/test_trailers.py: the template's block reads as Depends alone;
  a placeholder value is absent and a value holding `<a>` is kept
- tests/test_fixes.py: a task with placeholder Change and Breaking
  merges with no BREAKING-CHANGE, and the changelog holds no `<`

Depends: none
Change: fix
Audience: users
