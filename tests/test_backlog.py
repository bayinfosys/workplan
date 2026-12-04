"""The backlog commands: the items of BACKLOG.md."""

import datetime
import json
import re
import unittest
from pathlib import Path

from support import Repo

PROTOCOL = Path(__file__).resolve().parent.parent / "PROTOCOL.md"


def example() -> str:
    """The BACKLOG.md example in PROTOCOL.md section 1."""
    text = PROTOCOL.read_text()
    section = text[text.index("\n### BACKLOG.md\n"):text.index("\n### WORKPLAN.md\n")]
    return re.search(r"```markdown\n(.*?)```", section, re.S)[1]


class Backlog(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.repo.write("app.txt", "hello\n")
        self.repo.commit_all("app")
        self.repo.wp("init")

    def tearDown(self):
        self.repo.cleanup()

    def backlog(self, text: str) -> None:
        self.repo.write("workplans/BACKLOG.md", text)

    def test_the_protocol_example(self):
        self.backlog(example())
        items = json.loads(self.repo.wp("backlog", "list", "--json").stdout)
        self.assertEqual([i["name"] for i in items], ["one-package", "plugin-loading"])
        plugin = items[1]
        self.assertEqual(plugin["title"], "Plugin loading")
        self.assertEqual(plugin["goal"],
                         "Plugins are found through entry points, with no import list to edit.")
        self.assertEqual(plugin["tasks"], ["read the entry point group at startup",
                                           "a test plugin in the test suite"])
        self.assertEqual(plugin["depends"], ["one-package"])
        self.assertEqual(items[0]["depends"], [])

    def test_list_and_show(self):
        self.backlog(example())
        out = self.repo.wp("backlog", "list").stdout.splitlines()
        self.assertEqual(out[0].split(), ["one-package", "2", "tasks"])
        self.assertEqual(out[1].split(), ["plugin-loading", "2", "tasks", "depends:", "one-package"])
        shown = self.repo.wp("backlog", "show", "plugin-loading").stdout
        self.assertTrue(shown.startswith("## Plugin loading\n\nPlugins are found"))
        self.assertTrue(shown.rstrip().endswith("Depends: one-package"))
        result = self.repo.wp("backlog", "show", "nothing", ok=False)
        self.assertIn("no item nothing in BACKLOG.md; wp backlog list names them", result.stderr)

    def test_a_heading_with_no_name(self):
        self.backlog("# Backlog\n\n## !!!\n\nA goal.\n")
        result = self.repo.wp("backlog", "list", ok=False)
        self.assertIn("the heading '!!!' gives no item name", result.stderr)

    def test_a_repeated_name(self):
        self.backlog("# Backlog\n\n## One package\n\nA goal.\n\n## One Package\n\nAnother.\n")
        result = self.repo.wp("backlog", "list", ok=False)
        self.assertIn("two items are named one-package", result.stderr)


class NewFromBacklog(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.repo.write("app.txt", "hello\n")
        self.repo.commit_all("app")
        self.repo.wp("init")
        self.repo.write("workplans/BACKLOG.md", example())
        self.repo.commit_all("backlog")
        self.today = datetime.date.today().isoformat()

    def tearDown(self):
        self.repo.cleanup()

    def committed(self) -> list[str]:
        return self.repo.git("show", "--name-only", "--format=", "HEAD").splitlines()

    def test_new_from_an_item(self):
        out = self.repo.wp("new", "--backlog", "plugin-loading").stdout
        wid = f"{self.today}-plugin-loading"
        self.assertIn("took plugin-loading from BACKLOG.md", out)
        self.assertEqual(self.repo.git("branch", "--show-current"), f"workplan/{wid}/definition")
        self.assertEqual(sorted(self.committed()),
                         sorted(["workplans/BACKLOG.md", f"workplans/{wid}/WORKPLAN.md"]))
        backlog = self.repo.read("workplans/BACKLOG.md")
        self.assertNotIn("## Plugin loading", backlog)
        self.assertIn("## One package", backlog)
        plan = self.repo.read(f"workplans/{wid}/WORKPLAN.md")
        self.assertIn("## Goal\n\nPlugins are found through entry points, with no import list "
                      "to edit.\n", plan)
        self.assertIn("## Context\n\nFrom the backlog item:\n\n"
                      "- read the entry point group at startup\n"
                      "- a test plugin in the test suite\n\nDepends: one-package\n", plan)

    def test_a_goal_given(self):
        self.repo.wp("new", "loader", "--backlog", "plugin-loading", "-m", "Plugins load.")
        plan = self.repo.read(f"workplans/{self.today}-loader/WORKPLAN.md")
        self.assertIn("## Goal\n\nPlugins load.\n", plan)
        self.assertIn("- read the entry point group at startup", plan)
        self.assertNotIn("## Plugin loading", self.repo.read("workplans/BACKLOG.md"))

    def test_a_reply(self):
        wid = f"{self.today}-plugin-loading"
        text = f"# Workplan {wid}: plugin loading\n\nNew loading.\n\n## Goal\n\nG.\n"
        self.repo.wp("new", "--backlog", "plugin-loading", "--reply", "-", input=text)
        self.assertEqual(self.repo.read(f"workplans/{wid}/WORKPLAN.md"), text)
        self.assertIn("workplans/BACKLOG.md", self.committed())

    def test_an_unknown_item(self):
        result = self.repo.wp("new", "--backlog", "nothing", ok=False)
        self.assertIn("no item nothing in BACKLOG.md", result.stderr)
        self.assertEqual(self.repo.git("branch", "--format=%(refname:short)"), "master")


if __name__ == "__main__":
    unittest.main()
