"""The card gateway. In development this is an in-memory stand-in."""
from config import load_config


class Timeout(Exception):
    """The gateway did not answer in time."""


class Declined(Exception):
    """The gateway refused the charge."""


class Gateway:
    def __init__(self):
        self.timeout_ms = load_config()["payments"]["timeout_ms"]
        self.charges = []  # (order_id, amount) for every charge the bank accepted
        self.refunds = []  # (order_id, amount) for every refund the bank accepted
        self.slow_replies = 0  # how many of the next replies arrive too late

    def charge(self, order_id, amount):
        if amount <= 0:
            raise Declined("amount must be positive")
        self.charges.append((order_id, amount))
        if self.slow_replies > 0:
            self.slow_replies -= 1
            # The bank accepted the charge, but its answer came back after timeout_ms.
            raise Timeout(f"no answer within {self.timeout_ms} ms")
        return {"order_id": order_id, "amount": amount, "status": "paid"}

    def refund(self, order_id, amount):
        if amount <= 0:
            raise Declined("amount must be positive")
        self.refunds.append((order_id, amount))
        return {"order_id": order_id, "amount": amount, "status": "refunded"}
