"""Slide 18 capture. Not collected by a plain `pytest` (name does not start with test_).

    python -m pytest tests/demo_slide18_store.py

The dict Store passes; SqliteStore fails with a FOREIGN KEY error.
"""


def test_add_booking_for_a_room(any_store, make_booking):
    booking = any_store.add(make_booking(room_id="Z999"))
    assert booking.room_id == "Z999"
