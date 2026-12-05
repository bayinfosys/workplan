"""PROTOCOL.md gives every protocol command as git commands."""

import re
import sys
import unittest
from pathlib import Path

from support import SRC

sys.path.insert(0, str(SRC))

from workplan import agent  # noqa: E402
from workplan import reply as replies  # noqa: E402
from workplan.commands import registry  # noqa: E402

PROTOCOL = SRC.parent / "PROTOCOL.md"


class Protocol(unittest.TestCase):
    def test_the_protocol_commands(self):
        self.assertEqual(sorted(c.name for c in registry.commands if c.protocol), sorted([
            "init", "new", "edit", "merge", "publish", "release", "task add", "task gen", "task edit", "task drop",
            "patch gen", "patch apply", "patch accept", "patch reject",
            "patch drop"]))

    @unittest.skipUnless(PROTOCOL.is_file() and "\n## wp " in PROTOCOL.read_text(),
                         "PROTOCOL.md gives no commands yet")
    def test_each_has_a_section(self):
        headings = [line[3:].strip() for line in PROTOCOL.read_text().splitlines()
                    if line.startswith("## ")]
        for command in registry.commands:
            if command.protocol:
                self.assertIn(f"wp {command.name}", headings)

    def test_the_reply_examples_parse(self):
        text = PROTOCOL.read_text()
        section = text[text.index("\n### Replies\n"):text.index("\n## 4. ")]
        tasks, patch = re.findall(r"^(`{3,})text\n(.*?)^\1$", section, re.S | re.M)
        wid = "2026-11-24-one-package"
        files = agent.parse_files(tasks[1], wid)
        self.assertEqual(sorted(files), [f"workplans/{wid}/{n}/{f}" for n in ("0003", "0004")
                                         for f in ("BREAKDOWN.md", "TASK.md")])
        self.assertTrue(files[f"workplans/{wid}/0004/TASK.md"].startswith("# Document the settings\n"))
        message, diff = replies.patch(patch[1], f"{wid}/0004")
        self.assertEqual(message, f"{wid}/0004 Document the settings")
        self.assertTrue(diff.startswith("--- a/README.md\n+++ b/README.md\n@@ -1 +1,3 @@\n"))


if __name__ == "__main__":
    unittest.main()
