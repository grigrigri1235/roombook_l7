#!/usr/bin/env bash
# Build the deploy artifact once: git archive of <ref> + a VERSION file.
# Usage: tools/build_artifact.sh [ref=HEAD] [outdir=dist]
# Prints: the file path, the version and its sha256. The same ref always gives the same hash.
set -euo pipefail
REF="${1:-HEAD}"
OUT="${2:-dist}"
git rev-parse --verify -q "$REF^{commit}" >/dev/null || { echo "unknown ref: $REF" >&2; exit 2; }
VERSION="$(git show "$REF:src/server.py" | sed -n 's/^VERSION = "\(.*\)"$/\1/p')"
[ -n "$VERSION" ] || { echo "$REF has no VERSION in src/server.py" >&2; exit 2; }
STAMP="$(git log -1 --format=%ct "$REF")"      # commit time, not build time: keeps the bytes stable
mkdir -p "$OUT"
FILE="$(cd "$OUT" && pwd)/roombook-$VERSION.tar.gz"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git archive "$REF" | tar -x -C "$TMP"
printf '%s\n' "$VERSION" > "$TMP/VERSION"
tar -C "$TMP" --sort=name --mtime="@$STAMP" --owner=0 --group=0 --numeric-owner -cf - . | gzip -n > "$FILE"
echo "artifact $FILE"
echo "version  $VERSION"
echo "sha256   $(sha256sum "$FILE" | cut -d' ' -f1)"
