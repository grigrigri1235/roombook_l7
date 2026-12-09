#!/usr/bin/env python3
"""Prove the CI stages split the tests cleanly.

Reads the `pytest -m "..."` line of each job in .github/workflows/test.yml, runs
`pytest --collect-only` for each, and checks:
  1. no test is in two stages (unit, integration, e2e)
  2. unit holds no smoke and no quarantine test
  3. stages + smoke + quarantine == every test (nothing falls through)
  4. every stage has at least one test (pytest exits 5 on an empty selection, job goes red)
Usage: python tools/check_partition.py [repo_root] [--allow-empty]
"""
import re
import subprocess
import sys
from pathlib import Path

args = [a for a in sys.argv[1:] if not a.startswith("--")]
allow_empty = "--allow-empty" in sys.argv
root = Path(args[0]).resolve() if args else Path(__file__).resolve().parent.parent
wf = (root / ".github/workflows/test.yml").read_text()

# job id -> marker expression (jobs are the 2-space-indented keys; skip the lint job, no pytest)
exprs, job = {}, None
for line in wf.splitlines():
    m = re.match(r"^  (\w+):\s*$", line)
    if m:
        job = m.group(1)
    m = re.search(r'pytest .*-m "([^"]+)"', line)
    if m and job:
        exprs[job] = m.group(1)
stages = ["unit", "integration", "e2e"]
missing = [s for s in stages if s not in exprs]
if missing:
    sys.exit(f"FAIL: no pytest -m line for job(s): {missing}")


def collect(expr=None):
    cmd = [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:randomly", "-p", "no:cacheprovider"]
    if expr:
        cmd += ["-m", expr]
    out = subprocess.run(cmd, cwd=root, capture_output=True, text=True).stdout
    return {ln.strip() for ln in out.splitlines() if "::" in ln and not ln.startswith(" ")}


allt = collect("quarantine or not quarantine")  # a plain run deselects quarantine (tests/flaky/conftest.py)
sets = {s: collect(exprs[s]) for s in stages}
smoke, quar = collect("smoke"), collect("quarantine")
bad = []
for s in stages:
    print(f"{s:12} {len(sets[s]):4}   -m {exprs[s]!r}")
print(f"{'smoke':12} {len(smoke):4}   (deploy.yml only)")
print(f"{'quarantine':12} {len(quar):4}   (nightly.yml only)")
print(f"{'all':12} {len(allt):4}")
for i, a in enumerate(stages):
    for b in stages[i + 1:]:
        both = sets[a] & sets[b]
        if both:
            bad.append(f"{len(both)} test(s) in both {a} and {b}: {sorted(both)[:3]}")
for name, other in (("smoke", smoke), ("quarantine", quar)):
    both = sets["unit"] & other
    if both:
        bad.append(f"unit contains {name} tests: {sorted(both)[:3]}")
union = set().union(*sets.values()) | smoke | quar
if union != allt:
    bad.append(f"{len(allt - union)} test(s) run nowhere: {sorted(allt - union)[:3]}")
    if union - allt:
        bad.append(f"{len(union - allt)} selected but not collected (impossible?)")
empty = [s for s in stages if not sets[s]]
if empty and not allow_empty:
    bad.append(f"empty stage(s): {empty} (pytest exit 5 -> red job)")
elif empty:
    print(f"NOTE: empty stage(s) allowed by flag: {empty}")
print("PARTITION: FAIL" if bad else "PARTITION: PASS")
for b in bad:
    print("  -", b)
sys.exit(1 if bad else 0)
