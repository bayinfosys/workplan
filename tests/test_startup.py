"""What a command loads before it runs."""

import subprocess
import sys
import unittest

from support import SRC


def loaded(code: str) -> set[str]:
    """The modules loaded after running code with the package importable."""
    out = subprocess.run([sys.executable, "-c", code + "; import sys; print(*sys.modules)"],
                         capture_output=True, text=True, check=True,
                         env={"PYTHONPATH": str(SRC)}).stdout
    return set(out.split())


class Startup(unittest.TestCase):
    @unittest.skipUnless((SRC / "workplan" / "_version.py").is_file(),
                         "the package was never installed, so _version.py is not written")
    def test_the_version_comes_from_its_file(self):
        self.assertNotIn("importlib.metadata", loaded("import workplan"))

    def test_the_model_client_and_the_server_load_when_used(self):
        modules = loaded("import workplan.commands")
        for name in ("workplan.llm", "workplan.serve", "urllib.request", "http.server"):
            self.assertNotIn(name, modules)


if __name__ == "__main__":
    unittest.main()
