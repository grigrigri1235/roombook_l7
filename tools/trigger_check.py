#!/usr/bin/env python3
"""Did Claude Code load a skill in this run?  (W3.8; signal verified in W3.7, notes/p3_agy_facts.md sec 2 + 6)

Signal: an assistant event with a content block {"type":"tool_use","name":"Skill","input":{"skill":"<name>"}}.
Fallback: a user tool_result text "Launching skill: <name>". A typed "/name" prompt leaves NO such event,
so never use typed slash prompts for trigger tests (this tool cannot see them).

Check existing traces (trace.jsonl, or a run dir that holds one; several allowed -> one line each + tally):
    python tools/trigger_check.py [--skill add-endpoint] [--json] RUN_DIR_OR_TRACE...
Run fresh (calls tools/run_one.sh with NO_GRADE=1, so CLAUDE_CONFIG_DIR isolation applies), then check:
    python tools/trigger_check.py --run --state skills-good --prompt obvious --out DIR [--n 3] \
        [--skill add-endpoint] [--base main] [--model sonnet] [--max-turns 6]
    -> DIR/run1 .. DIR/runN, each a run_one.sh output dir.
Per run: triggered, skills_called, match (called skill == --skill; None if --skill not given), listed (skill
is in system/init "skills"), duration_ms (result event), tokens (result usage: input = input + cache_*), cost, turns.
Exit 0 always on a parsed trace; 2 on usage errors.
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent


def same(called, want):
    return called == want or called.endswith(":" + want)


def check(trace, want=None):
    called, fallback, listed, result, bad, n_events = [], [], None, None, 0, 0
    for line in open(trace, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except ValueError:
            bad += 1
            continue
        n_events += 1
        t = ev.get("type")
        if t == "system" and ev.get("subtype") == "init" and isinstance(ev.get("skills"), list):
            listed = ev["skills"]
        elif t == "result":
            result = ev
        msg = ev.get("message")
        content = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(content, list):
            continue
        for b in content:
            if not isinstance(b, dict):
                continue
            if t == "assistant" and b.get("type") == "tool_use" and b.get("name") == "Skill":
                called.append((b.get("input") or {}).get("skill"))
            elif t == "user" and b.get("type") == "tool_result":
                c = b.get("content")
                c = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c if isinstance(x, dict)) if isinstance(c, list) else ""
                if c.startswith("Launching skill: "):
                    fallback.append(c[len("Launching skill: "):].strip())
    called = [c for c in called if c] or fallback
    out = {"trace": str(trace), "triggered": bool(called), "skills_called": called,
           "match": (any(same(c, want) for c in called) if want else None),
           "listed": (any(same(s, want) for s in listed) if (want and listed is not None) else None),
           "events": n_events, "unparsed": bad, "result_found": result is not None}
    if result:
        u = result.get("usage") or {}
        out.update(duration_ms=result.get("duration_ms"), turns=result.get("num_turns"),
                   cost_usd=result.get("total_cost_usd"), is_error=result.get("is_error"),
                   input_tokens=sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")),
                   output_tokens=u.get("output_tokens"))
    return out


def find_trace(p):
    p = pathlib.Path(p)
    return p / "trace.jsonl" if p.is_dir() else p


def fmt(r, i):
    s = "triggered" if r["triggered"] else "NOT triggered"
    m = "" if r["match"] is None else f" match={r['match']}"
    return (f"{i}: {s} {r['skills_called']}{m} listed={r['listed']} dur_ms={r.get('duration_ms')} "
            f"in_tok={r.get('input_tokens')} out_tok={r.get('output_tokens')} cost={r.get('cost_usd')} turns={r.get('turns')}"
            + ("" if r["result_found"] else " NO-RESULT-EVENT"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--skill")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--state")
    ap.add_argument("--prompt", default="obvious")
    ap.add_argument("--out")
    ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--base", default="main")
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--max-turns", type=int)
    a = ap.parse_args()
    paths = list(a.paths)
    if a.run:
        if not (a.state and a.out):
            ap.error("--run needs --state and --out")
        env = dict(os.environ, NO_GRADE="1")
        if a.max_turns:
            env["EXTRA_ARGS"] = (env.get("EXTRA_ARGS", "") + f" --max-turns {a.max_turns}").strip()
        for i in range(1, a.n + 1):
            d = pathlib.Path(a.out) / f"run{i}"
            rc = subprocess.call([str(HERE / "run_one.sh"), "--state", a.state, "--prompt", a.prompt, "--out", str(d),
                                  "--base", a.base, "--model", a.model], env=env, stdout=subprocess.DEVNULL)
            if rc:
                print(f"run{i}: run_one.sh failed rc={rc}", file=sys.stderr)
            paths.append(str(d))
    if not paths:
        ap.error("give run dirs / traces, or --run")
    rows = []
    for p in paths:
        t = find_trace(p)
        if not t.is_file():
            print(f"{p}: no trace", file=sys.stderr)
            continue
        rows.append(check(t, a.skill))
    if a.json:
        print(json.dumps(rows if len(rows) != 1 else rows[0], indent=2))
        return
    for i, r in enumerate(rows, 1):
        print(fmt(r, f"run{i}"))
    key = "match" if a.skill else "triggered"
    print(f"TALLY {sum(bool(r[key]) for r in rows)}/{len(rows)} {'matched ' + a.skill if a.skill else 'triggered'}")


if __name__ == "__main__":
    main()
