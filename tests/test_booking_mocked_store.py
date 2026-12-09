"""Demo A2 (slides 13-14): a test with a mocked store.

The store is a Mock with canned answers. The test checks only that the service
called store.add. It never touches a database, so it cannot see a bug in one.
"""
from unittest.mock import Mock

import pytest

import api
from models import Room


@pytest.fixture
def mock_store(monkeypatch):
    store = Mock()
    store.room.return_value = Room("A210", "Team room", "A", 6, whiteboard=True)
    store.bookings_for.return_value = []
    store.new_booking_id.return_value = "B00001"
    monkeypatch.setattr(api, "store", store)
    return store


def test_create_booking_saves_it_in_the_store(mock_store):
    api.create_booking("noa@campus.example", "A210", "20/11/2026", 14, 16)

    mock_store.add.assert_called_once()
