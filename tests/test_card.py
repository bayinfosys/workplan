"""The board as a picture: card.render, and merge writing it."""

import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from support import SRC, Repo, agent_env, planned, scripted_agent

sys.path.insert(0, str(SRC))

from workplan import card  # noqa: E402

SVG = "{http://www.w3.org/2000/svg}"


def texts(svg: str) -> list[str]:
    return [t.text for t in ET.fromstring(svg).iter(SVG + "text")]


class Render(unittest.TestCase):
    def test_the_label_columns_and_counts(self):
        svg = card.render("owner/name", ["An item"], ["a plan"], ["done", "older"], "2026-12-08")
        found = texts(svg)
        for value in ("name", "owner/name", "Backlog", "In progress", "Merged",
                      "An item", "a plan", "done", "older", "as of 2026-12-08"):
            self.assertIn(value, found)
        self.assertEqual(found[found.index("Merged") + 1], "2")
        title = ET.fromstring(svg).find(SVG + "title").text
        self.assertEqual(title, "owner/name: 1 in the backlog, 1 in progress, 2 merged, "
                                "as of 2026-12-08")

    def test_past_five_the_rest_are_counted(self):
        found = texts(card.render("name", [f"item {n}" for n in range(6)], [], [], "2026-12-08"))
        self.assertIn("item 4", found)
        self.assertNotIn("item 5", found)
        self.assertIn("+ 1 more", found)
        self.assertIn("6", found)

    def test_markup_in_a_title_is_escaped(self):
        svg = card.render("a&b/<c>", ["<script>x</script> & y"], [], [], "2026-12-08")
        self.assertIn("<script>x</script> & y", texts(svg))
        self.assertNotIn("<script>", svg)

    def test_a_long_title_is_clipped(self):
        found = texts(card.render("name", ["word " * 20], [], [], "2026-12-08"))
        clipped = [t for t in found if t.startswith("word")][0]
        self.assertTrue(clipped.endswith("..."))
        self.assertLessEqual(len(clipped), 27)

    def test_an_empty_board(self):
        found = texts(card.render("name", [], [], [], "2026-12-08"))
        self.assertEqual(found.count("0"), 3)
        self.assertFalse([t for t in found if t.startswith("+")])


class Merge(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.tmp = tempfile.TemporaryDirectory()
        self.env = agent_env(scripted_agent(Path(self.tmp.name)))

    def tearDown(self):
        self.repo.cleanup()
        self.tmp.cleanup()

    def ready(self, card: str = "true") -> str:
        wid = planned(self.repo)
        config = self.repo.read("workplans/config.toml")
        self.assertIn("card = true", config)
        self.repo.write("workplans/config.toml", config.replace("card = true", f"card = {card}"))
        self.repo.write("workplans/BACKLOG.md", self.repo.read("workplans/BACKLOG.md")
                        + "\n## Next thing\n\nWhat comes next.\n")
        self.repo.commit_all("config and backlog")
        self.repo.wp("patch", "gen", "0000", env=self.env)
        self.repo.wp("patch", "accept", "0000")
        return wid

    def test_merge_commits_the_card(self):
        wid = self.ready()
        self.repo.wp("merge")
        self.assertIn("workplans/board.svg",
                      self.repo.git("show", "--name-only", "--format=", "HEAD").split())
        self.assertIn(f"{wid} ", self.repo.git("log", "-1", "--format=%s"))
        self.assertEqual(self.repo.git("status", "--porcelain"), "")
        found = texts(self.repo.read("workplans/board.svg"))
        self.assertIn(self.repo.path.name, found)
        self.assertEqual(found[found.index("Merged") + 1:found.index("Merged") + 3],
                         ["1", "greeting"])
        self.assertEqual(found[found.index("In progress") + 1], "0")
        self.assertIn("Next thing", found)

    def test_with_card_off_merge_writes_none(self):
        self.ready(card="false")
        self.repo.wp("merge")
        self.assertFalse((self.repo.path / "workplans/board.svg").exists())

    def test_a_failed_commit_leaves_no_card(self):
        self.ready()
        before = self.repo.git("rev-parse", "master")
        self.repo.write(".git/hooks/pre-commit", "#!/bin/sh\nexit 1\n").chmod(0o755)
        self.repo.wp("merge", ok=False)
        self.assertEqual(self.repo.git("rev-parse", "master"), before)
        self.assertFalse((self.repo.path / "workplans/board.svg").exists())
        self.assertEqual(self.repo.git("status", "--porcelain"), "")

    def test_the_label_from_the_remote(self):
        self.repo.write("app.txt", "hello\n")
        self.repo.commit_all("app")
        for url in ("https://github.com/owner/name", "https://github.com/owner/name.git",
                    "git@github.com:owner/name.git", "ssh://git@host.example/owner/name/"):
            self.repo.git("remote", "remove", "origin", check=False)
            self.repo.git("remote", "add", "origin", url)
            out = self.repo.py("from workplan import ops; print(ops.label('origin'))").stdout
            self.assertEqual(out.strip(), "owner/name", url)
        out = self.repo.py("from workplan import ops; print(ops.label('other'))").stdout
        self.assertEqual(out.strip(), self.repo.path.name)


if __name__ == "__main__":
    unittest.main()
