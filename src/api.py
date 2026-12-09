"""What the service can do. The HTTP layer in server.py calls these."""
from datetime import datetime, time

from bookings.dates import parse_date
from bookings.pricing import booking_price
from config import load_config
from db import Store
import waitlist
from jobs.mailer import send_cancellation, send_confirmation, send_room_free
from models import Booking, Order
from payments.pay import refund
from payments.retry import pay_for_booking
from rooms.availability import free_hours, is_available
from rooms.search import search_rooms

store = Store()


class BookingError(Exception):
    """The request cannot be done. The message is shown to the user."""


def list_rooms(seats=1, building=None, whiteboard=None):
    return search_rooms(store.rooms, seats=seats, building=building, whiteboard=whiteboard)


def room_free_hours(room_id, date_text):
    day = parse_date(date_text)
    return free_hours(store.bookings_for(room_id), day)


def create_booking(user, room_id, date_text, start_hour, end_hour):
    rules = load_config()["booking"]
    if not rules["open_hour"] <= start_hour < end_hour <= rules["close_hour"]:
        raise BookingError("the room is closed at that time")
    if end_hour - start_hour > rules["max_hours"]:
        raise BookingError(f"a booking can be at most {rules['max_hours']} hours")

    room = store.room(room_id)
    day = parse_date(date_text)
    start = datetime.combine(day, time(start_hour))
    end = datetime.combine(day, time(end_hour))
    if not is_available(store.bookings_for(room_id), start, end):
        raise BookingError("the room is taken at that time")

    booking = Booking(
        id=store.new_booking_id(),
        room_id=room_id,
        user=user,
        start=start,
        end=end,
        price=booking_price(room, start_hour, end_hour),
    )
    order = Order(id=booking.id, amount=booking.price)
    if not pay_for_booking(order):
        raise BookingError("the card was declined")
    booking.paid = True
    store.add(booking)
    send_confirmation(booking, room)
    return booking


def cancel_booking(booking_id, now=None):
    try:
        booking = store.get_booking(booking_id)
    except KeyError:
        raise BookingError("no such booking") from None
    if booking.cancelled:
        raise BookingError("no such booking")
    refunded = refund(booking, now or datetime.now())
    booking.cancelled = True
    store.update(booking)
    send_cancellation(booking, refunded)
    user = waitlist.next_in_line(booking.room_id, booking.start.date())
    if user is not None:
        send_room_free(user, booking)
    return refunded


def join_waitlist(user, room_id, date_text):
    """Wait for a room that is taken. Returns the place in line."""
    store.room(room_id)
    return waitlist.join(user, room_id, parse_date(date_text))
