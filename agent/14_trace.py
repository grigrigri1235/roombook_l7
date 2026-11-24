"""Slide 57: LangSmith tracing. No new code, only environment variables.

Run: LANGSMITH_TRACING=true LANGSMITH_API_KEY=... python agent/14_trace.py
"""
import os

from langchain.agents import create_agent
from langchain_core.tracers.langchain import wait_for_all_tracers

import common
from tools import TOOLS

TASK = "Book me a room for 4 people tomorrow at 10"
ASK = {"messages": [{"role": "user", "content": TASK}]}
NO_KEY = "No LANGSMITH_API_KEY set, so there is nothing to trace."
NO_FLAG = "Set LANGSMITH_TRACING=true to send the trace."


def main():
    if not os.getenv("LANGSMITH_API_KEY"):
        print(NO_KEY)
        return
    if os.getenv("LANGSMITH_TRACING") != "true":
        print(NO_FLAG)
        return
    common.reset()
    agent = create_agent(
        common.make_model(), TOOLS,
        system_prompt=common.SYSTEM_PROMPT)
    result = agent.invoke(ASK)
    wait_for_all_tracers()
    common.show(result["messages"])
    project = os.getenv("LANGSMITH_PROJECT", "default")
    print("Open https://smith.langchain.com")
    print("Project:", project)


if __name__ == "__main__":
    main()
