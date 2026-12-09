#!/usr/bin/env bash
# Skill state, GOOD description (what + when). Part 3: "with the skill", slide 66 right.
# Installs states/skill-src/good/add-endpoint -> .claude/skills/add-endpoint (Claude Code project skill).
# Skill text: final (W3.10).
set -euo pipefail
cd "${DEMO_ROOT:?run through reset.sh}"
git reset -q --hard
git checkout -q -f "${DEMO_BASE:-main}"
git clean -fdq
mkdir -p .claude/skills
cp -r states/skill-src/good/add-endpoint .claude/skills/add-endpoint
echo "state skills-good: .claude/skills/add-endpoint installed (good description)"
