#!/usr/bin/env bash
# Skill state, VAGUE description ("Helps with the API."). Part 3: slide 66 left.
# Installs states/skill-src/vague/add-endpoint -> .claude/skills/add-endpoint (Claude Code project skill).
# The skill text is a PLACEHOLDER until W3.10 replaces states/skill-src/{good,vague}/add-endpoint/SKILL.md (same body, only the description differs).
set -euo pipefail
cd "${DEMO_ROOT:?run through reset.sh}"
git reset -q --hard
git checkout -q -f "${DEMO_BASE:-main}"
git clean -fdq
mkdir -p .claude/skills
cp -r states/skill-src/vague/add-endpoint .claude/skills/add-endpoint
grep -q PLACEHOLDER .claude/skills/add-endpoint/SKILL.md && echo "NOTE: placeholder skill (final one is W3.10)" >&2
echo "state skills-vague: .claude/skills/add-endpoint installed (vague description)"
