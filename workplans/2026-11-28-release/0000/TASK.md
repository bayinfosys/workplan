# wp changelog --version and --all

`wp changelog --version VERSION` heads the section VERSION, dated
today, so the section for a release can be printed before its tag
exists; `wp changelog --all` prints a section per tag, newest first.
The Markdown of a section is made in ops, so release writes the text
the command prints.

Effects:

- ops.changelog takes version; with it, the heading is VERSION and
  the date today, in place of a tag at TO or "Unreleased" and the
  date of TO
- ops.changelogs(audience, version): the tags in version order,
  newest first, each section from the tag before it in that order,
  the oldest from the start of history; first, the section from the
  latest tag to HEAD, headed by version or "Unreleased", when HEAD
  has no tag and a workplan was merged since
- ops.changelog_text(log) renders a section; render_changelog in
  commands.py uses it, for one section or for each of --all's
- cmd_changelog takes `--version VERSION` and `--all`; `--all` with
  FROM or TO fails with "--all takes no FROM or TO"; the JSON of
  --all is `{"sections": [...]}`
- the route stays GET /api/changelog, with version and all as
  parameters
- tests: the heading and date with --version, between two tags and
  from the defaults; --all's order, its unreleased section, --version
  on it, its refusal, and nothing written
- README.md: the changelog row in Commands and the Changelog section
  give --version and --all

Depends: none
Change: feat
Audience: users
