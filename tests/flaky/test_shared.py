"""Flake 2, shared state: two tests share a module-level list.

The list is the test file's own. The autouse `fresh_service` fixture empties
`mailer.outbox`, `retry.stats` and the store, but it does not know this list.
In file order both pass. If `test_add_room` runs first, the other one fails.
Replay the bad order:  pytest tests/flaky/test_shared.py -v --randomly-seed=<seed>
Turn the shuffle off:  pytest tests/flaky/test_shared.py -v -p no:randomly
"""
import pytest

cart = []


@pytest.mark.quarantine
def test_cart_starts_empty():
    assert cart == []


@pytest.mark.quarantine
def test_add_room():
    cart.append("A101")
    assert cart == ["A101"]
