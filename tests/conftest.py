"""Shared test setup."""
import os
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
from sqlite_store import SqliteStore

STORES = [Store, SqliteStore]


@pytest.fixture(autouse=True)
def fresh_service(tmp_path):
    """Every test starts with an empty store, a new gateway and an empty outbox.

    The store is the dict one by default. Run the whole suite on SQLite with
    ROOMBOOK_STORE=sqlite pytest
    """
    if os.environ.get("ROOMBOOK_STORE") == "sqlite":
        api.store = SqliteStore(tmp_path / "roombook.db")
    else:
        api.store = Store(tmp_path / "roombook.json")
    pay.gateway = Gateway()
    retry.reset_stats()
    mailer.outbox.clear()
    waitlist.clear()
    yield
    api.store.close()


@pytest.fixture
def store(tmp_path):
    """A real SQLite database, new for each test."""
    s = SqliteStore(tmp_path / "rb.db")
    yield s
    s.close()


@pytest.fixture(params=STORES, ids=lambda cls: cls.__name__)
def any_store(request, tmp_path):
    """The same test on both stores."""
    s = request.param(tmp_path / "db")
    yield s
    s.close()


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
