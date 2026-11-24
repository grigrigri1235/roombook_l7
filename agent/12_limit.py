"""Demo 5: a built-in limit stops a long search."""
from langchain.agents import create_agent
from langchain.agents.middleware import ToolCallLimitMiddleware

import common
from seed import seed
from tools import TOOLS

TASK = ("Find a room for 12 people, free for 3 hours, any day this week. "
        "Check one day at a time.")
ASK = {"messages": [{"role": "user", "content": TASK}]}


def main():
    seed()  # B110, the only room for 12, is full all week
    limit = ToolCallLimitMiddleware(
        run_limit=5, exit_behavior="end")
    agent = create_agent(
        common.make_model(), TOOLS,
        system_prompt=common.SYSTEM_PROMPT,
        middleware=[limit])
    result = agent.invoke(ASK)
    common.show(result["messages"])
    last = result["messages"][-1]
    print("Ended with:", last.text)


if __name__ == "__main__":
    main()
