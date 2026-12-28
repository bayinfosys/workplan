# Breakdown

1. send() in github.js, with the limit per host; get() and raw() use it.
2. raw(): "" for 404, an error otherwise; its callers drop `|| ""`.
3. REFERENCE.md, the GitHub provider paragraph.
