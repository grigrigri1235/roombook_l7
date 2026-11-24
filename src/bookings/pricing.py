"""What a booking costs, in whole shekels."""

HOURLY_RATE = 10
LARGE_ROOM_SEATS = 8
LARGE_ROOM_RATE = 15
EVENING_START = 18
EVENING_EXTRA = 5


def booking_price(room, start_hour, end_hour):
    """Price of one booking of `room` from start_hour to end_hour."""
    hours = end_hour - start_hour
    rate = LARGE_ROOM_RATE if room.seats >= LARGE_ROOM_SEATS else HOURLY_RATE
    price = rate * hours
    evening_hours = max(0, end_hour - max(start_hour, EVENING_START))
    price += EVENING_EXTRA * evening_hours
    return price
