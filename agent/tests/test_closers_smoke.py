"""Smoke tests for the closer demos 10 to 14. Fake models, no API."""
import importlib

import pytest
from langchain.messages import AIMessage

import api
import common
from fakes import FakeModel, call, fake_model
from payments import pay
from seed import WEEK

BOOK = call("create_booking", room_id="A210", date="30/11/2026", start_hour=10, end_hour=11)
PRICE = call("get_price", room_id="A210", date="30/11/2026", start_hour=10, end_hour=11)
EMAIL = "dana@example.com"


@pytest.fixture(autouse=True)
def no_tracing(monkeypatch):
    for name in ("LANGSMITH_API_KEY", "LANGSMITH_TRACING", "LANGCHAIN_TRACING_V2"):
        monkeypatch.delenv(name, raising=False)


def run(script, monkeypatch, model, answer=None):
    monkeypatch.setattr(common, "make_model", lambda *a, **k: model)
    if answer is not None:
        monkeypatch.setattr("builtins.input", lambda prompt="": answer)
    importlib.import_module(script).main()


class SpyModel(FakeModel):
    """A fake model that keeps every message list it was sent."""

    seen: list = []

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.seen.append(list(messages))
        return super()._generate(messages, stop, run_manager, **kwargs)


# 10_ask: the pause, then approve or reject


def test_ask_approve_books(monkeypatch, capsys):
    run("10_ask", monkeypatch, fake_model(PRICE, BOOK, AIMessage("Booked A210.")), "y")
    out = capsys.readouterr().out
    assert "Paused: create_booking {'room_id': 'A210'" in out
    assert "Agent: Booked A210." in out
    assert "B00001" in api.store.bookings
    assert len(pay.gateway.charges) == 1


def test_ask_reject_does_not_book(monkeypatch, capsys):
    run("10_ask", monkeypatch, fake_model(PRICE, BOOK, AIMessage("OK, not booked.")), "n")
    out = capsys.readouterr().out
    assert "Paused: create_booking" in out
    assert "Agent: OK, not booked." in out
    assert api.store.bookings == {}
    assert pay.gateway.charges == []


# 11_guard: someone else's booking is blocked


def test_guard_blocks_other_users_booking(monkeypatch, capsys):
    model = fake_model(call("cancel_booking", booking_id="B00001"), AIMessage("I can't."))
    run("11_guard", monkeypatch, model)
    out = capsys.readouterr().out
    assert "tool  cancel_booking: Blocked: you can cancel only your own bookings." in out
    assert "B00001 cancelled: False" in out
    assert "Refunds: []" in out
    assert not api.store.bookings["B00001"].cancelled
    assert pay.gateway.refunds == []


def test_guard_lets_the_owner_cancel(monkeypatch, capsys):
    monkeypatch.setattr(common, "USER", common.OTHER)
    model = fake_model(call("cancel_booking", booking_id="B00001"), AIMessage("Done."))
    run("11_guard", monkeypatch, model)
    out = capsys.readouterr().out
    assert "Cancelled B00001. Refunded 20 shekels." in out
    assert api.store.bookings["B00001"].cancelled
    assert pay.gateway.refunds == [("B00001", 20)]


# 12_limit: the limit ends the run, not the model


def test_limit_stops_one_call_at_a_time(monkeypatch, capsys):
    days = [call("room_free_hours", room_id="B110", date=d) for d in WEEK]
    model = fake_model(call("list_rooms", seats=12), *days, AIMessage("never sent"))
    run("12_limit", monkeypatch, model)
    out = capsys.readouterr().out
    assert out.count("tool  room_free_hours: B110 has no free hours") == 4
    assert "Ended with: Tool call limit reached: run limit exceeded (6/5 calls)." in out
    assert "never sent" not in out


def test_limit_stops_seven_calls_in_one_batch(monkeypatch, capsys):
    calls = [call("room_free_hours", room_id="B110", date=d).tool_calls[0] for d in WEEK]
    model = fake_model(AIMessage("", tool_calls=calls), AIMessage("never sent"))
    run("12_limit", monkeypatch, model)
    out = capsys.readouterr().out
    # Over the limit in one batch: none of the 7 calls runs.
    assert "B110 has no free hours" not in out
    assert out.count("Execution stopped before this tool call") == 5
    assert "Ended with: Tool call limit reached: run limit exceeded (7/5 calls)." in out
    assert "never sent" not in out


# 13_builtins: PII redaction before the model


def test_builtins_model_never_sees_the_email(monkeypatch, capsys):
    model = SpyModel(responses=[PRICE, BOOK, AIMessage("Booked A210.")])
    run("13_builtins", monkeypatch, model)
    out = capsys.readouterr().out
    sent = [m.text for messages in model.seen for m in messages]
    assert len(model.seen) == 3
    assert all(EMAIL not in text for text in sent)
    assert "[REDACTED_EMAIL]" in model.seen[0][-1].text
    assert "[REDACTED_EMAIL]" in out
    assert EMAIL not in out
    assert "Here is a summary" not in out


# 14_trace: no key, no run


def test_trace_without_key_stops(monkeypatch, capsys):
    def no_model(*a, **k):
        raise AssertionError("no model should be built")

    monkeypatch.setattr(common, "make_model", no_model)
    importlib.import_module("14_trace").main()
    out = capsys.readouterr().out
    assert out == "No LANGSMITH_API_KEY set, so there is nothing to trace.\n"


def test_trace_without_tracing_flag_stops(monkeypatch, capsys):
    monkeypatch.setenv("LANGSMITH_API_KEY", "dummy")

    def no_model(*a, **k):
        raise AssertionError("no model should be built")

    monkeypatch.setattr(common, "make_model", no_model)
    importlib.import_module("14_trace").main()
    assert "LANGSMITH_TRACING=true" in capsys.readouterr().out
