"""Shared test setup."""
from datetime import datetime

import pytest

import api
import waitlist
from config import load_config
from db import Store
from jobs import mailer
from models import Booking
from payments import pay, retry
from payments.gateway import Gateway


@pytest.fixture(autouse=True)
def fresh_service(tmp_path):
    """Every test starts with an empty store, a new gateway and an empty outbox."""
    api.store = Store(tmp_path / "roombook.json")
    pay.gateway = Gateway()
    retry.reset_stats()
    mailer.outbox.clear()
    waitlist.clear()
    yield


@pytest.fixture
def rooms():
    return list(api.store.rooms)


@pytest.fixture
def gateway():
    return pay.gateway


@pytest.fixture
def opening_hours():
    rules = load_config()["booking"]
    return rules["open_hour"], rules["close_hour"]


@pytest.fixture
def make_booking():
    def _make(price=50, start=datetime(2026, 11, 20, 14, 0), hours=2, room_id="A210"):
        end = start.replace(hour=start.hour + hours)
        return Booking("B00001", room_id, "noa@campus.example", start, end, price, paid=True)

    return _make
