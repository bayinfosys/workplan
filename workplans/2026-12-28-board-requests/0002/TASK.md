# Keep raw files, and read only those that exist

The GitHub provider reads each file once in a browser session, and
requests only the task documents the tree lists.

Effects:

- src/workplan/web/github.js: raw() keeps a file in sessionStorage by its
  address, which names a commit
- showTask() gives "" for a document that is not in the tree, without a
  request
- REFERENCE.md: files are kept for the browser session

Depends: 0000
Change: fix
Audience: users
