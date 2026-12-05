"""Hooks: pre-<command> and post-<command> around each protocol command."""

import json
import tempfile
import unittest
from pathlib import Path

from support import Repo


class Hooks(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.repo.write("app.txt", "hello\n")
        self.repo.commit_all("app")
        self.repo.wp("init")
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "out"

    def tearDown(self):
        self.repo.cleanup()
        self.tmp.cleanup()

    def refs(self) -> tuple:
        return (self.repo.git("for-each-ref"), self.repo.git("rev-parse", "HEAD"),
                self.repo.git("status", "--porcelain"))

    def test_none_set(self):
        result = self.repo.wp("new", "greeting", "-m", "a goal")
        self.assertNotIn("running", result.stderr)

    def test_post_hook_environment_and_input(self):
        hook = (f'cat > {self.out}.json; '
                f'echo "$WP_HOOK|$WP_COMMAND|$WP_BRANCH|$WP_WORKPLAN|$WP_COMMIT" > {self.out}')
        result = self.repo.wp("new", "greeting", "-m", "a goal",
                              env={"WORKPLAN_HOOK_POST_NEW": hook})
        self.assertIn("running post-new: ", result.stderr)
        wid = self.repo.git("branch", "--show-current").split("/")[1]
        commit = self.repo.git("rev-parse", "--short", "HEAD")
        self.assertEqual(self.out.read_text().strip(),
                         f"post-new|new|workplan/{wid}/definition|{wid}|{commit}")
        data = json.loads(Path(f"{self.out}.json").read_text())
        self.assertEqual(data["workplan"], wid)

    def test_pre_hook_input_is_the_arguments(self):
        self.repo.wp("new", "greeting", "-m", "a goal",
                     env={"WORKPLAN_HOOK_PRE_NEW": f"cat > {self.out}"})
        data = json.loads(self.out.read_text())
        self.assertEqual((data["name"], data["goal"]), ("greeting", "a goal"))

    def test_a_failing_pre_hook_stops_the_command(self):
        before = self.refs()
        result = self.repo.wp("new", "greeting", "-m", "a goal", ok=False,
                              env={"WORKPLAN_HOOK_PRE_NEW": "echo not now; exit 4"})
        self.assertIn("pre-new failed (exit 4): echo not now; exit 4\nnot now\nnothing done",
                      result.stderr)
        self.assertEqual(before, self.refs())

    def test_a_failing_post_hook_fails_the_command_and_keeps_its_change(self):
        result = self.repo.wp("new", "greeting", "-m", "a goal", ok=False,
                              env={"WORKPLAN_HOOK_POST_NEW": "exit 2"})
        self.assertIn("post-new failed (exit 2): exit 2\nnew is done; nothing is undone",
                      result.stderr)
        self.assertTrue(self.repo.git("branch", "--show-current").startswith("workplan/"))
        self.assertTrue(self.repo.git("log", "-1", "--format=%s").endswith(" workplan"))

    def test_a_hook_that_ignores_its_input_fails_with_its_output(self):
        result = self.repo.wp("new", "greeting", "-m", "x" * 100000, ok=False,
                              env={"WORKPLAN_HOOK_PRE_NEW": "exit 4"})
        self.assertIn("pre-new failed (exit 4): exit 4\nnothing done", result.stderr)

    def test_the_config_table(self):
        config = self.repo.path / "workplans" / "config.toml"
        config.write_text(config.read_text().replace(
            "[hooks]\n", f'[hooks]\npost-task-add = "echo $WP_TASK > {self.out}"\n'))
        self.repo.commit_all("a hook")
        self.repo.wp("new", "greeting", "-m", "a goal")
        self.repo.wp("task", "add", "Say goodbye", "-m", "app.txt says goodbye")
        self.assertTrue(self.out.read_text().strip().endswith("/0000"))
        # the environment overrides the table; empty is no hook
        self.out.unlink()
        self.repo.wp("task", "add", "Say more", "-m", "more",
                     env={"WORKPLAN_HOOK_POST_TASK_ADD": ""})
        self.assertFalse(self.out.exists())

    def test_post_patch_accept(self):
        self.repo.wp("new", "greeting", "-m", "a goal")
        self.repo.wp("task", "add", "Say goodbye", "-m", "app.txt says goodbye")
        wid = self.repo.git("branch", "--show-current").split("/")[1]
        self.repo.write("app.txt", "goodbye\n")
        diff = self.repo.git("diff")
        self.repo.git("checkout", "-q", "--", "app.txt")
        reply = f"{wid}/0000 Say goodbye\n\n```diff\n{diff}\n```\n"
        self.repo.wp("patch", "gen", "0000", "--reply", input=reply)
        hook = f'echo "$WP_TASK|$WP_WORKPLAN|$WP_COMMIT" > {self.out}'
        self.repo.wp("patch", "accept", "0000", env={"WORKPLAN_HOOK_POST_PATCH_ACCEPT": hook})
        commit = self.repo.git("rev-parse", "--short", "HEAD")
        self.assertEqual(self.out.read_text().strip(), f"{wid}/0000|{wid}|{commit}")

    def test_an_unknown_hook(self):
        result = self.repo.wp("new", "greeting", "-m", "a goal", ok=False,
                              env={"WORKPLAN_HOOK_PRE_GREETING": "true"})
        self.assertIn("unknown hook pre-greeting in [hooks]", result.stderr)

    def test_prompt_and_reads_run_no_hooks(self):
        self.repo.wp("new", "greeting", "-m", "a goal")
        env = {"WORKPLAN_HOOK_PRE_TASK_GEN": "exit 1"}
        self.assertIn("workplan protocol", self.repo.wp("task", "gen", "--prompt", env=env).stdout)
        self.repo.wp("status", env=env)
        self.repo.wp("show", env=env)


if __name__ == "__main__":
    unittest.main()
