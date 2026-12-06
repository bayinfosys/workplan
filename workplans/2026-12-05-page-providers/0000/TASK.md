# The provider interface and the local provider

The page reads and writes through a provider chosen by host, and wp
serve is the localhost provider.

Effects:

- api.js documents the interface, reads host (default localhost) and
  makes the provider; an unknown host gives a provider that refuses
- local.js: localProvider, from api.js, with host, label, ready,
  notReady and capabilities {write: true, refresh: 5000, states: null}
- app.js and review.js use api.ready, api.notReady and
  api.capabilities in place of api.token and REFRESH_MS; New
  workplan, Start and the backlog hint follow capabilities.write; the
  Board shows the columns in capabilities.states; depends, effects,
  trailers, goal, tasks and stat may be null
- a read-only provider's notice reads "Read-only: read from <label>."
- index.html loads its files by relative path; serve.py serves
  local.js; test_serve.py fetches api.js and local.js

Depends: none
Change: refactor
Audience: developers
