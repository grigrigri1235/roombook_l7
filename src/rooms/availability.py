"""When a room is free."""
from config import load_config


def overlaps(start_a, end_a, start_b, end_b):
    """True when two time ranges share any time."""
    return start_a < end_b and start_b < end_a


def is_available(bookings, start, end):
    """True when none of the room's bookings overlaps start..end."""
    return not any(overlaps(start, end, b.start, b.end) for b in bookings)


def free_hours(bookings, day):
    """Hours of `day` (a date) when the room has no booking."""
    booking_rules = load_config()["booking"]
    taken = set()
    for b in bookings:
        if b.start.date() == day:
            taken.update(range(b.start.hour, b.end.hour))
    return [h for h in range(booking_rules["open_hour"], booking_rules["close_hour"]) if h not in taken]
