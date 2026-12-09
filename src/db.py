"""Rooms and bookings, kept in memory and saved to one JSON file."""
import json
from datetime import datetime
from pathlib import Path

from config import load_config
from models import Booking, Room

SEED_ROOMS = [
    Room("A101", "Quiet room", "A", 2),
    Room("A102", "Pair room", "A", 2, whiteboard=True),
    Room("A210", "Team room", "A", 6, whiteboard=True),
    Room("B004", "Project room", "B", 8, whiteboard=True),
    Room("B110", "Seminar room", "B", 12, whiteboard=True),
    Room("C020", "Reading room", "C", 4),
    Room("C021", "Workshop", "C", 10),
]


class Store:
    def __init__(self, path=None):
        self.path = Path(path or load_config()["db"]["path"])
        self.rooms = list(SEED_ROOMS)
        self.bookings = {}
        self._next_number = 1

    def room(self, room_id):
        for room in self.rooms:
            if room.id == room_id:
                return room
        raise KeyError(f"no such room: {room_id}")

    def new_booking_id(self):
        booking_id = f"B{self._next_number:05d}"
        self._next_number += 1
        return booking_id

    def add(self, booking):
        self.bookings[booking.id] = booking
        return booking

    def bookings_for(self, room_id):
        return [b for b in self.bookings.values() if b.room_id == room_id and not b.cancelled]

    def get_booking(self, booking_id):
        try:
            return self.bookings[booking_id]
        except KeyError:
            raise KeyError(f"no such booking: {booking_id}") from None

    def update(self, booking):
        self.bookings[booking.id] = booking
        return booking

    def close(self):
        """Nothing to close: here so both stores can be used the same way."""

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        rows = [
            {
                "id": b.id,
                "room_id": b.room_id,
                "user": b.user,
                "start": b.start.isoformat(),
                "end": b.end.isoformat(),
                "price": b.price,
                "paid": b.paid,
                "cancelled": b.cancelled,
            }
            for b in self.bookings.values()
        ]
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump({"next_number": self._next_number, "bookings": rows}, f, indent=2)

    def load(self):
        if not self.path.exists():
            return
        with open(self.path, encoding="utf-8") as f:
            data = json.load(f)
        self._next_number = data["next_number"]
        for row in data["bookings"]:
            booking = Booking(
                row["id"],
                row["room_id"],
                row["user"],
                datetime.fromisoformat(row["start"]),
                datetime.fromisoformat(row["end"]),
                row["price"],
                row["paid"],
                row["cancelled"],
            )
            self.bookings[booking.id] = booking
