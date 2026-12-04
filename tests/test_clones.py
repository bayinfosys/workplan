"""Two clones sharing one origin: what each sees of the other's work."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from support import Repo, agent_env, planned, scripted_agent


class TwoClones(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.origin = base / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "master", str(self.origin)],
                       check=True)
        self.alice = Repo()
        self.alice.git("remote", "add", "origin", str(self.origin))
        self.agent = scripted_agent(base, tasks=2)
        self.env = agent_env(self.agent)

    def tearDown(self):
        self.alice.cleanup()
        self.tmp.cleanup()

    def clone(self, name: str) -> Repo:
        path = Path(self.tmp.name) / name
        subprocess.run(["git", "clone", "-q", str(self.origin), str(path)], check=True)
        return Repo(path)

    def states(self, repo: Repo, wid: str) -> dict[str, str]:
        data = json.loads(repo.wp("status", wid, "--json").stdout)
        return {t["id"].split("/")[1]: t["state"] for t in data["tasks"]}

    def remote_line(self, repo: Repo) -> str:
        return repo.wp("status").stdout.splitlines()[2]

    def test_status_against_the_remote(self):
        wid = planned(self.alice, tasks=2, agent=self.agent)
        branch = f"workplan/{wid}/definition"
        self.assertEqual(self.remote_line(self.alice), "not on origin")
        self.alice.git("push", "-q", "origin", "master", branch)
        self.assertEqual(self.remote_line(self.alice), "up to date with origin")
        self.alice.wp("task", "edit", "0000", "--doc", "NOTES.md", "--text", "# Notes")
        self.assertEqual(self.remote_line(self.alice), "origin: 1 ahead, 0 behind")

        bob = self.clone("bob")
        bob.git("switch", "-q", branch)
        bob.wp("task", "edit", "0001", "--doc", "NOTES.md", "--text", "# Notes")
        bob.git("push", "-q", "origin", branch)
        self.assertEqual(self.remote_line(self.alice), "origin: 1 ahead, 0 behind")
        self.alice.git("fetch", "-q", "origin")
        self.assertEqual(self.remote_line(self.alice), "origin: 1 ahead, 1 behind")
        data = json.loads(self.alice.wp("status", "--json").stdout)
        self.assertEqual((data["remote"], data["ahead"], data["behind"]), ("origin", 1, 1))

        self.alice.git("switch", "-q", "master")
        data = json.loads(self.alice.wp("status", wid, "--json").stdout)
        self.assertEqual((data["remote"], data["ahead"], data["behind"]), (None, None, None))

    def test_rehearsal(self):
        wid = planned(self.alice, tasks=2, agent=self.agent)
        self.alice.git("push", "-q", "origin", "master", f"workplan/{wid}/definition")

        bob = self.clone("bob")
        bob.git("switch", "-q", f"workplan/{wid}/definition")
        self.assertEqual(self.states(bob, wid), {"0000": "refinement", "0001": "refinement"})

        # Alice generates a patch: a working file, so Bob does not see it.
        self.alice.wp("patch", "gen", "0000", env=self.env)
        self.assertEqual(self.states(self.alice, wid)["0000"], "development")

        # Bob claims 0001 on a task branch and pushes it.
        bob.git("switch", "-q", "-c", f"workplan/{wid}/task/0001")
        bob.git("push", "-q", "origin", f"workplan/{wid}/task/0001")
        self.alice.git("fetch", "-q", "origin")
        claimed = self.alice.git("branch", "-r", "--list", f"origin/workplan/{wid}/*")
        self.assertIn(f"origin/workplan/{wid}/task/0001", claimed)

        # Alice accepts 0000 and pushes; Bob sees it complete after pulling.
        self.alice.wp("patch", "accept", "0000")
        self.alice.git("push", "-q", "origin", f"workplan/{wid}/definition")
        bob.git("switch", "-q", f"workplan/{wid}/definition")
        bob.git("pull", "-q", "--rebase", "origin", f"workplan/{wid}/definition")
        self.assertEqual(self.states(bob, wid)["0000"], "complete")

        # Bob drops 0001 and pushes; Alice closes the workplan.
        plan = bob.path / "workplans" / wid / "WORKPLAN.md"
        plan.write_text(plan.read_text().replace(
            "0001  Task number 1\n\n## Dropped\n", "## Dropped\n\n0001  Task number 1\n"))
        bob.commit_all("drop 0001")
        bob.git("push", "-q", "origin", f"workplan/{wid}/definition")

        self.alice.git("pull", "-q", "--rebase", "origin", f"workplan/{wid}/definition")
        self.alice.wp("merge")
        self.alice.git("push", "-q", "origin", "master")

        bob.git("switch", "-q", "master")
        bob.git("pull", "-q", "--rebase", "origin", "master")
        self.assertEqual(self.states(bob, wid), {"0000": "merged", "0001": "dropped"})

    def test_workplan_on_another_branch(self):
        wid = planned(self.alice, tasks=2, agent=self.agent)
        self.alice.wp("patch", "gen", "0000", env=self.env)
        self.alice.wp("patch", "accept", "0000")
        self.alice.git("push", "-q", "origin", "master", f"workplan/{wid}/definition")

        bob = self.clone("bob")
        self.assertEqual(bob.git("branch", "--show-current"), "master")
        data = json.loads(bob.wp("status", wid, "--json").stdout)
        self.assertEqual(data["source"], f"origin/workplan/{wid}/definition")
        self.assertFalse(data["editable"])
        self.assertEqual(data["title"], "greeting")
        self.assertEqual({t["id"].split("/")[1]: t["state"] for t in data["tasks"]},
                         {"0000": "complete", "0001": "refinement"})
        self.assertEqual(data["tasks"][1]["depends"], [f"{wid}/0000"])

    def merged(self) -> str:
        """A workplan with a task branch on origin, merged by Alice."""
        wid = planned(self.alice, tasks=2, agent=self.agent)
        for n in ("0000", "0001"):
            self.alice.wp("patch", "gen", n, env=self.env)
            self.alice.wp("patch", "accept", n)
        self.alice.git("push", "-q", "origin", "master", f"workplan/{wid}/definition",
                       f"workplan/{wid}/definition:workplan/{wid}/task/0000")
        self.alice.wp("merge")
        return wid

    def heads(self) -> str:
        return self.alice.git("ls-remote", "--heads", "origin")

    def test_publish(self):
        wid = self.merged()
        out = self.alice.wp("publish").stdout
        self.assertIn("pushed master to origin", out)
        self.assertIn(f"deleted workplan/{wid}/definition", out)
        self.assertIn(f"deleted workplan/{wid}/task/0000", out)
        self.assertEqual(self.alice.git("rev-parse", "origin/master"),
                         self.alice.git("rev-parse", "master"))
        self.assertNotIn("workplan/", self.heads())

    def test_publish_stops_when_the_push_fails(self):
        wid = self.merged()
        bob = self.clone("bob")
        bob.write("other.txt", "other\n")
        bob.commit_all("other work")
        bob.git("push", "-q", "origin", "master")
        result = self.alice.wp("publish", ok=False)
        self.assertIn("push", result.stderr)
        self.assertIn(f"workplan/{wid}/definition", self.heads())
        self.assertIn(f"workplan/{wid}/task/0000", self.heads())

    def test_publish_refusals(self):
        wid = planned(self.alice, tasks=2, agent=self.agent)
        result = self.alice.wp("publish", wid, ok=False)
        self.assertIn("publish runs with master checked out", result.stderr)
        self.alice.git("switch", "-q", "master")
        result = self.alice.wp("publish", wid, ok=False)
        self.assertIn(f"{wid} is not merged into master", result.stderr)


if __name__ == "__main__":
    unittest.main()
