#!/usr/bin/env bash
# Baseline state: main, clean tree. Keeps .venv.
set -euo pipefail
cd "${DEMO_ROOT:?run through reset.sh}"
git reset -q --hard
git checkout -q -f main
git clean -fdq   # ignored files (.venv, .env) stay
