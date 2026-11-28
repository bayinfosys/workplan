# Breakdown

1. Add version to ops.changelog: the heading, and today's date.
2. Move the section Markdown from render_changelog into
   ops.changelog_text.
3. Add ops.changelogs over the tags in version order.
4. Add the two flags to cmd_changelog, and the refusal.
5. Tests in tests/test_changelog.py; the route test lists the new
   parameters.
6. README.md's Commands row and Changelog section.
7. Check: `wp changelog --all` on this repository reproduces
   CHANGELOG.md from v0.2.0 to v0.3.1.
