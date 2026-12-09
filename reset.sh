#!/usr/bin/env bash
# Put the demo repo into one named state: ./reset.sh <state>
# Each state is a script in states/<state>.sh. Run ./reset.sh with no argument to list them.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
S="${1:-}"
if [ -z "$S" ] || [ ! -f "$HERE/states/$S.sh" ]; then
  echo "usage: reset.sh <state>" >&2
  echo "states:" >&2
  for f in "$HERE"/states/*.sh; do [ -e "$f" ] && echo "  $(basename "$f" .sh)" >&2; done
  exit 2
fi
cd "$HERE"
export DEMO_ROOT="$HERE"
exec bash "$HERE/states/$S.sh" "${@:2}"
