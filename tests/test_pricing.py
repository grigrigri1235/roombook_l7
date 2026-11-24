import pytest

from bookings.pricing import booking_price
from models import Room

SMALL = Room("A101", "Quiet room", "A", 2)
LARGE = Room("B110", "Seminar room", "B", 12, whiteboard=True)


@pytest.mark.parametrize("hours", [1, 2, 3, 4])
def test_small_room_daytime(hours):
    assert booking_price(SMALL, 9, 9 + hours) == 10 * hours


@pytest.mark.parametrize("hours", [1, 2, 3, 4])
def test_large_room_daytime(hours):
    assert booking_price(LARGE, 9, 9 + hours) == 15 * hours


@pytest.mark.parametrize(
    "start, end, expected",
    [
        (16, 18, 20),
        (17, 19, 25),
        (18, 20, 30),
        (19, 22, 45),
        (15, 19, 45),
    ],
)
def test_small_room_evening(start, end, expected):
    assert booking_price(SMALL, start, end) == expected


@pytest.mark.parametrize(
    "start, end, expected",
    [
        (16, 18, 30),
        (17, 19, 35),
        (18, 20, 40),
        (19, 22, 60),
    ],
)
def test_large_room_evening(start, end, expected):
    assert booking_price(LARGE, start, end) == expected


@pytest.mark.parametrize("seats, rate", [(2, 10), (6, 10), (7, 10), (8, 15), (10, 15), (12, 15)])
def test_rate_depends_on_room_size(seats, rate):
    room = Room("X1", "Test room", "A", seats)
    assert booking_price(room, 10, 11) == rate
