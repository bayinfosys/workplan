# The write lock is free when a reply is sent

serve sends a write's reply after it releases the write lock.

Effects:

- src/workplan/serve.py: answer() returns (status, body) and sends
  nothing; api() sends it after the finally that releases the lock;
  GET sends answer()'s result as before; the module docstring says the
  lock is released before the reply
- tests/test_serve.py: a server run in-process records whether the lock
  is held at each reply; a PUT of NOTES.md answers 200 with the lock
  free

Depends: none
Change: fix
Audience: users
