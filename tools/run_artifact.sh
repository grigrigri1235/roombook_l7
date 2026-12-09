#!/usr/bin/env bash
# "Deploy" an artifact onto this machine and smoke-test it over HTTP. Used by deploy.yml and by hand.
# Usage: tools/run_artifact.sh <artifact.tar.gz> [port=8080]
# Needs pytest on PATH (python -m pytest). Smoke tests come from the checkout, the server from the artifact.
set -euo pipefail
ART="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
PORT="${2:-8080}"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP="$(mktemp -d)"
trap 'kill "${PID:-}" 2>/dev/null || true; rm -rf "$APP"' EXIT
tar -xzf "$ART" -C "$APP"
VERSION="$(cat "$APP/VERSION")"
echo "deploying $(basename "$ART") sha256=$(sha256sum "$ART" | cut -c1-12) version=$VERSION"
python - "$APP/config/default.json" "$PORT" <<'PY'
import json, sys
path, port = sys.argv[1], int(sys.argv[2])
cfg = json.load(open(path))
cfg["server"]["port"] = port
json.dump(cfg, open(path, "w"), indent=2)
PY
(cd "$APP" && exec python src/server.py) > "$APP/server.log" 2>&1 &
PID=$!
for _ in $(seq 1 50); do
  curl -fs "http://127.0.0.1:$PORT/rooms" >/dev/null 2>&1 && break
  kill -0 "$PID" 2>/dev/null || { cat "$APP/server.log"; echo "server died" >&2; exit 1; }
  sleep 0.2
done
cd "$REPO"
BASE_URL="http://127.0.0.1:$PORT" EXPECTED_VERSION="$VERSION" python -m pytest tests/smoke -m smoke -s -q -p no:cacheprovider
