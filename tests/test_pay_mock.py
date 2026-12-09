"""Demo A1: the same behaviour tested two ways. See slides 10-12."""
from unittest.mock import Mock

from models import Order
from payments import pay
from payments.pay import charge


def test_charge_calls_the_gateway_mock(monkeypatch):
    # mock: did charge call it like this?
    gw = Mock()
    monkeypatch.setattr(pay, "gateway", gw)
    charge(Order("B00001", 30))
    gw.charge.assert_called_once_with(
        "B00001", 30)


def test_charge_records_the_money_fake(gateway):
    # fake: was the money charged?
    charge(Order("B00001", 30))
    assert gateway.charges == [("B00001", 30)]
