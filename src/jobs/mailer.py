"""Emails to the person who booked."""
from bookings.dates import format_date
from config import load_config

outbox = []  # in development, mail is kept here and never sent


def _message(to, subject, body):
    mail = load_config()["mail"]
    return {
        "from": mail["from"],
        "to": to,
        "subject": subject,
        "body": body,
        "via": f"{mail['smtp_host']}:{mail['smtp_port']}",
    }


def send_confirmation(booking, room):
    """Tell the user the room is theirs."""
    body = (
        f"{room.name} ({room.id}) is booked for you on {format_date(booking.start.date())}, "
        f"{booking.start.hour}:00 to {booking.end.hour}:00. You paid {booking.price}."
    )
    message = _message(booking.user, f"Room {room.id} is booked", body)
    outbox.append(message)
    return message


def send_cancellation(booking, refunded):
    """Tell the user the booking is cancelled and what came back."""
    body = f"Booking {booking.id} is cancelled. We refunded {refunded}."
    message = _message(booking.user, f"Booking {booking.id} cancelled", body)
    outbox.append(message)
    return message


def send_room_free(user, booking):
    """Tell a user on the waitlist that the room they wanted is free again."""
    body = (
        f"Room {booking.room_id} is free on {format_date(booking.start.date())}, "
        f"{booking.start.hour}:00 to {booking.end.hour}:00. Book it before someone else does."
    )
    message = _message(user, f"Room {booking.room_id} is free", body)
    outbox.append(message)
    return message
