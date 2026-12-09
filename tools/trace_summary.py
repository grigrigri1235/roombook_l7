#!/usr/bin/env python3
"""Summarise a stream-json trace from `claude -p --output-format stream-json --verbose`.

    python tools/trace_summary.py <trace.jsonl>   -> JSON on stdout

Nothing is hard-coded about token field names (W3.7 will confirm them): the final {"type":"result"} object
is copied as-is for the fields that exist (duration_ms, total_cost_usd, num_turns, usage, is_error).
Skill signal (UNVERIFIED until W3.7; docs imply a tool_use block named "Skill"): skill_calls lists every
tool_use named Skill with its input; skill_md_reads lists Read calls whose path contains SKILL.md.
"""
import json
import sys

def main(path):
    tools, skill_calls, skill_reads, result, bad = {}, [], [], None, 0
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except ValueError:
            bad += 1
            continue
        if ev.get("type") == "result":
            result = ev
        content = (ev.get("message") or {}).get("content")
        if ev.get("type") == "assistant" and isinstance(content, list):
            for b in content:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    n = b.get("name", "?")
                    tools[n] = tools.get(n, 0) + 1
                    if n == "Skill":
                        skill_calls.append(b.get("input"))
                    if n == "Read" and "SKILL.md" in json.dumps(b.get("input")):
                        skill_reads.append(b.get("input"))
    out = {"events_unparsed": bad, "tool_counts": tools, "skill_calls": skill_calls, "skill_md_reads": skill_reads,
           "skill_loaded": bool(skill_calls), "result_found": result is not None}
    if result:
        for k in ("duration_ms", "duration_api_ms", "total_cost_usd", "num_turns", "usage", "is_error", "subtype"):
            if k in result:
                out[k] = result[k]
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main(sys.argv[1])
