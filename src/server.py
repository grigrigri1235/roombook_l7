"""The public HTTP API.

    GET  /health                   {"status": "ok", "version": VERSION}
    GET  /rooms?seats=4&building=A&whiteboard=1
    GET  /rooms/{id}/free?date=20/11/2026
    POST /bookings                 {"user", "room_id", "date", "start_hour", "end_hour"}
    POST /bookings/{id}/cancel
"""
import json
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

import api
from bookings.dates import format_date
from config import load_config

VERSION = "1.3.0"


def _json(start_response, status, payload):
    body = json.dumps(payload).encode("utf-8")
    start_response(status, [("Content-Type", "application/json"), ("Content-Length", str(len(body)))])
    return [body]


def _room(room):
    return {
        "id": room.id,
        "name": room.name,
        "building": room.building,
        "seats": room.seats,
        "whiteboard": room.whiteboard,
    }


def _booking(booking):
    return {
        "id": booking.id,
        "room_id": booking.room_id,
        "date": format_date(booking.start.date()),
        "start_hour": booking.start.hour,
        "end_hour": booking.end.hour,
        "price": booking.price,
    }


def app(environ, start_response):
    method = environ["REQUEST_METHOD"]
    parts = [p for p in environ.get("PATH_INFO", "").split("/") if p]
    query = {k: v[0] for k, v in parse_qs(environ.get("QUERY_STRING", "")).items()}

    try:
        if method == "GET" and parts == ["health"]:
            return _json(start_response, "200 OK", {"status": "ok", "version": VERSION})

        if method == "GET" and parts == ["rooms"]:
            rooms = api.list_rooms(
                seats=int(query.get("seats", 1)),
                building=query.get("building"),
                whiteboard={"1": True, "0": False}.get(query.get("whiteboard")),
            )
            page_size = load_config()["server"]["page_size"]
            return _json(start_response, "200 OK", [_room(r) for r in rooms[:page_size]])

        if method == "GET" and len(parts) == 3 and parts[0] == "rooms" and parts[2] == "free":
            hours = api.room_free_hours(parts[1], query["date"])
            return _json(start_response, "200 OK", {"room_id": parts[1], "free_hours": hours})

        if method == "POST" and parts == ["bookings"]:
            size = int(environ.get("CONTENT_LENGTH") or 0)
            data = json.loads(environ["wsgi.input"].read(size) or b"{}")
            booking = api.create_booking(
                data["user"], data["room_id"], data["date"], data["start_hour"], data["end_hour"]
            )
            return _json(start_response, "201 Created", _booking(booking))

        if method == "POST" and len(parts) == 3 and parts[0] == "bookings" and parts[2] == "cancel":
            refunded = api.cancel_booking(parts[1])
            return _json(start_response, "200 OK", {"id": parts[1], "refunded": refunded})

    except api.BookingError as problem:
        return _json(start_response, "400 Bad Request", {"error": str(problem)})
    except KeyError as missing:
        return _json(start_response, "400 Bad Request", {"error": f"missing or unknown: {missing}"})

    return _json(start_response, "404 Not Found", {"error": "not found"})


def main():
    server = load_config()["server"]
    with make_server(server["host"], server["port"], app) as httpd:
        print(f"roombook is listening on http://{server['host']}:{server['port']}")
        httpd.serve_forever()


if __name__ == "__main__":
    main()
