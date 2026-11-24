"""Ask for an object, not prose: response_format."""
from langchain.agents import create_agent
from pydantic import BaseModel

import common
import seed
from tools import TOOLS

ASK = "Book me a room for 4 people tomorrow at 10"


class BookingSummary(BaseModel):
    room: str
    date: str
    start: int
    end: int
    price: int


def main():
    seed.seed()
    agent = create_agent(
        common.make_model(), TOOLS,
        system_prompt=common.SYSTEM_PROMPT,
        response_format=BookingSummary)
    msg = {"role": "user", "content": ASK}
    out = agent.invoke({"messages": [msg]})
    summary = out["structured_response"]
    print(repr(summary))
    print("price:", summary.price)


if __name__ == "__main__":
    main()
