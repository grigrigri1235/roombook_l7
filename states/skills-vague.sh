#!/usr/bin/env bash
# Skill state, VAGUE description ("Helps with the API."). Part 3: slide 66 left.
# Installs states/skill-src/vague/add-endpoint -> .claude/skills/add-endpoint (Claude Code project skill).
# Skill text: final (W3.10); same body as good, only the description differs.
set -euo pipefail
cd "${DEMO_ROOT:?run through reset.sh}"
git reset -q --hard
git checkout -q -f "${DEMO_BASE:-main}"
git clean -fdq
mkdir -p .claude/skills
cp -r states/skill-src/vague/add-endpoint .claude/skills/add-endpoint
echo "state skills-vague: .claude/skills/add-endpoint installed (vague description)"
