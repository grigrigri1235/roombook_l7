"""What a booking costs, written as a list of rules."""
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Rule:
    name: str
    applies: Callable  # (room, start_hour, end_hour) -> bool
    amount: Callable  # (room, start_hour, end_hour) -> shekels


RULES = [
    Rule(
        "base rate",
        lambda room, start, end: True,
        lambda room, start, end: 10 * (end - start),
    ),
    Rule(
        "large room",
        lambda room, start, end: room.seats >= 8,
        lambda room, start, end: 5 * (end - start),
    ),
    Rule(
        "evening",
        lambda room, start, end: end > 18,
        lambda room, start, end: 5 * (end - max(start, 18)),
    ),
]


def price_lines(room, start_hour, end_hour):
    """Each rule that applies, with its amount: [(name, shekels), ...]."""
    return [
        (rule.name, rule.amount(room, start_hour, end_hour))
        for rule in RULES
        if rule.applies(room, start_hour, end_hour)
    ]


def price(room, start_hour, end_hour):
    """Price of one booking of `room` from start_hour to end_hour."""
    return sum(amount for _, amount in price_lines(room, start_hour, end_hour))
