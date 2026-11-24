"""Demo 1: a model, tools and a prompt make a booking assistant."""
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
    out = agent.invoke({"messages": [msg]})
    common.show(out["messages"])


if __name__ == "__main__":
    main()
