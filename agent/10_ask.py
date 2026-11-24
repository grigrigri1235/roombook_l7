"""Demo 3: the agent stops and asks before it books."""
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

import common
from tools import TOOLS

TASK = "Book me a room for 4 people tomorrow at 10"
ASK = {"messages": [{"role": "user", "content": TASK}]}
CFG = {"configurable": {"thread_id": "demo3"}}
ASK_FIRST = {"create_booking": True}


def decide(result):
    """Print the paused calls, ask the user, return the decisions."""
    actions = result["__interrupt__"][0].value["action_requests"]
    for a in actions:
        print("Paused:", a["name"], a["args"])
    if input("Approve? [y/n] ") == "y":
        d = {"type": "approve"}
    else:
        d = {"type": "reject", "message": "The user said no."}
    return [d] * len(actions)


def main():
    common.reset()
    ask = HumanInTheLoopMiddleware(
        interrupt_on=ASK_FIRST)
    agent = create_agent(
        common.make_model(), TOOLS,
        system_prompt=common.SYSTEM_PROMPT,
        middleware=[ask],
        checkpointer=InMemorySaver())
    result = agent.invoke(ASK, CFG)
    while "__interrupt__" in result:
        d = {"decisions": decide(result)}
        result = agent.invoke(
            Command(resume=d), CFG)
    last = result["messages"][-1]
    print("Agent:", last.text)


if __name__ == "__main__":
    main()
