import pytest

from bookings.price_rules import RULES, price, price_lines
from models import Room

SMALL = Room("A101", "Quiet room", "A", 2)
LARGE = Room("B110", "Seminar room", "B", 12, whiteboard=True)


@pytest.mark.parametrize(
    "room, start, end, expected",
    [
        (SMALL, 9, 10, 10),
        (SMALL, 9, 13, 40),
        (SMALL, 17, 19, 25),
        (SMALL, 19, 22, 45),
        (LARGE, 9, 10, 15),
        (LARGE, 9, 13, 60),
        (LARGE, 17, 19, 35),
        (LARGE, 19, 22, 60),
    ],
)
def test_price(room, start, end, expected):
    assert price(room, start, end) == expected


def test_price_lines_name_each_rule_that_applies():
    assert price_lines(LARGE, 17, 19) == [("base rate", 20), ("large room", 10), ("evening", 5)]


def test_small_daytime_booking_has_one_line():
    assert price_lines(SMALL, 9, 11) == [("base rate", 20)]


def test_rule_names_are_unique():
    names = [rule.name for rule in RULES]
    assert len(names) == len(set(names))
