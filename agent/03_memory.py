"""Memory is a thread id: one thread remembers, a new one forgets."""
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

import common
import seed
from tools import TOOLS

T1 = {"configurable": {"thread_id": "t1"}}
T2 = {"configurable": {"thread_id": "t2"}}
BOOK = "Book me a room for 4 people tomorrow at 10"
LATER = "Same room, one hour later"


def ask(agent, text, cfg):
    msg = {"role": "user", "content": text}
    turn = {"messages": [msg]}
    out = agent.invoke(turn, cfg)
    t = cfg["configurable"]["thread_id"]
    n = len(out["messages"])
    last = out["messages"][-1]
    print(f"[{t}, {n} messages] {text}")
    print("  " + common.flat(last.text))


def main():
    seed.seed()
    agent = create_agent(
        common.make_model(), TOOLS,
        system_prompt=common.SYSTEM_PROMPT,
        checkpointer=InMemorySaver())
    ask(agent, BOOK, T1)
    ask(agent, LATER, T1)
    ask(agent, LATER, T2)


if __name__ == "__main__":
    main()
