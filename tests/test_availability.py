from datetime import date, datetime

import pytest

from models import Booking
from rooms.availability import free_hours, is_available, overlaps

DAY = date(2026, 11, 20)


def at(hour):
    return datetime(2026, 11, 20, hour)


def booked(start_hour, end_hour):
    return Booking("B00009", "A210", "dan@campus.example", at(start_hour), at(end_hour), 20)


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ((9, 11), (11, 13), False),
        ((9, 11), (10, 12), True),
        ((9, 11), (8, 9), False),
        ((9, 11), (8, 10), True),
        ((9, 11), (9, 11), True),
        ((9, 11), (10, 11), True),
        ((9, 11), (9, 10), True),
        ((9, 11), (8, 12), True),
        ((9, 11), (12, 14), False),
        ((14, 16), (9, 11), False),
        ((14, 16), (15, 17), True),
        ((14, 16), (16, 18), False),
    ],
)
def test_overlaps(a, b, expected):
    assert overlaps(at(a[0]), at(a[1]), at(b[0]), at(b[1])) is expected


@pytest.mark.parametrize("start", range(8, 21))
def test_empty_room_is_always_available(start):
    assert is_available([], at(start), at(start + 1))


@pytest.mark.parametrize("start", range(8, 21))
def test_room_booked_10_to_12(start):
    free = is_available([booked(10, 12)], at(start), at(start + 1))
    assert free is (start not in (10, 11))


@pytest.mark.parametrize("start, end", [(8, 10), (12, 14), (18, 22), (8, 22)])
def test_free_hours_leave_out_the_booking(start, end):
    hours = free_hours([booked(start, end)], DAY)
    assert not set(hours) & set(range(start, end))


def test_free_hours_of_an_empty_day(opening_hours):
    open_hour, close_hour = opening_hours
    assert free_hours([], DAY) == list(range(open_hour, close_hour))


def test_free_hours_ignore_other_days():
    other_day = Booking("B00010", "A210", "dan@campus.example", datetime(2026, 11, 21, 10), datetime(2026, 11, 21, 12), 20)
    assert 10 in free_hours([other_day], DAY)
