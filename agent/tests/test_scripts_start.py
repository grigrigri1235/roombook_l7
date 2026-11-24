"""Every demo script must start with the plain class command.

pytest's conftest puts roombook/src on the path, so the other tests can't see
an import-order bug. This runs each script as `python agent/<script>.py`, with
no key, and checks it gets past its imports. (Without a key the scripts stop
at make_model, before any network call.)
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

AGENT = Path(__file__).resolve().parent.parent
SCRIPTS = sorted(p.name for p in AGENT.glob("[01]*.py"))
NO_KEYS = ("GOOGLE_API_KEY", "GEMINI_API_KEY", "LANGSMITH_API_KEY", "PYTHONPATH")


@pytest.mark.parametrize("name", SCRIPTS)
def test_script_gets_past_imports(name):
    env = {k: v for k, v in os.environ.items() if k not in NO_KEYS}
    p = subprocess.run(
        [sys.executable, str(AGENT / name)], cwd=AGENT.parent, env=env,
        capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    out = p.stdout + p.stderr
    assert "ModuleNotFoundError" not in out and "ImportError" not in out, out[-600:]
