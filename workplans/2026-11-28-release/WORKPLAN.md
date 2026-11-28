# Workplan 2026-11-28-release: release

## Goal

A release is two commands, `wp release VERSION && wp publish`: release
writes the changelog section for VERSION into CHANGELOG.md, commits it
and tags that commit, in order; publish pushes the parent branch and
the tag. The GitHub release notes are the same changelog section.

## Context

- src/workplan/ops.py: changelog(start, end, audience) reads the
  squash commits with a Workplan trailer in start..end and their
  tasks' trailer blocks; FROM defaults to the latest tag before TO,
  TO to HEAD; the section is headed by a tag pointing at TO, else
  "Unreleased", with the date; nothing is written
- src/workplan/ops.py: merge runs test.command first through
  run_tests(), and refuses on failure
- src/workplan/ops.py: publish(arg, parent, remote) needs the parent
  branch checked out and a Workplan trailer on HEAD, or an id; pushes
  the parent branch, then deletes the workplan's remote branches; it
  pushes no tags
- src/workplan/commands.py: cmd_changelog, cmd_merge (with --show),
  cmd_publish
- src/workplan/route.py: decide() on a commit with no Workplan
  trailer and no workplan paths returns none
- CHANGELOG.md: a `# Changelog` title, then a section per version,
  newest first: `## v0.3.1 (2026-11-28)`, `## v0.3.0 (2026-11-27)`
- the tags v0.1.0 to v0.3.1 are lightweight; v0.3.0 and v0.3.1 point
  at commits "changelog for vX.Y.Z" on master
- the package version comes from the tags through setuptools-scm
- .github/workflows/release.yaml: on a `v*` tag, builds, publishes to
  PyPI, and runs `gh release create <tag> --generate-notes`
- README.md: the Commands tables, Changelog, and Development, which
  describes a release by hand
- PROTOCOL.md: section 5, the steps; section 12, the protocol
  commands, `## wp publish` among them
- workplans/BACKLOG.md: the Release item

## Findings

- a release by hand is a changelog section edited into CHANGELOG.md,
  a commit, a tag and a push of both, in that order (0000, 0001)
- changelog can head a section only with a tag that already exists,
  so the section for a new version cannot be printed before the tag
  (0000)
- publish refuses a HEAD with no Workplan trailer, which a release
  commit has, and pushes no tags (0001)
- the GitHub release notes come from GitHub's own generator, and
  differ from CHANGELOG.md (0002)
- README.md and PROTOCOL.md describe no release step (0002)

## Decisions

1. `wp changelog --version VERSION` heads the section VERSION, with
   today's date, in place of the tag or "Unreleased";
   `wp changelog --all` prints a section per tag, newest first, and
   the unreleased section first when there is one.
2. `wp release VERSION`:
   - refuses unless the parent branch is checked out, the tree is
     clean, VERSION is a valid tag name (`git check-ref-format`) and
     no tag VERSION exists, and there is at least one squash commit
     with a Workplan trailer since the latest tag
   - runs test.command first when it is set, as merge does, and
     refuses on failure
   - inserts the section for VERSION under the first line of
     CHANGELOG.md, the `# Changelog` title; creates the file with
     that title when it is missing
   - commits CHANGELOG.md alone as "release VERSION"
   - tags that commit VERSION, a lightweight tag as the existing
     ones are
   - `--show` prints the section and writes nothing
   - on failure after the commit, nothing is undone; the message
     names the step that failed
3. `wp publish` on a HEAD that VERSION tags pushes the parent branch,
   then the tag, in that order; there is no workplan, so no branches
   are deleted. On a HEAD with a Workplan trailer it does as now, and
   also pushes any tag pointing at HEAD.
4. VERSION is any tag name; the release workflow publishes `v*`
   tags, and README.md says so.
5. route returns none for a release commit; a test holds that.
6. release.yaml writes the GitHub release notes with
   `wp changelog --version <tag>` from FROM, the previous tag, to the
   tag, installed from the checked-out tree, in place of
   `--generate-notes`.
7. README.md: `release` in the Commands tables; the sequence ends
   `wp merge && wp publish`, then `wp release VERSION && wp publish`;
   Changelog names --version and --all; Development describes a
   release with the two commands. PROTOCOL.md: release as a step in
   section 5, and `## wp release` in section 12 with its git
   commands in order; `## wp publish` gains the tag.
8. The Release item leaves BACKLOG.md with the documents (0002), as
   `wp new --item` does not exist yet to remove it in the first
   commit.

## Tasks

0000  wp changelog --version and --all
0001  wp release, and wp publish pushes the tag
0002  The release workflow, README.md and PROTOCOL.md

## Dropped
