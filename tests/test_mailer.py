from jobs import mailer
from models import Room

ROOM = Room("A210", "Team room", "A", 6, whiteboard=True)


def test_confirmation_goes_to_the_user(make_booking):
    message = mailer.send_confirmation(make_booking(), ROOM)
    assert message["to"] == "noa@campus.example"


def test_confirmation_names_the_room_and_the_day(make_booking):
    message = mailer.send_confirmation(make_booking(), ROOM)
    assert "Team room (A210)" in message["body"]
    assert "20/11/2026" in message["body"]


def test_cancellation_says_what_was_refunded(make_booking):
    message = mailer.send_cancellation(make_booking(), 25)
    assert "We refunded 25" in message["body"]


def test_mail_is_kept_in_the_outbox(make_booking):
    mailer.send_confirmation(make_booking(), ROOM)
    mailer.send_cancellation(make_booking(), 0)
    assert len(mailer.outbox) == 2


def test_mail_comes_from_the_configured_address(make_booking):
    message = mailer.send_confirmation(make_booking(), ROOM)
    assert message["from"] == "rooms@campus.example"
