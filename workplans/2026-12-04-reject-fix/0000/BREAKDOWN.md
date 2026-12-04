# Breakdown

1. ops.py: `_uncommitted(tid, master)`, the check accept makes;
   apply, reject and drop_patch take master and call it first; accept
   calls it in place of its own lines.
2. commands.py: pass ctx.master to the three.
3. PROTOCOL.md: the four sections.
4. tests/test_fixes.py: the test, in Guards.
