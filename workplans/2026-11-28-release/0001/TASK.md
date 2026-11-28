# wp release, and wp publish pushes the tag

`wp release VERSION` writes the changelog section for VERSION under
the title of CHANGELOG.md, commits it as "release VERSION" and tags
that commit, in order; `wp publish` pushes the parent branch, then
each tag on its head, so `wp release VERSION && wp publish` makes and
publishes a release.

Effects:

- ops.release(version, parent, test_command, on_test, show):
  - refuses unless VERSION is a valid tag name (`git check-ref-format
    refs/tags/VERSION`) and no tag VERSION exists
  - the section runs from the latest tag reachable from HEAD,
    HEAD included, to HEAD; refuses with "nothing to release" when no
    workplan was merged in that range
  - `show` returns the section and writes nothing
  - refuses unless the parent branch is checked out and tracked files
    have no changes
  - runs test.command first when it is set, through run_tests, and
    stops with "nothing released" when it fails
  - inserts the section under the first line of CHANGELOG.md when it
    is a `# ` title; otherwise puts `# Changelog` and the section
    above the file; creates the file when it is missing
  - commits CHANGELOG.md alone, through commit_paths, as "release
    VERSION"; tags that commit VERSION, lightweight
  - a failure to tag names the commit made, and undoes nothing
- run_tests takes the text to end its failure with; merge keeps
  "nothing merged"
- cmd_release: `release VERSION [--show]`, a protocol command, CLI
  only; prints the test command passed, the commit, the tag and the
  next step
- ops.publish:
  - pushes the parent branch, then each tag pointing at HEAD, then
    deletes the workplan's remote branches, in that order; a failed
    push stops what follows
  - with no id and no Workplan trailer on HEAD, a tag on HEAD is
    enough: the branch and the tag are pushed and no branches are
    deleted; with neither it fails, "HEAD has no Workplan trailer and
    no tag"
  - the result lists the tags pushed; the CLI prints "pushed tag
    VERSION" for each
- route returns none on a release commit
- tests/test_release.py: the release, a new CHANGELOG.md, --show,
  each refusal leaving the refs and tree as they were, the test
  command first, the route, publishing a release and a workplan's
  tags to a bare origin, and publish with neither trailer nor tag
- tests/test_protocol.py lists release among the protocol commands
- PROTOCOL.md: `## wp release` after `## wp publish`, with its git
  commands in order; `## wp publish` pushes the tags on the head
- README.md: the release row in Commands; the publish row; release
  among the commands that commit

Depends: 0000
Change: feat
Audience: users
