#!/usr/bin/env bash
# Demo A2 (slides 13-14): main plus a branch `broken-wiring` where SqliteStore saves
# the user in the room_id column. Run: ./reset.sh A2
set -euo pipefail
cd "${DEMO_ROOT:?run through reset.sh}"
git reset -q --hard
git checkout -q -f main
git clean -fdq   # ignored files (.venv, .env) stay
git branch -D broken-wiring >/dev/null 2>&1 || true
git checkout -q -b broken-wiring
git apply states/broken-wiring.patch
git -c user.name="Roombook Dev" -c user.email="dev@roombook.example" \
  commit -q -am "sqlite: store the booking row"
git checkout -q main
echo "A2 ready: on main, branch 'broken-wiring' holds the bug."
echo "  git switch broken-wiring"
echo "  python -m pytest tests/test_booking_mocked_store.py -v"
echo "  python -m pytest tests/test_booking_sqlite.py -v --tb=short"
echo "  git switch main"
