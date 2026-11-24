"""Streaming: print each step of the agent as it happens."""
from langchain.agents import create_agent

import common
import seed
from tools import TOOLS

ASK = "Book me a room for 4 people tomorrow at 10"


def main():
    seed.seed()
    agent = create_agent(
        common.make_model(), TOOLS,
        system_prompt=common.SYSTEM_PROMPT)
    msg = {"role": "user", "content": ASK}
    steps = agent.stream(
        {"messages": [msg]},
        stream_mode="updates")
    for step in steps:
        for node, update in step.items():
            print(f"[{node}]", end=" ")
            common.show(update["messages"])


if __name__ == "__main__":
    main()
