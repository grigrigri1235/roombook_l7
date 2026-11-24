"""The three things the service works with."""
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Room:
    id: str
    name: str
    building: str
    seats: int
    whiteboard: bool = False


@dataclass
class Booking:
    id: str
    room_id: str
    user: str
    start: datetime
    end: datetime
    price: int
    paid: bool = False
    cancelled: bool = False


@dataclass
class Order:
    id: str
    amount: int
    paid: bool = False
