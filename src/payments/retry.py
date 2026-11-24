"""Paying for a booking, with a second try when the gateway is slow."""
import logging

from payments.gateway import Declined, Timeout
from payments.pay import charge

log = logging.getLogger("payments.retry")

# Simple counters, printed by `summary()` at the end of the day.
stats = {
    "orders": 0,
    "paid": 0,
    "declined": 0,
    "slow": 0,
}


def reset_stats():
    """Set every counter back to zero."""
    for name in stats:
        stats[name] = 0


def _count(name):
    stats[name] += 1


def _check(order):
    """Refuse orders that should never reach the gateway."""
    if not order.id:
        raise ValueError("order has no id")
    if not isinstance(order.amount, int):
        raise ValueError(f"amount must be whole shekels, got {order.amount!r}")
    if order.amount <= 0:
        raise ValueError(f"amount must be positive, got {order.amount}")
    if order.paid:
        raise ValueError(f"order {order.id} is already paid")


def _describe(order):
    """The order as it appears in log lines."""
    return f"order={order.id} amount={order.amount}"


def pay_for_booking(order):
    """Charge an order and mark it paid.

    Returns True when the order is paid, False when the card was declined.
    """
    _check(order)
    _count("orders")
    log.info("paying %s", _describe(order))

    try:
        try:
            charge(order)
        except Timeout:
            charge(order)
    except Declined as reason:
        _count("declined")
        log.warning("declined %s reason=%s", _describe(order), reason)
        return False

    order.paid = True
    _count("paid")
    log.info("paid %s", _describe(order))
    return True


def pay_all(orders):
    """Pay a list of orders. Returns the orders that could not be paid."""
    unpaid = []
    for order in orders:
        try:
            if not pay_for_booking(order):
                unpaid.append(order)
        except Timeout:
            _count("slow")
            log.error("gateway too slow for %s", _describe(order))
            unpaid.append(order)
    return unpaid


def summary():
    """One line for the daily report."""
    return (
        f"orders={stats['orders']} paid={stats['paid']} "
        f"declined={stats['declined']} slow={stats['slow']}"
    )
