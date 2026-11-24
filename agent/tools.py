"""roombook's own functions, as tools the model can call."""
from langchain.tools import tool

import common
import api
from bookings.dates import format_date, parse_date
from bookings.pricing import booking_price

ERRORS = (api.BookingError, KeyError, ValueError)


def error(e):
    return f"Error: {e.args[0]}"


@tool
def list_rooms(seats: int = 1, building: str = "", whiteboard: bool = False) -> str:
    """List rooms with at least `seats` seats. Optional: building (A, B or C), whiteboard=True."""
    rooms = api.list_rooms(seats, building or None, True if whiteboard else None)
    if not rooms:
        return "No room matches."
    return "\n".join(
        f"{r.id}: {r.name}, building {r.building}, {r.seats} seats"
        + (", whiteboard" if r.whiteboard else "")
        for r in rooms
    )


@tool
def room_free_hours(room_id: str, date: str) -> str:
    """Free hours of a room on a date (DD/MM/YYYY). Each number starts a free hour."""
    try:
        api.store.room(room_id)
        hours = api.room_free_hours(room_id, date)
    except ERRORS as e:
        return error(e)
    if not hours:
        return f"{room_id} has no free hours on {date}."
    return f"{room_id} on {date} is free at: " + ", ".join(str(h) for h in hours)


@tool
def get_price(room_id: str, date: str, start_hour: int, end_hour: int) -> str:
    """Price in shekels of booking a room from start_hour to end_hour on a date (DD/MM/YYYY)."""
    try:
        parse_date(date)
        room = api.store.room(room_id)
    except ERRORS as e:
        return error(e)
    if end_hour <= start_hour:
        return "Error: end_hour must be after start_hour"
    price = booking_price(room, start_hour, end_hour)
    return f"{room_id} on {date}, {start_hour}:00-{end_hour}:00 costs {price} shekels."


@tool
def create_booking(room_id: str, date: str, start_hour: int, end_hour: int) -> str:
    """Book a room for the user and charge their card. Date is DD/MM/YYYY, hours 24h."""
    try:
        b = api.create_booking(common.USER, room_id, date, start_hour, end_hour)
    except ERRORS as e:
        return error(e)
    return f"Booked {b.id}: {room_id} on {date}, {start_hour}:00-{end_hour}:00, paid {b.price} shekels."


@tool
def cancel_booking(booking_id: str) -> str:
    """Cancel a booking by its id, for example B00001."""
    try:
        refunded = api.cancel_booking(booking_id, now=common.NOW)
    except ERRORS as e:
        return error(e)
    return f"Cancelled {booking_id}. Refunded {refunded} shekels."


@tool
def list_my_bookings() -> str:
    """List the user's bookings that are not cancelled."""
    mine = [b for b in api.store.bookings.values() if b.user == common.USER and not b.cancelled]
    if not mine:
        return "You have no bookings."
    return "\n".join(
        f"{b.id}: {b.room_id} on {format_date(b.start.date())}, "
        f"{b.start.hour}:00-{b.end.hour}:00, {b.price} shekels"
        for b in mine
    )


TOOLS = [list_rooms, room_free_hours, get_price, create_booking, cancel_booking, list_my_bookings]
