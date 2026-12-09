---
name: add-endpoint
description: Helps with the API.
---

<!-- PLACEHOLDER: stand-in body so the states work. W3.10 writes the real skill (steps + gotchas from the no-skill dev runs). Keep the vague copy's body identical. -->

# Add an endpoint

1. Add a function in `src/api.py` (raise `BookingError` for a bad request).
2. Add the route in `app()` in `src/server.py`.
3. Add the route to the docstring list at the top of `src/server.py`.
4. Add a row to the API table in `README.md`.
5. Add a test in `tests/`, then run `python -m pytest -q`.
