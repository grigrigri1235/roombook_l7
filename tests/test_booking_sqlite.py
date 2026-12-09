"""Demo A2 (slides 13-14): the same booking, against a real SQLite database.

Create a booking, read it back from the database, check what was stored.
"""
import pytest

import api

pytestmark = pytest.mark.integration


@pytest.fixture
def sqlite_api(store, monkeypatch):
    monkeypatch.setattr(api, "store", store)
    return api


def test_booking_is_stored_in_the_right_room(sqlite_api):
    booking = sqlite_api.create_booking("noa@campus.example", "A210", "20/11/2026", 14, 16)

    saved = sqlite_api.store.get_booking(booking.id)
    assert saved.room_id == "A210"
    assert saved.user == "noa@campus.example"
