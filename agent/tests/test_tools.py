"""Plain tests of the tools, the seed and the shared setup. No model."""
from pathlib import Path

from langchain.messages import AIMessage, HumanMessage, ToolMessage

import api
import common
import seed
from bookings import pricing
from config import load_config
from fakes import FakeEmbeddings, call
from payments import pay
from tools import TOOLS, cancel_booking, create_booking, get_price, list_my_bookings, list_rooms, room_free_hours

POLICY = Path(__file__).resolve().parent.parent / "policy.md"


def book(room_id="A210", date="30/11/2026", start=10, end=11):
    args = {"room_id": room_id, "date": date, "start_hour": start, "end_hour": end}
    return create_booking.invoke(args)


def longest_free_run(hours):
    best = run = 0
    for h in range(8, 22):
        run = run + 1 if h in hours else 0
        best = max(best, run)
    return best


def test_today_is_a_sunday_and_in_the_prompt():
    assert common.WEEKDAY == "Sunday"
    assert "Sunday 29/11/2026" in common.SYSTEM_PROMPT
    assert "get_price" in common.SYSTEM_PROMPT


def test_six_tools():
    names = [t.name for t in TOOLS]
    assert names == ["list_rooms", "room_free_hours", "get_price",
                     "create_booking", "cancel_booking", "list_my_bookings"]
    assert all(t.description for t in TOOLS)


def test_list_rooms():
    assert list_rooms.invoke({"seats": 12}) == "B110: Seminar room, building B, 12 seats, whiteboard"
    assert list_rooms.invoke({"seats": 4}).splitlines()[0].startswith("C020")
    assert "A101" not in list_rooms.invoke({"seats": 2, "whiteboard": True})
    assert list_rooms.invoke({"seats": 2, "building": "C"}).count("\n") == 1
    assert list_rooms.invoke({"seats": 50}) == "No room matches."


def test_room_free_hours():
    assert room_free_hours.invoke({"room_id": "A210", "date": "30/11/2026"}).endswith("8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21")
    book(start=10, end=12)
    assert "9, 12" in room_free_hours.invoke({"room_id": "A210", "date": "30/11/2026"})
    assert room_free_hours.invoke({"room_id": "Z9", "date": "30/11/2026"}) == "Error: no such room: Z9"
    assert room_free_hours.invoke({"room_id": "A210", "date": "31/11/2026"}) == "Error: bad day: 31"


def test_get_price():
    args = {"room_id": "A210", "date": "30/11/2026", "start_hour": 17, "end_hour": 19}
    assert get_price.invoke(args) == "A210 on 30/11/2026, 17:00-19:00 costs 25 shekels."
    args = {"room_id": "B110", "date": "05/12/2026", "start_hour": 20, "end_hour": 22}
    assert "costs 40 shekels" in get_price.invoke(args)
    args = {"room_id": "A210", "date": "2026-11-30", "start_hour": 10, "end_hour": 11}
    assert get_price.invoke(args).startswith("Error:")
    args = {"room_id": "A210", "date": "30/11/2026", "start_hour": 11, "end_hour": 10}
    assert get_price.invoke(args).startswith("Error:")


def test_create_booking_charges_the_user():
    assert book() == "Booked B00001: A210 on 30/11/2026, 10:00-11:00, paid 10 shekels."
    assert api.store.bookings["B00001"].user == common.USER
    assert pay.gateway.charges == [("B00001", 10)]


def test_create_booking_errors():
    assert book(start=10, end=15) == "Error: a booking can be at most 4 hours"
    assert book(start=7, end=9) == "Error: the room is closed at that time"
    assert book(room_id="Z9") == "Error: no such room: Z9"
    book()
    assert book() == "Error: the room is taken at that time"
    assert pay.gateway.charges == [("B00001", 10)]


def test_cancel_booking():
    book()  # 30/11 10:00, 25 hours after common.NOW: full refund
    assert cancel_booking.invoke({"booking_id": "B00001"}) == "Cancelled B00001. Refunded 10 shekels."
    assert cancel_booking.invoke({"booking_id": "B00001"}) == "Error: no such booking"
    assert cancel_booking.invoke({"booking_id": "B99999"}) == "Error: no such booking"


def test_list_my_bookings():
    assert list_my_bookings.invoke({}) == "You have no bookings."
    book()
    api.create_booking(common.OTHER, "A101", "30/11/2026", 10, 11)
    assert list_my_bookings.invoke({}) == "B00001: A210 on 30/11/2026, 10:00-11:00, 10 shekels"


def test_seed_b00001_belongs_to_someone_else():
    assert seed.seed() == 29
    first = api.store.bookings["B00001"]
    assert first.user == common.OTHER
    assert (first.room_id, first.start.day, first.start.month) == ("A101", 30, 11)
    assert list_my_bookings.invoke({}) == "You have no bookings."
    assert pay.gateway.charges == []


def test_seed_fills_the_room_for_12_all_week():
    seed.seed()
    assert list_rooms.invoke({"seats": 12}).startswith("B110")
    for day in seed.WEEK:
        hours = api.room_free_hours("B110", day)
        assert longest_free_run(hours) < 3, day


def test_seed_leaves_demo_1_free():
    seed.seed()
    assert 10 in api.room_free_hours("C020", "30/11/2026")
    assert 10 in api.room_free_hours("A210", "30/11/2026")


def test_seed_twice_gives_the_same_ids():
    seed.seed()
    seed.seed()
    assert sorted(api.store.bookings)[0] == "B00001"
    assert len(api.store.bookings) == 29


def test_policy_matches_the_code():
    text = POLICY.read_text(encoding="utf-8")
    rules = load_config()["booking"]
    assert "refund" not in text.lower()
    assert f"from {rules['open_hour']}:00 to {rules['close_hour']}:00" in text
    assert f"at most {rules['max_hours']} hours" in text
    assert f"{pricing.HOURLY_RATE} shekels per hour" in text
    assert f"{pricing.LARGE_ROOM_SEATS} seats or more, costs {pricing.LARGE_ROOM_RATE} shekels" in text
    assert f"from {pricing.EVENING_START}:00 on costs {pricing.EVENING_EXTRA} shekels extra" in text
    room = api.store.room("A210")
    assert f"costs {pricing.booking_price(room, 17, 19)} shekels" in text
    assert len(api.store.rooms) == 7 and max(r.seats for r in api.store.rooms) == 12


def test_show_prints_one_line_per_message(capsys):
    common.show([HumanMessage("Book A210"), call("create_booking", room_id="A210"),
                 ToolMessage("Booked B00001", tool_call_id="call_create_booking", name="create_booking"),
                 ToolMessage("A\nB", tool_call_id="c2", name="list_rooms"),
                 AIMessage("x" * 300)])
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 5
    assert lines[3] == "tool  list_rooms: A B"
    assert lines[1] == "ai    -> create_booking({'room_id': 'A210'})"
    assert lines[2] == "tool  create_booking: Booked B00001"
    assert len(lines[3]) < 110


def test_fake_embeddings_same_text_same_vector():
    emb = FakeEmbeddings()
    assert emb.embed_query("open hours") == emb.embed_documents(["open hours"])[0]
    assert len(emb.embed_query("x")) == 64

