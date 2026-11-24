"""Slide 54: built-in middleware. The model never sees the email in your message."""
from langchain.agents import create_agent
from langchain.agents.middleware import (
    PIIMiddleware, SummarizationMiddleware)

import common
from tools import TOOLS

TASK = "Book A210 tomorrow at 10. Mail the receipt to dana@example.com"
ASK = {"messages": [{"role": "user", "content": TASK}]}


def main():
    common.reset()
    model = common.make_model()
    pii = PIIMiddleware(
        "email", strategy="redact")
    summary = SummarizationMiddleware(
        model, trigger=("messages", 20),
        keep=("messages", 6))
    agent = create_agent(
        model, TOOLS,
        system_prompt=common.SYSTEM_PROMPT,
        middleware=[pii, summary])
    result = agent.invoke(ASK)
    common.show(result["messages"])


if __name__ == "__main__":
    main()
