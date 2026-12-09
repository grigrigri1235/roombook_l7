"""One set of tests, run on both stores. If the answers differ, the fake has drifted."""
import pytest


def test_add_then_get(any_store, make_booking):
    booking = any_store.add(make_booking())
    assert any_store.get_booking(booking.id) == booking


def test_get_unknown_booking_raises_keyerror(any_store):
    with pytest.raises(KeyError, match="B99999"):
        any_store.get_booking("B99999")


def test_bookings_for_returns_only_that_room(any_store, make_booking):
    mine = any_store.add(make_booking(room_id="A210"))
    other = make_booking(room_id="B004")
    other.id = "B00002"
    any_store.add(other)
    assert any_store.bookings_for("A210") == [mine]


def test_bookings_for_skips_cancelled(any_store, make_booking):
    booking = any_store.add(make_booking())
    booking.cancelled = True
    any_store.update(booking)
    assert any_store.bookings_for(booking.room_id) == []
    assert any_store.get_booking(booking.id).cancelled


def test_unknown_room_raises_keyerror(any_store):
    with pytest.raises(KeyError, match="no such room: Z999"):
        any_store.room("Z999")


def test_booking_ids_count_up(any_store):
    assert [any_store.new_booking_id(), any_store.new_booking_id()] == ["B00001", "B00002"]


def test_both_stores_start_with_the_same_rooms(any_store):
    assert [r.id for r in any_store.rooms][:3] == ["A101", "A102", "A210"]
    assert len(any_store.rooms) == 7
