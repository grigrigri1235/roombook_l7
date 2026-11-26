from datetime import date

import waitlist

DAY = date(2026, 11, 20)
USER = "noa@campus.example"
OTHER = "dan@campus.example"


def test_join_gives_your_place_in_line():
    assert waitlist.join(USER, "A210", DAY) == 1
    assert waitlist.join(OTHER, "A210", DAY) == 2


def test_joining_twice_keeps_your_place():
    waitlist.join(USER, "A210", DAY)
    assert waitlist.join(USER, "A210", DAY) == 1


def test_nobody_waiting():
    assert waitlist.next_in_line("A210", DAY) is None
