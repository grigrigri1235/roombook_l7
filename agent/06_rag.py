"""Retrieval is just another tool: search the policy, then answer."""
from pathlib import Path

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.vectorstores import InMemoryVectorStore

import common
from tools import TOOLS

POLICY = Path(__file__).parent / "policy.md"
ASK = "Can I book a room for 5 hours?"


def make_store():
    text = POLICY.read_text()
    # one chunk per section, no title
    chunks = text.split("\n\n")[1:]
    db = InMemoryVectorStore(
        common.make_embeddings())
    db.add_texts(chunks)
    return db


def main():
    db = make_store()

    @tool
    def search_policy(query: str) -> str:
        """Search the booking policy: rules,
        opening hours, limits and prices."""
        docs = db.similarity_search(
            query, k=2)
        return "\n\n".join(
            d.page_content for d in docs)

    agent = create_agent(
        common.make_model(),
        TOOLS + [search_policy],
        system_prompt=common.SYSTEM_PROMPT)
    msg = {"role": "user", "content": ASK}
    result = agent.invoke({"messages": [msg]})
    common.show(result["messages"])


if __name__ == "__main__":
    main()
