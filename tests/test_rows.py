"""What the page reads: task rows, and the diffs of tasks and workplans."""

import json
import tempfile
import unittest
from pathlib import Path

from support import Repo, agent_env, planned, scripted_agent

TASK = """# Say goodbye

app.txt says goodbye.

Effects:

- app.txt holds goodbye on its second line, after hello, and nothing
  else changes
- a test reads it

Depends: none
Change: feat
Audience: users
"""


class Rows(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()

    def tearDown(self):
        self.repo.cleanup()

    def test_effects_and_trailers(self):
        wid = planned(self.repo)
        self.repo.write(f"workplans/{wid}/0000/TASK.md", TASK)
        self.repo.commit_all("task")
        row = json.loads(self.repo.wp("status", "--json").stdout)["tasks"][0]
        self.assertEqual(row["effects"], [
            "app.txt holds goodbye on its second line, after hello, and nothing else changes",
            "a test reads it"])
        self.assertEqual(row["trailers"], {"Depends": "none", "Change": "feat",
                                           "Audience": "users"})


class Diffs(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.tmp = tempfile.TemporaryDirectory()
        self.wid = planned(self.repo)
        self.repo.wp("patch", "gen", "0000", env=agent_env(scripted_agent(Path(self.tmp.name))))
        self.repo.wp("patch", "accept", "0000")

    def tearDown(self):
        self.repo.cleanup()
        self.tmp.cleanup()

    def test_a_committed_task_without_its_patch(self):
        (self.repo.path / f"workplans/{self.wid}/0000/output.patch").unlink()
        data = json.loads(self.repo.wp("patch", "show", "0000", "--json").stdout)
        self.assertEqual(data["state"], "complete")
        self.assertTrue(data["commit_msg"].split(" ", 1)[1].startswith(f"{self.wid}/0000 "))
        self.assertIn("+goodbye", data["text"])
        self.assertIn("app.txt", data["stat"])

    def test_a_workplan_before_and_after_its_merge(self):
        before = json.loads(self.repo.wp("show", "--diff", "--json").stdout)["diff"]
        self.assertIn("+goodbye", before)
        self.repo.wp("merge", "-m", "greeting\n\nWorkplan: workplans/" + self.wid + "/WORKPLAN.md")
        after = json.loads(self.repo.wp("show", self.wid, "--diff", "--json").stdout)["diff"]
        self.assertIn("+goodbye", after)
        self.assertIn(f"workplans/{self.wid}/WORKPLAN.md", after)


if __name__ == "__main__":
    unittest.main()
