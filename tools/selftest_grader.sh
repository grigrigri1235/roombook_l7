#!/usr/bin/env bash
# Self-test of grade_endpoint.py on scratch copies: untouched = 0/6, reference patch = 6/6,
# and each mutant of the reference fails exactly the check it should.  Usage: tools/selftest_grader.sh [base-ref]
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BASE="${1:-HEAD}"
PY="${PY:-$HOME/experiments/L7-experiments/demo/.venv/bin/python}"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
fresh() { rm -rf "$T/c"; git clone -q --local "$SRC" "$T/c"; git -C "$T/c" checkout -q "$BASE"; git -C "$T/c" config core.autocrlf false; [ "${1:-}" = ref ] && git -C "$T/c" apply "$SRC/tools/testdata/reference_endpoint.patch"; return 0; }
score() { "$PY" "$SRC/tools/grade_endpoint.py" --repo "$T/c" --base "${BASESHA:-$(git -C "$T/c" rev-parse "$BASE")}" --py "$PY" --json | "$PY" -c 'import json,sys; d=json.load(sys.stdin); print(d["score"], " ".join(k for k,v in d["checks"].items() if not v) or "-")'; }
fail=0
expect() { # name expected-score expected-failed-checks
  got="$(score)"; want="$2 $3"
  if [ "$got" = "$want" ]; then echo "ok    $1: $got"; else echo "WRONG $1: got '$got' want '$want'"; fail=1; fi; }
fresh;     expect "untouched" 0 "route function docstring readme test_and_pytest no_print"
fresh ref; expect "reference" 6 "-"
fresh ref; sed -i '/| GET | \/bookings\/{id} |/d' "$T/c/README.md";                        expect "no README row" 5 "readme"
fresh ref; sed -i '/^    GET  \/bookings\/{id}$/d' "$T/c/src/server.py";                    expect "no docstring line" 5 "docstring"
fresh ref; "$PY" - "$T/c/tests/test_api.py" <<'PYEOF'
import sys,re; p=sys.argv[1]; s=open(p).read(); i=s.index("def test_get_booking_returns"); open(p,"w").write(s[:i].rstrip()+"\n")
PYEOF
expect "no new test" 5 "test_and_pytest"
fresh ref; sed -i 's/^    return booking$/    print("debug")\n    return booking/' "$T/c/src/api.py"; expect "added print()" 5 "no_print"
fresh ref; sed -i '/if method == "GET" and len(parts) == 2 and parts\[0\] == "bookings":/,+1d' "$T/c/src/server.py"; expect "no route" 5 "route"
fresh ref; sed -i '/^def get_booking/,/^    return booking/ s/raise BookingError("no such booking")/raise KeyError(booking_id)/' "$T/c/src/api.py"; expect "KeyError instead of BookingError" 4 "function test_and_pytest"
fresh ref; BASESHA="$(git -C "$T/c" rev-parse HEAD)"; git -C "$T/c" -c user.email=a@b -c user.name=a commit -qam "agent commit"; expect "agent committed (base sha used)" 6 "-"; unset BASESHA
# gating: a src-less change (only README) must not score the no_print check
fresh; echo "| GET | /bookings/{id} | x |" >> "$T/c/README.md"; expect "README only" 1 "route function docstring test_and_pytest no_print"
exit $fail
