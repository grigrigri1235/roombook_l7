#!/usr/bin/env bash
# Marker checks for slide 29. Run from the demo root with the venv active (or PYTHON=...).
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
PY="${PYTHON:-python}"
fail=0
ok()  { echo "ok:   $1"; }
bad() { echo "FAIL: $1"; fail=1; }

q=$($PY -m pytest --collect-only -q -m quarantine 2>&1)
echo "$q" | grep -q "tests/flaky/test_sleep.py::test_result_is_ready" && ! echo "$q" | grep -qv "tests/flaky\|^$\|selected\|deselected\|collected\|no tests ran\|warning\|^-" \
  && ok "-m quarantine selects only the flaky tests" || bad "-m quarantine"

n=$($PY -m pytest --collect-only -q -m "not quarantine" 2>&1 | grep -c "tests/flaky")
[ "$n" = 0 ] && ok '-m "not quarantine" has no flaky test' || bad '-m "not quarantine"'

n=$($PY -m pytest --collect-only -q 2>&1 | grep -c "tests/flaky")
[ "$n" = 0 ] && ok "plain run skips the flaky tests" || bad "plain run"

n=$($PY -m pytest --collect-only -q tests/flaky 2>&1 | grep -c "tests/flaky/.*::")
[ "$n" = 4 ] && ok "naming tests/flaky runs all 4" || bad "tests/flaky ($n tests)"

tmp=tests/_typo_marker_check.py
trap 'rm -f "$tmp"' EXIT
printf 'import pytest\n\n\n@pytest.mark.quarntine\ndef test_x():\n    pass\n' > "$tmp"
out=$($PY -m pytest "$tmp" 2>&1); rc=$?
[ "$rc" != 0 ] && echo "$out" | grep -q "'quarntine' not found in" \
  && ok "marker typo is an error (--strict-markers)" || bad "typo check (rc=$rc)"

exit $fail
