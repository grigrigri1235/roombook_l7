"""MCP: the agent loads its tools from another program."""
import asyncio
import sys
from pathlib import Path

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

import common

HERE = Path(__file__).parent
ROOMS = {"rooms": {
    "transport": "stdio",
    "command": sys.executable,
    "args": [str(HERE / "mcp_server.py")]}}
ASK = "Which rooms have a whiteboard?"


async def run():
    client = MultiServerMCPClient(ROOMS)
    tools = await client.get_tools()
    agent = create_agent(
        common.make_model(), tools,
        system_prompt=common.SYSTEM_PROMPT)
    msg = {"role": "user", "content": ASK}
    result = await agent.ainvoke(
        {"messages": [msg]})
    common.show(result["messages"])


def main():
    asyncio.run(run())


if __name__ == "__main__":
    main()
