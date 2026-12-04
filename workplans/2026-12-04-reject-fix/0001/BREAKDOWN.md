# Breakdown

1. ops.accept: the patch's paths from `git apply --numstat -z`; the
   staged paths from `git diff --cached --name-only -z`, after the
   task's files are added; return commit and also.
2. commands.py: render the extra lines; return accept's dict.
3. PROTOCOL.md and README.md.
4. tests/test_fixes.py: the test.
