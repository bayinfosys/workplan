# Stop at a rate limit, and report failed reads

github.js reports a limited or failed request as an error, and sends
nothing more to a limited host until the limit ends.

Effects:

- src/workplan/web/github.js: get() and raw() send through one function;
  a 429, or a 403 with retry-after or with no calls remaining, starts a
  limit for that host, kept in memory and in sessionStorage
- during a limit a request to that host fails at once, with the time the
  limit ends; replies already kept are still used
- raw() returns "" for a 404 only; any other failure is an error, so a
  failed read of a workplan is not kept
- REFERENCE.md: The page says what happens at a limit

Depends: none
Change: fix
Audience: users
