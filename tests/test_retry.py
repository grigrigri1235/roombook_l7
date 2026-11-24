import pytest

from models import Order
from payments import retry
from payments.gateway import Timeout
from payments.retry import pay_all, pay_for_booking, summary


def test_pay_marks_the_order_paid():
    order = Order("B00001", 30)
    assert pay_for_booking(order) is True
    assert order.paid


def test_pay_survives_one_slow_reply(gateway):
    gateway.slow_replies = 1
    order = Order("B00001", 30)
    assert pay_for_booking(order) is True
    assert order.paid


def test_pay_gives_up_after_two_slow_replies(gateway):
    gateway.slow_replies = 2
    with pytest.raises(Timeout):
        pay_for_booking(Order("B00001", 30))


@pytest.mark.parametrize("amount", [0, -10, 12.5])
def test_pay_refuses_a_bad_amount(amount):
    with pytest.raises(ValueError):
        pay_for_booking(Order("B00001", amount))


def test_pay_refuses_an_order_that_is_already_paid():
    with pytest.raises(ValueError):
        pay_for_booking(Order("B00001", 30, paid=True))


def test_pay_all_returns_the_orders_it_could_not_pay(gateway):
    gateway.slow_replies = 2
    orders = [Order("B00001", 30), Order("B00002", 20)]
    assert pay_all(orders) == [orders[0]]


def test_summary_counts_orders():
    pay_for_booking(Order("B00001", 30))
    pay_for_booking(Order("B00002", 20))
    assert summary() == "orders=2 paid=2 declined=0 slow=0"
    assert retry.stats["paid"] == 2
