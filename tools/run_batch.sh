#!/usr/bin/env bash
# N fresh runs of one state, one tally. Usage: tools/run_batch.sh <state> <n> <outroot> [--prompt id] [--base REF] [--model M]
# Each run: <outroot>/<state>/run<i>/ (see run_one.sh). Prints one line per run and a per-check tally.
set -euo pipefail
export CLAUDE_CONFIG_DIR="${CLEAN_CONFIG_DIR:-$HOME/experiments/L7-experiments/claude-clean}"; export CLAUDE_CODE_DISABLE_CLAUDE_MDS=1   # isolation, same as run_one.sh
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STATE="$1"; N="$2"; ROOT="$3"; shift 3
for i in $(seq 1 "$N"); do
  D="$ROOT/$STATE/run$i"
  "$HERE/run_one.sh" --state "$STATE" --out "$D" "$@" >/dev/null || echo "run$i: harness error" >&2
  python3 - "$D" "$i" <<'PYEOF'
import json, sys, pathlib
d, i = pathlib.Path(sys.argv[1]), sys.argv[2]
try:
    g = json.load(open(d / "grade.json")); s = json.load(open(d / "summary.json"))
    print(f"run{i}: {g['score']}/6 missed={g['missed']} skill_loaded={s.get('skill_loaded')} dur_ms={s.get('duration_ms')} cost={s.get('total_cost_usd')}")
except Exception as e:
    print(f"run{i}: no result ({e})")
PYEOF
done
python3 - "$ROOT/$STATE" <<'PYEOF'
import json, sys, pathlib
tot, n = {}, 0
for g in sorted(pathlib.Path(sys.argv[1]).glob("run*/grade.json")):
    n += 1
    for k, v in json.load(open(g))["checks"].items():
        tot[k] = tot.get(k, 0) + bool(v)
print("TALLY", n, "runs:", ", ".join(f"{k} {v}/{n}" for k, v in tot.items()))
PYEOF
