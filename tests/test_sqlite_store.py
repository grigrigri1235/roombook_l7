"""Rules only the real engine enforces. The dict store cannot run these."""
import sqlite3

import pytest

from sqlite_store import SqliteStore

pytestmark = pytest.mark.integration


def test_booking_for_unknown_room_is_refused(store, make_booking):
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY constraint failed"):
        store.add(make_booking(room_id="Z999"))


def test_foreign_keys_are_switched_on(store):
    assert store.db.execute("PRAGMA foreign_keys").fetchone() == (1,)


def test_duplicate_booking_id_is_refused(store, make_booking):
    store.add(make_booking())
    with pytest.raises(sqlite3.IntegrityError):
        store.add(make_booking())


def test_data_survives_close_and_reopen(tmp_path, make_booking):
    first = SqliteStore(tmp_path / "again.db")
    booking = first.add(make_booking())
    first.close()
    second = SqliteStore(tmp_path / "again.db")
    assert second.get_booking(booking.id) == booking
    second.close()


def test_each_store_fixture_is_a_fresh_database(store):
    assert store.bookings_for("A210") == []
