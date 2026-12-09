"""Demo B: three flaky tests, kept out of the normal run.

Every test here is marked `quarantine`. A plain `pytest` skips them, so the
main suite stays green. They run when you ask for them:

    pytest tests/flaky            # name the folder (the live demo)
    pytest -m quarantine          # the nightly run
    pytest -m "not quarantine"    # the required job (also what a plain run does)
"""
import os
from datetime import datetime
from pathlib import Path

import pytest

import api


def _names_flaky(arg):
    return "flaky" in Path(arg.split("::")[0]).parts


def pytest_collection_modifyitems(config, items):
    if config.getoption("markexpr"):
        return  # -m was given: the caller decides
    if any(_names_flaky(arg) for arg in config.args):
        return  # the flaky tests were named on purpose
    kept = [i for i in items if i.get_closest_marker("quarantine") is None]
    dropped = [i for i in items if i.get_closest_marker("quarantine") is not None]
    if dropped:
        items[:] = kept
        config.hook.pytest_deselected(items=dropped)


def _frozen(moment):
    class Frozen(datetime):
        @classmethod
        def now(cls, tz=None):
            return moment

    return Frozen


@pytest.fixture(autouse=True)
def clock_trigger(request, monkeypatch):
    """Set FLAKY_NOW=2026-12-09T21:00 to make the clock test run "at 21:00".

    It only changes what the wall clock says. A test that passes the time in
    never looks at the wall clock, so it does not care.
    """
    text = os.environ.get("FLAKY_NOW")
    if text:
        frozen = _frozen(datetime.fromisoformat(text))
        monkeypatch.setattr(api, "datetime", frozen)
        monkeypatch.setattr(request.module, "datetime", frozen, raising=False)
