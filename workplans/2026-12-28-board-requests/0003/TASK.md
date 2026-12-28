# The default branch without a call

Without branch in the address, the GitHub provider lists the commits of
the default branch without first reading its name.

Effects:

- src/workplan/web/github.js: the commit list names a branch only when
  the address does
- error messages say "the default branch" when none is named

Depends: none
Change: fix
Audience: users
