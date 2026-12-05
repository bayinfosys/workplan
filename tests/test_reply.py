"""The reply format, read and written, with no repository."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from workplan import reply as replies  # noqa: E402
from workplan.git import Fail  # noqa: E402

FILES = {
    "workplans/2026-01-02-demo/0000/TASK.md": "# Say goodbye\n\nEffects:\n\n- app.txt says goodbye\n",
    "workplans/2026-01-02-demo/0000/BREAKDOWN.md": "# Breakdown\n\n1. Edit app.txt.\n",
    "src/app.py": "print('hello')\n",
}
DIFF = "--- a/app.txt\n+++ b/app.txt\n@@ -1 +1 @@\n-hello\n+goodbye\n"
TID = "2026-01-02-demo/0000"


class Files(unittest.TestCase):
    def test_round_trip(self):
        text = "\n".join(replies.block(path, body) for path, body in FILES.items())
        self.assertEqual(replies.files(text), FILES)

    def test_fences_and_a_preamble(self):
        text = "Here are the tasks.\n\n" + "\n".join(
            replies.block(path, "```markdown\n" + body + "```") for path, body in FILES.items())
        self.assertEqual(replies.files(text), FILES)

    def test_a_file_left_out(self):
        text = replies.block("a.md", "A\n") + "\n" + replies.omitted("b.md", "context limit")
        self.assertEqual(replies.files(text), {"a.md": "A\n"})
        self.assertIn("===== b.md (left out: context limit) =====", text)


class Patch(unittest.TestCase):
    def test_each_form(self):
        forms = {
            "fenced": f"{TID} Say goodbye\n\n```diff\n{DIFF}```\n",
            "bare": f"{TID} Say goodbye\n\n{DIFF}",
            "prefixed": f"COMMIT_MSG: {TID} Say goodbye\n\n```patch\n{DIFF}```\n",
            "backticks": f"`{TID} Say goodbye`\n\n```\n{DIFF}```\n",
        }
        for name, text in forms.items():
            with self.subTest(name):
                self.assertEqual(replies.patch(text, TID), (f"{TID} Say goodbye", DIFF))

    def test_no_message_and_no_diff(self):
        self.assertEqual(replies.patch(DIFF, TID), ("", DIFF))
        self.assertEqual(replies.patch("No diff here.", TID), ("", ""))

    def test_another_task_named(self):
        other = "2026-01-02-demo/0001 Something else"
        self.assertEqual(replies.patch(f"{other}\n\n{DIFF}", TID)[0], other)


class Read(unittest.TestCase):
    def test_a_request_gives_the_text(self):
        self.assertEqual(replies.read("the text", interactive=False), "the text")
        with self.assertRaises(Fail):
            replies.read("", interactive=False)

    def test_a_file(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
            f.write("from a file\n")
        self.assertEqual(replies.read(f.name, interactive=True), "from a file\n")
        Path(f.name).unlink()
        with self.assertRaises(Fail):
            replies.read(f.name, interactive=True)


if __name__ == "__main__":
    unittest.main()
