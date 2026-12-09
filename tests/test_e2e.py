"""End-to-end: start the real server on a free local port and talk HTTP to it."""
import json
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from wsgiref.simple_server import WSGIRequestHandler, make_server

import pytest

from server import app

pytestmark = pytest.mark.e2e

BOOKING = {
    "user": "noa@campus.example",
    "room_id": "A210",
    "date": "20/11/2026",
    "start_hour": 10,
    "end_hour": 12,
}


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture
def port():
    httpd = make_server("127.0.0.1", 0, app, handler_class=QuietHandler)  # 0: the system picks a free port
    thread = Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield httpd.server_port
    httpd.shutdown()
    httpd.server_close()
    thread.join(timeout=5)


def post(port, path, payload=None):
    """POST JSON, return (status, parsed body). Error statuses are returned, not raised."""
    request = Request(
        f"http://127.0.0.1:{port}{path}",
        data=json.dumps(payload or {}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=5) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        with error:
            return error.code, json.load(error)


def test_book_a_room(port):
    status, body = post(port, "/bookings", BOOKING)
    assert status == 201
    assert body["room_id"] == "A210"
    assert body["price"] == 20


def test_booking_the_same_room_again_is_refused(port):
    assert post(port, "/bookings", BOOKING)[0] == 201
    status, body = post(port, "/bookings", BOOKING)
    assert status == 400
    assert body["error"] == "the room is taken at that time"


def test_cancel_a_booking(port):
    _, booking = post(port, "/bookings", BOOKING)
    status, body = post(port, f"/bookings/{booking['id']}/cancel")
    assert status == 200
    assert body["id"] == booking["id"]
    assert post(port, f"/bookings/{booking['id']}/cancel")[0] == 400
