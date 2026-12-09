"""Smoke test of a running roombook. Skipped unless BASE_URL is set.

    BASE_URL=http://127.0.0.1:8080 EXPECTED_VERSION=1.2.0 pytest tests/smoke
"""
import json
import os
import urllib.error
import urllib.request

import pytest

BASE_URL = os.environ.get("BASE_URL", "").rstrip("/")

pytestmark = [
    pytest.mark.smoke,
    pytest.mark.skipif(not BASE_URL, reason="BASE_URL is not set: no server to smoke-test"),
]


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(BASE_URL + path, data=data, method=method)
    try:
        with urllib.request.urlopen(request, timeout=5) as reply:
            return reply.status, json.loads(reply.read())
    except urllib.error.HTTPError as problem:
        return problem.code, json.loads(problem.read())


def test_health_reports_the_deployed_version():
    status, payload = call("GET", "/health")
    assert status == 200 and payload["status"] == "ok"
    print(f"SMOKE version={payload['version']}")
    expected = os.environ.get("EXPECTED_VERSION")
    if expected:
        assert payload["version"] == expected


def test_read_lists_rooms():
    status, rooms = call("GET", "/rooms?seats=1")
    assert status == 200 and len(rooms) > 0


def test_write_creates_a_booking():
    status, booking = call(
        "POST",
        "/bookings",
        {"user": "smoke", "room_id": "A101", "date": "20/11/2030", "start_hour": 9, "end_hour": 10},
    )
    assert status == 201, booking
    assert booking["room_id"] == "A101"
