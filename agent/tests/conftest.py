"""Every agent test starts with an empty roombook."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import common


@pytest.fixture(autouse=True)
def fresh_roombook():
    common.reset()
    yield
