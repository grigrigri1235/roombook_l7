#!/usr/bin/env bash
# Demo B: three flaky tests, broken. Keeps .venv.
#   ./reset.sh B          flakes broken (the start of the demo)
#   ./reset.sh B fixed    flakes fixed (applies states/fixed-flakes.patch)
# DEMO_BRANCH overrides the branch to start from (default: main).
set -euo pipefail
cd "${DEMO_ROOT:?run through reset.sh}"
git reset -q --hard
git checkout -q -f "${DEMO_BRANCH:-main}"
git clean -fdq   # ignored files (.venv, .env) stay
if [ "${1:-}" = "fixed" ]; then
  git apply states/fixed-flakes.patch
  echo "state B (fixed): flakes fixed. Run: python -m pytest tests/flaky -q  (20 times: all green)"
else
  echo "state B: tests/flaky is broken on purpose. Triggers:"
  echo "  clock : FLAKY_NOW=2026-12-09T21:00 python -m pytest tests/flaky/test_clock.py -v"
  echo "  shared: python -m pytest tests/flaky/test_shared.py -v --randomly-seed=4"
  echo "  sleep : python -m pytest tests/flaky/test_sleep.py -v   (--reruns 3 turns it green)"
fi
