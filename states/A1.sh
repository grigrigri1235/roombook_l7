#!/usr/bin/env bash
# Demo A1 (slides 11-12): main plus a branch `refactor` with one harmless change.
# The refactor passes the same values to gateway.charge by name. Run: ./reset.sh A1
set -euo pipefail
cd "${DEMO_ROOT:?run through reset.sh}"
git reset -q --hard
git checkout -q -f main
git clean -fdq   # ignored files (.venv, .env) stay
git branch -D refactor >/dev/null 2>&1 || true
git checkout -q -b refactor
git apply states/refactor.patch
git -c user.name="Roombook Dev" -c user.email="dev@roombook.example" \
  commit -q -am "refactor: pass charge arguments by name"
git checkout -q main
echo "A1 ready: on main, branch 'refactor' holds the change."
echo "  python -m pytest tests/test_pay_mock.py -v"
echo "  git switch refactor && git --no-pager diff main -- src/payments/pay.py"
echo "  python -m pytest tests/test_pay_mock.py -v"
echo "  git switch main"
