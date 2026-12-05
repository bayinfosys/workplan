"""Workplans in the order they reached master."""

import json
import unittest

from support import Repo


class Order(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.repo.write("app.txt", "hello\n")
        self.repo.commit_all("app")
        self.repo.wp("init")

    def tearDown(self):
        self.repo.cleanup()

    def squash(self, wid: str) -> str:
        """A squash commit on master for workplan wid, as merge makes it."""
        self.repo.write(f"workplans/{wid}/WORKPLAN.md", f"# Workplan {wid}: x\n")
        self.repo.git("add", "-A")
        self.repo.git("commit", "-q", "-m",
                      f"{wid} x\n\nWorkplan: workplans/{wid}/WORKPLAN.md")
        return self.repo.git("rev-parse", "--short", "HEAD")

    def test_merge_order_then_the_rest(self):
        zebra = self.squash("2026-01-02-zebra")
        apple = self.squash("2026-01-02-apple")
        self.repo.wp("new", "mango", "-m", "A goal.")
        self.repo.git("switch", "-q", "master")
        rows = json.loads(self.repo.wp("list", "--json").stdout)
        self.assertEqual([r["id"][11:] for r in rows], ["zebra", "apple", "mango"])
        self.assertEqual([r["merged"] for r in rows], [zebra, apple, None])
        out = self.repo.wp("list").stdout.splitlines()
        self.assertTrue(out[0].endswith(f"merged {zebra}"))
        self.assertNotIn("merged", out[2])


if __name__ == "__main__":
    unittest.main()
