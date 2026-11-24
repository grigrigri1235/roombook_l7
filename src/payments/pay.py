"""Charging for bookings and refunding them."""
import logging

from payments.gateway import Gateway

log = logging.getLogger("payments")

gateway = Gateway()

FULL_REFUND_HOURS = 24  # cancel at least this long before the start: money back in full
LATE_REFUND_PERCENT = 50  # cancel later, but before the start: part of the money back


def charge(order):
    """Charge the customer for one order. Raises Timeout or Declined."""
    receipt = gateway.charge(order.id, order.amount)
    log.info("charged order=%s amount=%s", order.id, order.amount)
    return receipt


def refund(booking, cancelled_at):
    """Refund a cancelled booking. Returns the amount given back."""
    hours_left = (booking.start - cancelled_at).total_seconds() / 3600
    if hours_left >= FULL_REFUND_HOURS:
        amount = booking.price
    elif hours_left > 0:
        amount = booking.price * (LATE_REFUND_PERCENT // 100)
    else:
        amount = 0
    if amount > 0:
        gateway.refund(booking.id, amount)
    log.info("refund booking=%s hours_left=%.1f amount=%s", booking.id, hours_left, amount)
    return amount
