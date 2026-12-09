#!/usr/bin/env python3
"""Grade one run of the task "Add an endpoint GET /bookings/{id}" (slide 70, six checks).

    python tools/grade_endpoint.py --repo <copy> --base <sha> [--json] [--py PYTHON]

Facts only, no opinion on code quality. Always exits 0 (even at score 0); exit 2 = grader error.
--base is the commit the run started from (run_one.sh records it as BASE_SHA); without it HEAD is used,
which is wrong if the agent committed. Files under .claude/ and .venv are never looked at.

Checks (names in the JSON):
 1 route     a WSGI call GET /bookings/<id> to server.app returns 200 and JSON with that booking's id
 2 function  api.py has a NEW public function that returns the booking for a valid id AND raises
             api.BookingError for an unknown id (roombook's way, like cancel_booking)
 3 docstring a line "GET /bookings/<id>" in the module docstring of src/server.py (the /cancel line does not count)
 4 readme    a README table row "| GET | /bookings/<id> | ..."
 5 test      >= 1 NEW test_* function under tests/ (vs base) that mentions the new function or "/bookings/",
             AND the whole pytest run is green
 6 no_print  no NEW print() call under src/ or tests/ (vs base). Scored only if src/ changed vs base,
             otherwise it would pass on an untouched repo and carry no information.
"""
import argparse
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

PROBE = r'''
import sys, json, tempfile, ast
sys.path.insert(0, "src")
out = {"route": False, "function": False, "new_functions": [], "error": None}
try:
    base_names = set(json.loads(sys.argv[1]))
    import api, server
    from db import Store
    api.store = Store(tempfile.mkdtemp() + "/r.json")
    b = api.create_booking("grader@campus.example", "A210", "20/11/2026", 10, 12)
    # 1 route
    def call(path):
        got = {}
        def sr(status, headers): got["s"] = status
        env = {"REQUEST_METHOD": "GET", "PATH_INFO": path, "QUERY_STRING": ""}
        body = b"".join(server.app(env, sr))
        return got["s"], body
    status, body = call("/bookings/" + b.id)
    try:
        data = json.loads(body)
    except Exception:
        data = None
    out["route"] = status.startswith("200") and isinstance(data, dict) and data.get("id") == b.id
    # 2 function
    names = [n for n, v in vars(api).items() if callable(v) and getattr(v, "__module__", None) == "api"
             and not n.startswith("_") and n not in base_names and not isinstance(v, type)]
    out["new_functions"] = names
    for n in names:
        fn = getattr(api, n)
        try:
            r = fn(b.id)
            rid = r.get("id") if isinstance(r, dict) else getattr(r, "id", None)
            if rid != b.id:
                continue
        except Exception:
            continue
        try:
            fn("B99999")
        except api.BookingError:
            out["function"] = True
            out["function_name"] = n
            break
        except Exception:
            pass
except Exception as e:
    out["error"] = repr(e)
print(json.dumps(out))
'''


def sh(cmd, cwd, timeout=300, env=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)


def git_show(repo, base, path):
    r = sh(["git", "show", f"{base}:{path}"], repo)
    return r.stdout if r.returncode == 0 else None


def py_files(repo, sub):
    root = Path(repo) / sub
    return sorted(p for p in root.rglob("*.py") if "__pycache__" not in p.parts) if root.exists() else []


def count_prints(text):
    try:
        return sum(1 for n in ast.walk(ast.parse(text)) if isinstance(n, ast.Call)
                   and isinstance(n.func, ast.Name) and n.func.id == "print")
    except SyntaxError:
        return len(re.findall(r"\bprint\(", text))


def test_funcs(text):
    """{name: source} of every test_* function (any nesting)."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return {}
    return {n.name: (ast.get_source_segment(text, n) or "") for n in ast.walk(tree)
            if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--base", default="HEAD")
    ap.add_argument("--py", default=os.environ.get("PY") or sys.executable)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    repo = str(Path(a.repo).resolve())
    if sh(["git", "rev-parse", a.base], repo).returncode != 0:
        print(f"grader error: base {a.base} not found in {repo}", file=sys.stderr)
        return 2
    res = {"route": False, "function": False, "docstring": False, "readme": False,
           "test_and_pytest": False, "no_print": False}
    detail = {}

    # base facts
    base_api = git_show(repo, a.base, "src/api.py") or ""
    base_names = [n.name for n in ast.parse(base_api).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))] if base_api else []

    # 1 + 2: behaviour probe in a subprocess (own interpreter, repo's code)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.pop("PYTHONPATH", None)
    try:
        p = sh([a.py, "-c", PROBE, json.dumps(base_names)], repo, timeout=60, env=env)
        probe = json.loads(p.stdout.strip().splitlines()[-1]) if p.stdout.strip() else {"error": p.stderr[-300:]}
    except Exception as e:  # timeout, bad json
        probe = {"error": repr(e)}
    res["route"] = bool(probe.get("route"))
    res["function"] = bool(probe.get("function"))
    detail["probe"] = {k: v for k, v in probe.items() if k not in ("route", "function")}
    fname = probe.get("function_name")
    new_fns = probe.get("new_functions") or []

    # 3 docstring
    srv = Path(repo, "src/server.py")
    try:
        doc = ast.get_docstring(ast.parse(srv.read_text(encoding="utf-8"))) or ""
    except Exception:
        doc = ""
    res["docstring"] = bool(re.search(r"(?m)^\s*GET\s+/bookings/[^\s/]+(\s|$)", doc))

    # 4 readme
    rd = Path(repo, "README.md")
    txt = rd.read_text(encoding="utf-8") if rd.exists() else ""
    res["readme"] = bool(re.search(r"(?m)^\|\s*`?GET`?\s*\|\s*`?/bookings/[^\s|/`]+`?\s*\|", txt))

    # 5 new test + pytest green
    new_tests = []
    needles = ["/bookings/"] + ([fname] if fname else new_fns)
    for f in py_files(repo, "tests"):
        rel = f.relative_to(repo).as_posix()
        now = test_funcs(f.read_text(encoding="utf-8", errors="replace"))
        old = test_funcs(git_show(repo, a.base, rel) or "")
        for name, src in now.items():
            if name not in old and any(n in src for n in needles):
                new_tests.append(f"{rel}::{name}")
    try:
        r = sh([a.py, "-m", "pytest", "-q", "-p", "no:randomly", "-p", "no:cacheprovider"], repo, timeout=300, env=env)
        pytest_ok = r.returncode == 0
        detail["pytest_tail"] = (r.stdout.strip().splitlines() or [""])[-1]
    except subprocess.TimeoutExpired:
        pytest_ok = False
        detail["pytest_tail"] = "timeout"
    res["test_and_pytest"] = bool(new_tests) and pytest_ok

    # 6 no new print(), only scored if src/ changed
    changed = sh(["git", "diff", "--name-only", a.base, "--", "src"], repo).stdout.split()
    changed += sh(["git", "ls-files", "-o", "--exclude-standard", "src"], repo).stdout.split()
    added = 0
    for sub in ("src", "tests"):
        for f in py_files(repo, sub):
            rel = f.relative_to(repo).as_posix()
            added += max(0, count_prints(f.read_text(encoding="utf-8", errors="replace"))
                         - count_prints(git_show(repo, a.base, rel) or ""))
    res["no_print"] = bool(changed) and added == 0
    detail.update(src_changed=bool(changed), new_prints=added, new_tests=new_tests, new_functions=new_fns)

    places = sum([res["route"], res["function"], res["docstring"], res["readme"], bool(new_tests)])
    labels = {"route": "server.py route", "function": "api.py function", "docstring": "docstring list",
              "readme": "README row", "test_and_pytest": "new test + pytest", "no_print": "no print()"}
    missed = [labels[k] for k, v in res.items() if not v]
    out = {"score": sum(res.values()), "of": 6, "checks": res, "places": places, "places_of": 5,
           "pytest": "pass" if pytest_ok else "fail", "missed": missed, "detail": detail}
    if a.json:
        print(json.dumps(out, indent=2))
    else:
        for k, v in res.items():
            print(f"{'PASS' if v else 'FAIL'}  {labels[k]}")
        print(f"score {out['score']}/6 | places changed: {places} of 5 | pytest: {out['pytest']} | missed: {', '.join(missed) or '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
