"""The same store as db.Store, kept in a real SQLite database."""
import sqlite3
from datetime import datetime
from pathlib import Path

from db import SEED_ROOMS
from models import Booking, Room

SCHEMA = """
CREATE TABLE IF NOT EXISTS rooms (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    building TEXT NOT NULL,
    seats INTEGER NOT NULL,
    whiteboard INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS bookings (
    id TEXT PRIMARY KEY,
    room_id TEXT NOT NULL REFERENCES rooms(id),
    user TEXT NOT NULL,
    start TEXT NOT NULL,
    "end" TEXT NOT NULL,
    price INTEGER NOT NULL,
    paid INTEGER NOT NULL,
    cancelled INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS counter (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    next_number INTEGER NOT NULL
);
"""

COLUMNS = "id, room_id, user, start, \"end\", price, paid, cancelled"


class SqliteStore:
    def __init__(self, path=":memory:"):
        self.path = path if path == ":memory:" else Path(path)
        if self.path != ":memory:":
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(self.path), check_same_thread=False)  # the HTTP server runs in its own thread
        self.db.execute("PRAGMA foreign_keys = ON")  # SQLite leaves foreign keys off by default
        self.db.execute("PRAGMA synchronous = OFF")  # no disk sync: fast tests; a crash may lose data
        self.db.executescript(SCHEMA)
        self.db.executemany(
            "INSERT OR IGNORE INTO rooms VALUES (?, ?, ?, ?, ?)",
            [(r.id, r.name, r.building, r.seats, int(r.whiteboard)) for r in SEED_ROOMS],
        )
        self.db.execute("INSERT OR IGNORE INTO counter VALUES (1, 1)")
        self.db.commit()

    @property
    def rooms(self):
        rows = self.db.execute("SELECT id, name, building, seats, whiteboard FROM rooms ORDER BY rowid")
        return [Room(i, n, b, s, bool(w)) for i, n, b, s, w in rows]

    def room(self, room_id):
        row = self.db.execute(
            "SELECT id, name, building, seats, whiteboard FROM rooms WHERE id = ?", (room_id,)
        ).fetchone()
        if row is None:
            raise KeyError(f"no such room: {room_id}")
        i, n, b, s, w = row
        return Room(i, n, b, s, bool(w))

    def new_booking_id(self):
        (number,) = self.db.execute("SELECT next_number FROM counter").fetchone()
        self.db.execute("UPDATE counter SET next_number = ?", (number + 1,))
        self.db.commit()
        return f"B{number:05d}"

    def add(self, booking):
        self.db.execute(
            f"INSERT INTO bookings ({COLUMNS}) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", _row(booking)
        )
        self.db.commit()
        return booking

    def update(self, booking):
        self.db.execute(
            'UPDATE bookings SET room_id = ?, user = ?, start = ?, "end" = ?, price = ?, '
            "paid = ?, cancelled = ? WHERE id = ?",
            _row(booking)[1:] + (booking.id,),
        )
        self.db.commit()
        return booking

    def bookings_for(self, room_id):
        rows = self.db.execute(
            f"SELECT {COLUMNS} FROM bookings WHERE room_id = ? AND cancelled = 0 ORDER BY rowid",
            (room_id,),
        )
        return [_booking(row) for row in rows]

    def get_booking(self, booking_id):
        row = self.db.execute(
            f"SELECT {COLUMNS} FROM bookings WHERE id = ?", (booking_id,)
        ).fetchone()
        if row is None:
            raise KeyError(f"no such booking: {booking_id}")
        return _booking(row)

    def save(self):
        self.db.commit()

    def load(self):
        """Nothing to do: the data is already in the database."""

    def close(self):
        self.db.close()


def _row(b):
    return (b.id, b.room_id, b.user, b.start.isoformat(), b.end.isoformat(),
            b.price, int(b.paid), int(b.cancelled))


def _booking(row):
    i, room_id, user, start, end, price, paid, cancelled = row
    return Booking(i, room_id, user, datetime.fromisoformat(start), datetime.fromisoformat(end),
                   price, bool(paid), bool(cancelled))
