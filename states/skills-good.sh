#!/usr/bin/env bash
# Skill state, GOOD description (what + when). Part 3: "with the skill", slide 66 right.
# Installs states/skill-src/good/add-endpoint -> .claude/skills/add-endpoint (Claude Code project skill).
# The skill text is a PLACEHOLDER until W3.10 replaces states/skill-src/good/add-endpoint/SKILL.md.
set -euo pipefail
cd "${DEMO_ROOT:?run through reset.sh}"
git reset -q --hard
git checkout -q -f "${DEMO_BASE:-main}"
git clean -fdq
mkdir -p .claude/skills
cp -r states/skill-src/good/add-endpoint .claude/skills/add-endpoint
grep -q PLACEHOLDER .claude/skills/add-endpoint/SKILL.md && echo "NOTE: placeholder skill (final one is W3.10)" >&2
echo "state skills-good: .claude/skills/add-endpoint installed (good description)"
