"""Demo 2: the same agent and task, another model. One string."""
from langchain.agents import create_agent

import common
import seed
from tools import TOOLS

MODEL_A = "gemini-3.5-flash-lite"
MODEL_B = "gemini-4-hydrogen"
ASK = "Book me a room for 4 people tomorrow at 10"


def run(name):
    seed.seed()
    agent = create_agent(
        common.make_model(name), TOOLS,
        system_prompt=common.SYSTEM_PROMPT)
    msg = {"role": "user", "content": ASK}
    out = agent.invoke({"messages": [msg]})
    names = []
    for m in out["messages"]:
        if m.type == "ai":
            for c in m.tool_calls:
                names.append(c["name"])
    print(f"{name}: {' -> '.join(names)}")
    last = out["messages"][-1]
    print("  " + common.flat(last.text))


def main():
    run(MODEL_A)
    run(MODEL_B)


if __name__ == "__main__":
    main()
