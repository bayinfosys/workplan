# Breakdown

1. Give run_tests its closing text.
2. Write ops.release: the checks, the section, the test command, the
   file, the commit, the tag.
3. Change ops.publish: the tags on HEAD, a release commit with no
   workplan, the order of the pushes.
4. Add cmd_release and render_release; the publish render prints the
   tags.
5. Write tests/test_release.py; add release to tests/test_protocol.py.
6. PROTOCOL.md's `## wp publish` and `## wp release`.
7. README.md's Commands rows and the sentence on the commands that
   commit.
8. Run the suite.
