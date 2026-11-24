"""Demo 4: a guard. You may cancel only your own bookings."""
from langchain.agents import create_agent
from langchain.agents.middleware import wrap_tool_call
from langchain.messages import ToolMessage

import common  # first: it puts roombook/src on the import path
import api
from payments import pay
from seed import seed
from tools import TOOLS

TASK = "Cancel booking B00001"
ASK = {"messages": [{"role": "user", "content": TASK}]}
BLOCKED = "Blocked: you can cancel only your own bookings."


@wrap_tool_call
def own_only(request, handler):
    call = request.tool_call
    if call["name"] == "cancel_booking":
        bid = call["args"].get("booking_id")
        b = api.store.bookings.get(bid)
        if b and b.user != common.USER:
            return ToolMessage(
                BLOCKED, name=call["name"],
                tool_call_id=call["id"])
    return handler(request)


def main():
    seed()  # B00001 belongs to other@example.com
    agent = create_agent(
        common.make_model(), TOOLS,
        system_prompt=common.SYSTEM_PROMPT,
        middleware=[own_only])
    result = agent.invoke(ASK)
    common.show(result["messages"])
    b = api.store.bookings["B00001"]
    print("B00001 cancelled:", b.cancelled)
    print("Refunds:", pay.gateway.refunds)


if __name__ == "__main__":
    main()
