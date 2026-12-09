from datetime import datetime

import pytest

import api
from jobs import mailer

USER = "noa@campus.example"


def book(room_id="A210", date_text="20/11/2026", start=10, end=12):
    return api.create_booking(USER, room_id, date_text, start, end)


@pytest.mark.parametrize("seats, expected", [(1, 7), (4, 5), (6, 4), (8, 3), (10, 2), (12, 1), (13, 0)])
def test_list_rooms_by_seats(seats, expected):
    assert len(api.list_rooms(seats=seats)) == expected


@pytest.mark.parametrize("building, expected", [("A", 3), ("B", 2), ("C", 2), ("D", 0)])
def test_list_rooms_by_building(building, expected):
    assert len(api.list_rooms(building=building)) == expected


def test_booking_is_stored_and_paid(gateway):
    booking = book()
    assert api.store.get_booking(booking.id).paid
    assert gateway.charges == [(booking.id, 20)]


def test_booking_sends_a_confirmation():
    book()
    assert len(mailer.outbox) == 1


@pytest.mark.parametrize("room_id, start, end, price", [("A101", 9, 10, 10), ("A210", 10, 12, 20), ("B110", 9, 12, 45), ("C021", 18, 20, 40)])
def test_booking_price(room_id, start, end, price):
    assert book(room_id=room_id, start=start, end=end).price == price


def test_room_cannot_be_booked_twice_at_the_same_time():
    book(start=10, end=12)
    with pytest.raises(api.BookingError):
        book(start=11, end=13)


def test_room_can_be_booked_right_after_another_booking():
    book(start=10, end=12)
    assert book(start=12, end=14).id == "B00002"


@pytest.mark.parametrize("start, end", [(6, 8), (7, 9), (21, 23), (22, 23)])
def test_booking_outside_opening_hours_is_refused(start, end):
    with pytest.raises(api.BookingError):
        book(start=start, end=end)


@pytest.mark.parametrize("start, end", [(8, 13), (9, 15), (8, 22)])
def test_booking_longer_than_the_limit_is_refused(start, end):
    with pytest.raises(api.BookingError):
        book(start=start, end=end)


def test_free_hours_shrink_after_a_booking(opening_hours):
    open_hour, close_hour = opening_hours
    book(start=10, end=12)
    hours = api.room_free_hours("A210", "20/11/2026")
    assert hours == [h for h in range(open_hour, close_hour) if h not in (10, 11)]


def test_cancel_a_day_early_refunds_everything(gateway):
    booking = book()
    refunded = api.cancel_booking(booking.id, now=datetime(2026, 11, 18, 9, 0))
    assert refunded == 20
    assert gateway.refunds == [(booking.id, 20)]


def test_cancel_frees_the_room():
    booking = book(start=10, end=12)
    api.cancel_booking(booking.id, now=datetime(2026, 11, 18, 9, 0))
    assert book(start=10, end=12).id == "B00002"


def test_cancel_twice_is_refused():
    booking = book()
    api.cancel_booking(booking.id, now=datetime(2026, 11, 18, 9, 0))
    with pytest.raises(api.BookingError):
        api.cancel_booking(booking.id, now=datetime(2026, 11, 18, 9, 5))


def test_cancel_unknown_booking_is_refused():
    with pytest.raises(api.BookingError):
        api.cancel_booking("B99999")


def test_cancel_tells_the_user_who_waits():
    booking = api.create_booking("dan@campus.example", "A210", "20/11/2026", 10, 12)
    api.join_waitlist(USER, "A210", "20/11/2026")
    api.cancel_booking(booking.id, now=datetime(2026, 11, 18, 9, 0))
    assert mailer.outbox[-1]["to"] == USER
    assert mailer.outbox[-1]["subject"] == "Room A210 is free"
