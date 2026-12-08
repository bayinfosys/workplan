# Workplan 2026-12-08-serve-lock: serve lock

serve releases its write lock before it sends a write's reply, so the
next write from the same client is not refused.

## Goal

A client that sends a write as soon as it has the reply to the last
one never gets 409 "another operation is running"; the test suite
passes under load.

## Context

- src/workplan/serve.py: Handler.api() takes the write lock for every
  method but GET, calls answer(), and releases the lock in a finally;
  answer() calls the command and sends the reply itself, inside the
  lock
- tests/test_serve.py: each test drives the server in a subprocess and
  sends each request once the previous reply is read
- the full suite, run in parallel, fails now and then in test_serve with
  `409 != 200: {'error': 'another operation is running'}`, in
  test_the_flow, test_documents and test_plan_and_read_only_workplans;
  the same on master 3c86c52; it stopped `wp patch apply` once, through
  the post-patch-apply hook

## Findings

- the client has the whole reply before the handler's finally runs; on
  a loaded machine its next request takes the lock first, and is
  refused

## Decisions

1. answer() returns the status and the body; api() sends them after the
   lock is released.
2. The test records, from inside the server, whether the lock is held
   when a write's reply is sent, so it fails on the old order every
   time.

## Tasks

0000  The write lock is free when a reply is sent

## Dropped
