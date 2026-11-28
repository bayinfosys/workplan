# The release workflow, README.md and PROTOCOL.md

The GitHub release notes are the tag's changelog section; README.md
and PROTOCOL.md describe a release as a step; the Release item leaves
BACKLOG.md.

Effects:

- .github/workflows/release.yaml, on a `v*` tag: installs the
  checked-out tree, writes the notes with `wp changelog`, less its
  heading line, and runs `gh release create <tag> --title <tag>
  --notes-file notes.md` in place of `--generate-notes`; the tag
  exists in the run, so `wp changelog` heads the section with it
  from the previous tag, and --version is not needed
- README.md's Development: a release is `wp release VERSION --show`,
  `wp release VERSION`, `wp publish`; the workflow publishes `v*`
  tags and writes the notes from the changelog; test.command runs
  before merge and before release
- PROTOCOL.md section 5: a sixth step, the release, then publish;
  the tests run before the squash merge and before a release
- workplans/BACKLOG.md: the Release item is removed
- the workflow parses as YAML; the notes command, run at a tag made
  by `wp release`, prints the section without its heading

Depends: 0001
Change: chore
Audience: developers
