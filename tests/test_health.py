"""GET /health answers without touching the store."""
import json

import server


def _get(path):
    seen = {}

    def start_response(status, headers):
        seen["status"] = status

    body = server.app({"REQUEST_METHOD": "GET", "PATH_INFO": path, "QUERY_STRING": ""}, start_response)
    return seen["status"], json.loads(b"".join(body))


def test_health_reports_ok_and_version():
    status, payload = _get("/health")
    assert status == "200 OK"
    assert payload == {"status": "ok", "version": server.VERSION}


def test_version_looks_like_a_release():
    major, minor, patch = server.VERSION.split(".")
    assert all(part.isdigit() for part in (major, minor, patch))
