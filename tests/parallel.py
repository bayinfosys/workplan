"""Run the test modules in parallel, one process each.

    python tests/parallel.py [-j N] [MODULE ...]

Each module runs as `python -m unittest MODULE` in tests/, so a module
sees only its own temporary repositories. The output of a module that
fails is printed whole; the others give one line.
"""

import argparse
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(module: str) -> tuple[str, int, float, str]:
    start = time.perf_counter()
    result = subprocess.run([sys.executable, "-m", "unittest", "-q", module], cwd=HERE,
                            capture_output=True, text=True)
    return module, result.returncode, time.perf_counter() - start, result.stderr + result.stdout


def main() -> int:
    parser = argparse.ArgumentParser(description="run the test modules in parallel")
    parser.add_argument("-j", type=int, default=os.cpu_count() or 2, help="processes at once")
    parser.add_argument("modules", nargs="*", help="modules to run; all when left out")
    args = parser.parse_args()
    modules = args.modules or sorted(p.stem for p in HERE.glob("test_*.py"))

    start, failed, tests = time.perf_counter(), [], 0
    with ThreadPoolExecutor(max_workers=args.j) as pool:
        for module, code, seconds, output in pool.map(run, modules):
            ran = re.search(r"^Ran (\d+) tests?", output, re.M)
            tests += int(ran[1]) if ran else 0
            print(f"{'ok' if code == 0 else 'FAILED':6} {module:20} {seconds:5.1f}s")
            if code != 0:
                failed.append((module, output))
    for module, output in failed:
        print(f"\n===== {module} =====\n{output}")
    print(f"\n{tests} tests in {len(modules)} modules, {time.perf_counter() - start:.1f}s: "
          + (f"{len(failed)} failed" if failed else "OK"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
