#!/usr/bin/env bash
# Baseline: main, clean tree, NO skill. (Part 3: "without the skill")
set -euo pipefail
cd "${DEMO_ROOT:?run through reset.sh}"
git reset -q --hard
git checkout -q -f "${DEMO_BASE:-main}"
git clean -fdq   # also removes .claude/; ignored files (.venv, .env) stay
[ ! -e .claude/skills ] || { echo "baseline: .claude/skills still exists" >&2; exit 1; }
echo "state baseline: no skills installed"
