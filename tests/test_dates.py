from datetime import date

import pytest

from bookings.dates import format_date, parse_date


@pytest.mark.parametrize(
    "text, expected",
    [
        ("01/01/2026", date(2026, 1, 1)),
        ("20/11/2026", date(2026, 11, 20)),
        ("31/12/2026", date(2026, 12, 31)),
        ("28/02/2025", date(2025, 2, 28)),
        ("30/04/2026", date(2026, 4, 30)),
        (" 05/07/2026 ", date(2026, 7, 5)),
    ],
)
def test_parse_date(text, expected):
    assert parse_date(text) == expected


@pytest.mark.parametrize("text", ["32/01/2026", "31/04/2026", "00/05/2026", "10/13/2026", "10/00/2026"])
def test_parse_date_rejects_days_that_do_not_exist(text):
    with pytest.raises(ValueError):
        parse_date(text)


@pytest.mark.parametrize("d", [date(2026, 1, 1), date(2026, 11, 20), date(2026, 12, 31)])
def test_format_then_parse_gives_the_same_date(d):
    assert parse_date(format_date(d)) == d


def test_format_date_pads_with_zeros():
    assert format_date(date(2026, 3, 7)) == "07/03/2026"
