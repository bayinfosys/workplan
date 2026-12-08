# Breakdown

1. In page(), set SIGPIPE to SIG_IGN around the pager's run, and
   restore it in a finally.
2. The test runs `wp patch show` with its standard output on a pty
   from os.openpty() and PAGER=true.
