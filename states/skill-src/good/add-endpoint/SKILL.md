---
name: add-endpoint
description: >-
  Adds an HTTP endpoint to roombook our way: api.py, server.py, README, test.
  Use when asked to add or expose an API route, even if the user never says "endpoint".
---

# Add an endpoint

Read `README.md` and the top of `src/server.py` first. Touch all five places.

1. `src/api.py`: add the function. Bad input or unknown id raises `BookingError`.
2. `src/server.py`: add the route inside `app()`, before the 404 fallthrough.
3. `src/server.py`: add the route to the docstring list at the top.
4. `README.md`: add a row to the API table, e.g. `| GET | /bookings/{id} | Get one booking |`.
5. Tests: one in `tests/test_api.py` for the function, one in `tests/test_e2e.py` for the route.
6. Run `python -m pytest` and `python -m ruff check .`. Fix until both are clean.
7. Summarize: the five places changed, the pytest result, and any status-code choice you made.

## Gotchas

- README is skipped most often: agents that never open it never add the row.
  Open it in step 1, edit it in step 4.
- `tests/test_api.py` calls `api.py` directly and never touches `server.py`, so
  a wrong route or status passes. Test over HTTP in `tests/test_e2e.py`
  (the `port` fixture), covering the success and the 404 case.
- A partial run is not a pass. CI runs the whole suite and `ruff check .`.
  Run both in full before saying done; never report from one test file.
- Errors: `app()` maps every `BookingError` to 400. Do not change that and do
  not wrap the new route in a catch-all that turns every `BookingError` into 404,
  because it would hide future validation errors. Return 404 only for
  "no such booking" and let other `BookingError`s reach the existing 400 handler.
  Do not add an exception subclass for it. Say in the summary what a cancelled booking returns.
- Run tests as `python -m pytest`. `.venv/bin/python ...`, heredocs (`cat > f <<EOF`)
  and `||` or pipe chains are denied here. If a command is denied, switch to
  `python -m ...`; do not retry the same command. Use Edit/Write to create files.
