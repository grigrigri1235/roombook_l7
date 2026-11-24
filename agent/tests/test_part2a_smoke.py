"""Smoke tests for demos 1 to 4 (Part 2). A scripted model, no API."""
import importlib

import pytest
from langchain.messages import AIMessage

import api
import common
from fakes import FakeModel, call, fake_model
from payments import pay

D = "30/11/2026"
BOOK_C020 = [
    call("list_rooms", seats=4),
    call("room_free_hours", room_id="C020", date=D),
    call("get_price", room_id="C020", date=D, start_hour=10, end_hour=11),
    call("create_booking", room_id="C020", date=D, start_hour=10, end_hour=11),
]
DONE = AIMessage("Booked B00030: C020 on 30/11/2026, 10:00-11:00.")


def load(name):
    return importlib.import_module(name)


def use_model(monkeypatch, model):
    monkeypatch.setattr(common, "make_model", lambda name=None: model)


class Recorder(FakeModel):
    """A fake that also records how many messages it was sent."""
    seen: list = []

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.seen.append(len(messages))
        return super()._generate(messages, stop, run_manager, **kwargs)


def test_01_book_prints_the_loop(monkeypatch, capsys):
    use_model(monkeypatch, fake_model(*BOOK_C020, DONE))
    load("01_book").main()
    out = capsys.readouterr().out
    lines = out.splitlines()
    assert lines[0].startswith("human Book me a room for 4 people")
    for name in ["list_rooms", "room_free_hours", "get_price", "create_booking"]:
        assert f"-> {name}(" in out
        assert f"tool  {name}:" in out
    assert out.index("-> get_price") < out.index("-> create_booking")
    assert "tool  create_booking: Booked B00030" in out
    assert lines[-1].startswith("ai    Booked B00030")
    assert api.store.bookings["B00030"].user == common.USER
    assert len(pay.gateway.charges) == 1


def test_02_swap_model_runs_both_strings(monkeypatch, capsys):
    mod = load("02_swap_model")
    asked = []

    def make(name=None):
        asked.append(name)
        if name == mod.MODEL_A:
            return fake_model(*BOOK_C020, DONE)
        return fake_model(BOOK_C020[0], *BOOK_C020[2:], DONE)

    monkeypatch.setattr(common, "make_model", make)
    mod.main()
    out = capsys.readouterr().out
    assert asked == [mod.MODEL_A, mod.MODEL_B]
    a = "list_rooms -> room_free_hours -> get_price -> create_booking"
    b = "list_rooms -> get_price -> create_booking"
    assert f"{mod.MODEL_A}: {a}\n" in out
    assert f"{mod.MODEL_B}: {b}\n" in out
    # Each run starts from a fresh seed, so both book B00030.
    assert out.count("Booked B00030") == 2


def test_03_memory_same_thread_remembers(monkeypatch, capsys):
    later = call("create_booking", room_id="C020", date=D, start_hour=11, end_hour=12)
    model = Recorder(responses=[
        *BOOK_C020, DONE,
        later, AIMessage("Booked B00031: C020, 11:00-12:00."),
        AIMessage("Which room do you mean?"),
    ])
    model.seen = []
    use_model(monkeypatch, model)
    load("03_memory").main()
    out = capsys.readouterr().out.splitlines()
    assert out[0] == "[t1, 10 messages] Book me a room for 4 people tomorrow at 10"
    assert out[2] == "[t1, 14 messages] Same room, one hour later"
    assert out[4] == "[t2, 2 messages] Same room, one hour later"
    assert out[5] == "  Which room do you mean?"
    # Turn 2 on t1: the model saw the whole first turn. On t2: only the prompt and the question.
    assert model.seen[5] == 1 + 10 + 1
    assert model.seen[-1] == 2
    assert api.store.bookings["B00031"].start.hour == 11


def test_04_structured_returns_an_object(monkeypatch, capsys):
    mod = load("04_structured")
    summary = call("BookingSummary", room="C020", date=D, start=10, end=11, price=10)
    use_model(monkeypatch, fake_model(*BOOK_C020, summary))
    mod.main()
    out = capsys.readouterr().out
    assert "BookingSummary(room='C020', date='30/11/2026', start=10, end=11, price=10)" in out
    assert "price: 10" in out
    assert "B00030" in api.store.bookings


@pytest.mark.parametrize("name", ["01_book", "02_swap_model", "03_memory", "04_structured"])
def test_scripts_build_the_model_through_common(name):
    src = (common.Path(common.__file__).parent / f"{name}.py").read_text()
    assert "common.make_model(" in src
    assert "from common import" not in src
