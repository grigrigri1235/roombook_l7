"""Flake 3, a sleep: wait a fixed time and hope the result is there.

The first job in a process pays a one-time warm-up (0.4 s). Later jobs are
instant. A fresh `pytest` run always loses the race against `sleep(0.1)`.
A rerun happens in the same process, so it wins: `--reruns 3` turns it green
and fixes nothing.
"""
import threading
import time

import pytest

WARMUP = 0.4
_warm = {"done": False}


class ConfirmationJob:
    """Sends a confirmation in the background and keeps what it sent."""

    def __init__(self):
        self.sent = []
        delay = 0 if _warm["done"] else WARMUP
        _warm["done"] = True
        threading.Thread(target=self._run, args=(delay,), daemon=True).start()

    def _run(self, delay):
        time.sleep(delay)
        self.sent.append("confirmation")


@pytest.mark.quarantine
def test_result_is_ready():
    job = ConfirmationJob()
    time.sleep(0.1)
    assert job.sent == ["confirmation"]
