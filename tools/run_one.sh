#!/usr/bin/env bash
# One agent run in a FRESH standalone copy of the repo.
#   tools/run_one.sh --state baseline|skills-good|skills-vague --prompt <id> --out <dir> [--base main] [--model sonnet] [--dry-run]
# Steps: clone base ref -> apply state -> strip the answer key (grader, states, prompts) -> fresh git history
#        -> run `claude -p` in the copy -> save trace + timing in <out>.
# Output (<out>): work/ (the copy) prompt.txt cmd.txt trace.jsonl stderr.txt meta.env
# Env: CLAUDE_BIN (default claude; tests use a fake), PY_VENV (dir with bin/python; default demo/.venv),
#      NO_GRADE=1 skips grading; PY (grader interpreter, default $PY_VENV/bin/python).
#      ALLOWED_TOOLS (default below), EXTRA_ARGS. D12: model sonnet. NEVER --bare (it skips skills).
set -euo pipefail
# ISOLATION (mandatory): every claude call uses a clean config dir, so the teacher's ~/.claude (CLAUDE.md, personal skills) never loads.
export CLAUDE_CONFIG_DIR="${CLEAN_CONFIG_DIR:-$HOME/experiments/L7-experiments/claude-clean}"
# CLAUDE_CONFIG_DIR alone does NOT hide ~/.claude/CLAUDE.md (W3.8 test: model quoted it). This does (re-tested: "NONE"). It also skips a project CLAUDE.md (the demo repo has none).
export CLAUDE_CODE_DISABLE_CLAUDE_MDS=1
[ -d "$CLAUDE_CONFIG_DIR" ] || { echo "no clean config dir: $CLAUDE_CONFIG_DIR" >&2; exit 2; }
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STATE="" PROMPT_ID="endpoint" OUT="" BASE="main" MODEL="sonnet" DRY=0
while [ $# -gt 0 ]; do case "$1" in
  --state) STATE="$2"; shift 2;; --prompt) PROMPT_ID="$2"; shift 2;; --out) OUT="$2"; shift 2;;
  --base) BASE="$2"; shift 2;; --model) MODEL="$2"; shift 2;; --dry-run) DRY=1; shift;;
  *) echo "unknown arg: $1" >&2; exit 2;; esac; done
[ -n "$STATE" ] && [ -n "$OUT" ] || { echo "usage: run_one.sh --state S --prompt ID --out DIR [--base REF] [--model M] [--dry-run]" >&2; exit 2; }
[ ! -e "$OUT/work" ] || { echo "refusing: $OUT/work exists (fresh copy per run)" >&2; exit 2; }

# venv: the clone has none; link the demo one (git-ignored) and put it first on PATH.
PY_VENV="${PY_VENV:-$HOME/experiments/L7-experiments/demo/.venv}"
[ -x "$PY_VENV/bin/python" ] || { echo "no venv at $PY_VENV (set PY_VENV)" >&2; exit 2; }

mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"; WORK="$OUT/work"
# prompt text: first fenced block under "### <id>"
awk -v id="$PROMPT_ID" '$0=="### "id{f=1;next} f&&/^```/{c++; if(c==2)exit; next} f&&c==1' "$SRC/prompts.md" > "$OUT/prompt.txt"
[ -s "$OUT/prompt.txt" ] || { echo "prompt id not found: $PROMPT_ID" >&2; exit 2; }

git clone -q --local --branch "$BASE" "$SRC" "$WORK"
git -C "$WORK" config core.autocrlf false
[ -f "$WORK/states/$STATE.sh" ] || { echo "no state $STATE in $BASE" >&2; exit 2; }
DEMO_ROOT="$WORK" DEMO_BASE="$BASE" bash "$WORK/states/$STATE.sh" >"$OUT/state.log" 2>&1

# strip the answer key, then start a new history so `git log` shows nothing of it
( cd "$WORK"
  rm -rf states reset.sh prompts.md tools/grade_endpoint.py tools/run_one.sh tools/run_batch.sh \
         tools/trace_summary.py tools/trigger_check.py tools/selftest_grader.sh tools/testdata
  rmdir tools 2>/dev/null || true
  rm -rf .git && git init -q -b main && git config core.autocrlf false
  git config user.email run@example.invalid && git config user.name run
  git add -A && git commit -q -m "run base" )
BASE_SHA="$(git -C "$WORK" rev-parse HEAD)"
ln -s "$PY_VENV" "$WORK/.venv"   # ignored by .gitignore

ALLOWED="${ALLOWED_TOOLS:-Skill Read Glob Grep Edit Write Bash(python:*) Bash(python3:*) Bash(git status:*) Bash(git diff:*) Bash(ls:*) Bash(cat:*) Bash(grep:*)}"
CLAUDE_BIN="${CLAUDE_BIN:-claude}"
set -f   # no globbing of Bash(python:*) when splitting ALLOWED
# shellcheck disable=SC2206
CMD=("$CLAUDE_BIN" -p "$(cat "$OUT/prompt.txt")" --model "$MODEL" --output-format stream-json --verbose
     --permission-mode acceptEdits --allowedTools $ALLOWED --no-session-persistence ${EXTRA_ARGS:-})
set +f
printf '%q ' "${CMD[@]}" > "$OUT/cmd.txt"; echo >> "$OUT/cmd.txt"
{ echo "STATE=$STATE"; echo "PROMPT_ID=$PROMPT_ID"; echo "MODEL=$MODEL"; echo "BASE_REF=$BASE"; echo "BASE_SHA=$BASE_SHA"; } > "$OUT/meta.env"
if [ "$DRY" = 1 ]; then echo "dry-run: copy ready at $WORK; command in $OUT/cmd.txt"; exit 0; fi

T0=$(date +%s.%N)
set +e
( cd "$WORK" && PATH="$PY_VENV/bin:$PATH" "${CMD[@]}" >"$OUT/trace.jsonl" 2>"$OUT/stderr.txt" </dev/null )
RC=$?
set -e
T1=$(date +%s.%N)
{ echo "AGENT_RC=$RC"; echo "WALL_SECONDS=$(awk -v a="$T0" -v b="$T1" 'BEGIN{printf "%.1f", b-a}')"; } >> "$OUT/meta.env"
# W1.7: score the copy and summarise the trace (time / tokens only if the trace reports them)
if [ "${NO_GRADE:-0}" != 1 ]; then
  "${PY:-$PY_VENV/bin/python}" "$SRC/tools/grade_endpoint.py" --repo "$WORK" --base "$BASE_SHA" --py "${PY:-$PY_VENV/bin/python}" --json > "$OUT/grade.json" || true
  python3 "$SRC/tools/trace_summary.py" "$OUT/trace.jsonl" > "$OUT/summary.json" || true
fi
echo "run done: rc=$RC out=$OUT"
