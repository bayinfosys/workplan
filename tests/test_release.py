"""wp release: the changelog section, its commit and its tag; wp publish pushes the tag."""

import datetime
import subprocess
import tempfile
import unittest
from pathlib import Path

from support import Repo


def merge(repo: Repo, wid: str, title: str, change: str = "feat") -> None:
    """A squash commit for a workplan of one task, as wp merge leaves it."""
    repo.write(f"workplans/{wid}/WORKPLAN.md",
               f"# Workplan {wid}: {title}\n\n## Goal\n\nA goal.\n\n## Tasks\n\n"
               f"0000  Do {title}\n\n## Dropped\n")
    repo.write(f"workplans/{wid}/0000/TASK.md",
               f"# Do {title}\n\nThe change.\n\nEffects:\n\n- it holds\n\n"
               f"Depends: none\nChange: {change}\n")
    repo.commit_all(f"{wid} {title}\n\nA goal.\n\nWorkplan: workplans/{wid}/WORKPLAN.md")


class Release(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.repo.write("CHANGELOG.md", "# Changelog\n\n## v1 (2026-01-01)\n\nFirst.\n")
        self.repo.commit_all("app")
        self.repo.git("tag", "v1")
        merge(self.repo, "2026-01-02-a", "first")
        merge(self.repo, "2026-01-03-b", "second", change="fix")

    def tearDown(self):
        self.repo.cleanup()

    def refs(self) -> tuple:
        return (self.repo.git("for-each-ref"), self.repo.git("rev-parse", "HEAD"),
                self.repo.git("status", "--porcelain"))

    def test_release(self):
        today = datetime.date.today().isoformat()
        section = self.repo.wp("changelog", "--version", "v2").stdout
        out = self.repo.wp("release", "v2").stdout
        self.assertIn("committed ", out)
        self.assertIn("tagged v2", out)
        self.assertEqual(self.repo.git("log", "-1", "--format=%s"), "release v2")
        self.assertEqual(self.repo.git("rev-list", "-n", "1", "v2"),
                         self.repo.git("rev-parse", "HEAD"))
        self.assertEqual(self.repo.git("show", "--name-only", "--format=", "HEAD"),
                         "CHANGELOG.md")
        text = (self.repo.path / "CHANGELOG.md").read_text()
        self.assertTrue(text.startswith(f"# Changelog\n\n## v2 ({today})\n"))
        self.assertIn(section, text)
        self.assertTrue(text.endswith("\n## v1 (2026-01-01)\n\nFirst.\n"))
        self.assertIn("- Do first (first, 2026-01-02-a/0000)", text)
        self.assertIn("### Fixed\n\n- Do second (second, 2026-01-03-b/0000)", text)
        self.assertEqual(self.repo.git("status", "--porcelain"), "")
        # the section at the tag is the one written, but for its date
        at_tag = self.repo.wp("changelog", "v1", "v2").stdout
        self.assertEqual(at_tag.split("\n", 1)[1], section.split("\n", 1)[1])

    def test_a_new_changelog(self):
        self.repo.git("rm", "-q", "CHANGELOG.md")
        self.repo.commit_all("no changelog")
        self.repo.wp("release", "v2")
        text = (self.repo.path / "CHANGELOG.md").read_text()
        self.assertTrue(text.startswith("# Changelog\n\n## v2 ("))

    def test_show_writes_nothing(self):
        before = self.refs()
        out = self.repo.wp("release", "v2", "--show").stdout
        self.assertTrue(out.startswith("## v2 ("))
        self.assertEqual(before, self.refs())

    def test_refusals(self):
        before = self.refs()
        for args, expected in [
            (("v 2",), "v 2 is not a valid tag name"),
            (("v1",), "tag v1 exists"),
        ]:
            self.assertIn(expected, self.repo.wp("release", *args, ok=False).stderr)
        self.repo.write("CHANGELOG.md", "# Changelog\n\nedited\n")
        self.assertIn("tracked files have changes",
                      self.repo.wp("release", "v2", ok=False).stderr)
        self.repo.git("checkout", "-q", "--", "CHANGELOG.md")
        self.repo.git("switch", "-q", "-c", "other")
        self.assertIn("release runs with master checked out",
                      self.repo.wp("release", "v2", ok=False).stderr)
        self.repo.git("switch", "-q", "master")
        self.repo.git("branch", "-q", "-D", "other")
        self.assertEqual(before, self.refs())
        self.repo.wp("release", "v2")
        self.assertIn("nothing to release: no workplan merged in v2..HEAD",
                      self.repo.wp("release", "v3", ok=False).stderr)

    def test_the_pre_release_hook(self):
        before = self.refs()
        result = self.repo.wp("release", "v2", ok=False,
                              env={"WORKPLAN_HOOK_PRE_RELEASE": "echo broken; false"})
        self.assertIn("pre-release failed (exit 1)", result.stderr)
        self.assertIn("broken\nnothing done", result.stderr)
        self.assertEqual(before, self.refs())
        # a release that would be refused runs no hook
        result = self.repo.wp("release", "v1", ok=False,
                              env={"WORKPLAN_HOOK_PRE_RELEASE": "true"})
        self.assertIn("tag v1 exists", result.stderr)
        self.assertNotIn("running pre-release", result.stderr)
        result = self.repo.wp("release", "v2", env={"WORKPLAN_HOOK_PRE_RELEASE": "true",
                                                     "WORKPLAN_HOOK_POST_RELEASE":
                                                     "test \"$WP_TAG\" = v2"})
        self.assertIn("running pre-release: true", result.stderr)
        self.assertIn("running post-release: ", result.stderr)

    def test_route_after_a_release(self):
        self.repo.wp("release", "v2")
        self.assertEqual(self.repo.wp("route").stdout.strip(), "none")


class Publish(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.origin = Path(self.tmp.name) / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "master", str(self.origin)],
                       check=True)
        self.repo = Repo()
        self.repo.write("app.txt", "hello\n")
        self.repo.commit_all("app")
        self.repo.git("remote", "add", "origin", str(self.origin))
        self.repo.git("push", "-q", "origin", "master")
        merge(self.repo, "2026-01-02-a", "first")

    def tearDown(self):
        self.repo.cleanup()
        self.tmp.cleanup()

    def remote(self, *args: str) -> str:
        return self.repo.git("ls-remote", *args, "origin")

    def test_publish_a_release(self):
        self.repo.wp("release", "v1")
        out = self.repo.wp("publish").stdout
        self.assertEqual(out.strip(), "pushed master to origin\npushed tag v1")
        self.assertIn("refs/tags/v1", self.remote("--tags"))
        self.assertEqual(self.remote("--heads").split()[0], self.repo.git("rev-parse", "HEAD"))

    def test_publish_a_workplan_pushes_its_tags(self):
        self.repo.git("tag", "v1")
        out = self.repo.wp("publish").stdout
        self.assertIn("pushed tag v1", out)
        self.assertIn("refs/tags/v1", self.remote("--tags"))

    def test_nothing_to_publish(self):
        self.repo.write("notes.txt", "notes\n")
        self.repo.commit_all("notes")
        result = self.repo.wp("publish", ok=False)
        self.assertIn("HEAD has no Workplan trailer and no tag", result.stderr)


if __name__ == "__main__":
    unittest.main()
