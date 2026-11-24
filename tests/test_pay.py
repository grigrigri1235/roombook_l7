from datetime import datetime

import pytest

from models import Order
from payments.gateway import Declined
from payments.pay import charge, refund

START = datetime(2026, 11, 20, 14, 0)


@pytest.mark.parametrize("amount", [10, 20, 45, 60])
def test_charge_reaches_the_gateway(gateway, amount):
    charge(Order("B00001", amount))
    assert gateway.charges == [("B00001", amount)]


@pytest.mark.parametrize("amount", [0, -5])
def test_charge_refuses_a_bad_amount(gateway, amount):
    with pytest.raises(Declined):
        charge(Order("B00001", amount))
    assert gateway.charges == []


@pytest.mark.parametrize("price", [10, 20, 45, 60])
def test_refund_in_full_when_cancelled_a_day_early(make_booking, price):
    booking = make_booking(price=price, start=START)
    assert refund(booking, cancelled_at=datetime(2026, 11, 19, 14, 0)) == price


def test_refund(make_booking):
    booking = make_booking(price=50, start=START)
    amount = refund(booking, cancelled_at=datetime(2026, 11, 20, 12, 0))
    assert amount == 25, f"refund was {amount}, expected 25"


@pytest.mark.parametrize("hour", [14, 15, 20])
def test_no_refund_after_the_booking_started(make_booking, hour):
    booking = make_booking(price=50, start=START)
    assert refund(booking, cancelled_at=datetime(2026, 11, 20, hour, 0)) == 0


def test_full_refund_goes_through_the_gateway(make_booking, gateway):
    booking = make_booking(price=40, start=START)
    refund(booking, cancelled_at=datetime(2026, 11, 18, 9, 0))
    assert gateway.refunds == [("B00001", 40)]


def test_no_gateway_call_when_nothing_is_refunded(make_booking, gateway):
    booking = make_booking(price=40, start=START)
    refund(booking, cancelled_at=datetime(2026, 11, 20, 16, 0))
    assert gateway.refunds == []
