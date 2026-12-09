"""Flake 1, time: the test depends on what the wall clock says.

`api.cancel_booking(now=None)` falls back to `datetime.now()`. The booking is
for 20:00 today, so the 50% late refund only exists before 20:00.
Make it fail on command:  FLAKY_NOW=2026-12-09T21:00 pytest tests/flaky/test_clock.py -v
"""
from datetime import datetime

import pytest

import api
from bookings.dates import format_date


@pytest.mark.quarantine
def test_late_cancel_refunds_half():
    today = format_date(datetime.now().date())
    booking = api.create_booking("dana", "A101", today, 20, 21)
    refunded = api.cancel_booking(booking.id)
    assert refunded == booking.price * 50 // 100
