"""Demo 6: the agent asks before it books. A fake model, no API."""
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.messages import AIMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

import api
from fakes import call, fake_model
from payments import pay
from tools import TOOLS

BOOK = call("create_booking", room_id="A210", date="30/11/2026", start_hour=10, end_hour=11)
DONE = AIMessage("Booked A210.")
ASK_FIRST = {"create_booking": True}
ASK = {"messages": [{"role": "user", "content": "Book A210 tomorrow at 10"}]}
CFG = {"configurable": {"thread_id": "t1"}}
APPROVE = Command(resume={"decisions": [{"type": "approve"}]})


def make_agent():
    ask = HumanInTheLoopMiddleware(
        interrupt_on=ASK_FIRST)
    return create_agent(
        fake_model(BOOK, DONE), TOOLS,
        middleware=[ask],
        checkpointer=InMemorySaver())


def test_it_asks_before_it_books():
    agent = make_agent()
    result = agent.invoke(ASK, CFG)
    assert "__interrupt__" in result
    assert pay.gateway.charges == []


def test_it_books_after_approve():
    agent = make_agent()
    agent.invoke(ASK, CFG)
    agent.invoke(APPROVE, CFG)
    assert "B00001" in api.store.bookings
    assert len(pay.gateway.charges) == 1
