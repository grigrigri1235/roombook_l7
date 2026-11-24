"""Smoke tests for 05_stream, 06_rag, mcp_server and 07_mcp. Fake models, no API."""
import asyncio
import importlib

from langchain.messages import AIMessage
from langchain_mcp_adapters.client import MultiServerMCPClient

import api
import common
from fakes import FakeEmbeddings, call, fake_model
from payments import pay

stream = importlib.import_module("05_stream")
rag = importlib.import_module("06_rag")
mcp_demo = importlib.import_module("07_mcp")


def use_model(monkeypatch, *messages):
    monkeypatch.setattr(common, "make_model", lambda name=None: fake_model(*messages))


def test_stream_prints_each_step(monkeypatch, capsys):
    use_model(
        monkeypatch,
        call("list_rooms", seats=4),
        call("room_free_hours", room_id="A210", date="30/11/2026"),
        call("get_price", room_id="A210", date="30/11/2026", start_hour=10, end_hour=11),
        call("create_booking", room_id="A210", date="30/11/2026", start_hour=10, end_hour=11),
        AIMessage("Booked A210 on 30/11/2026, 10:00-11:00."),
    )
    stream.main()
    lines = capsys.readouterr().out.splitlines()
    nodes = [line.split()[0] for line in lines]
    assert nodes == ["[model]", "[tools]"] * 4 + ["[model]"]
    assert lines[0].startswith("[model] ai    -> list_rooms(")
    assert "tool  create_booking: Booked B00030" in lines[7]
    assert lines[-1] == "[model] ai    Booked A210 on 30/11/2026, 10:00-11:00."
    assert "B00030" in api.store.bookings
    assert len(pay.gateway.charges) == 1


def test_policy_store_finds_the_4_hour_rule(monkeypatch):
    monkeypatch.setattr(common, "make_embeddings", FakeEmbeddings)
    store = rag.make_store()
    best = store.similarity_search("Can I book 5 hours long?", k=2)[0]
    assert best.page_content.startswith("## How long you can book")
    assert "at most 4 hours" in best.page_content


def test_policy_chunks_skip_the_title(monkeypatch):
    monkeypatch.setattr(common, "make_embeddings", FakeEmbeddings)
    store = rag.make_store()
    texts = [d.page_content for d in store.similarity_search("rooms", k=10)]
    assert len(texts) == 5
    assert all(t.startswith("## ") for t in texts)


def test_rag_agent_searches_then_answers(monkeypatch, capsys):
    monkeypatch.setattr(common, "make_embeddings", FakeEmbeddings)
    use_model(
        monkeypatch,
        call("search_policy", query="How long can I book?"),
        AIMessage("No. A booking can be at most 4 hours."),
    )
    rag.main()
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "human Can I book a room for 5 hours?"
    assert lines[1].startswith("ai    -> search_policy(")
    assert lines[2].startswith("tool  search_policy: ## How long you can book")
    assert lines[3] == "ai    No. A booking can be at most 4 hours."
    assert "Error" not in lines[2]


async def load_mcp_tools():
    client = MultiServerMCPClient(mcp_demo.ROOMS)
    tools = await client.get_tools()
    every = await tools[0].ainvoke({})
    boards = await tools[0].ainvoke({"whiteboard": True})
    return tools, every[0]["text"], boards[0]["text"]


def test_mcp_server_gives_list_rooms():
    tools, every, boards = asyncio.run(load_mcp_tools())
    assert [t.name for t in tools] == ["list_rooms"]
    assert set(tools[0].args) == {"seats", "whiteboard"}
    assert len(every.splitlines()) == 7
    assert "B110: 12 seats, whiteboard" in every
    assert boards.splitlines() == [line for line in every.splitlines() if "whiteboard" in line]


def test_mcp_agent_calls_the_server(monkeypatch, capsys):
    use_model(
        monkeypatch,
        call("list_rooms", whiteboard=True),
        AIMessage("A102, A210, B004 and B110 have a whiteboard."),
    )
    mcp_demo.main()
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "human Which rooms have a whiteboard?"
    assert lines[1].startswith("ai    -> list_rooms(")
    assert lines[2].startswith("tool  list_rooms: A102: 2 seats, whiteboard A210:")
    assert lines[3] == "ai    A102, A210, B004 and B110 have a whiteboard."
