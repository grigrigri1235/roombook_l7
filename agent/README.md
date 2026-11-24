# roombook agent

A booking assistant for roombook, built with LangChain. You ask in plain words ("Book me a room for 4 people tomorrow at 10"), and a Gemini model calls roombook's own functions as tools.

Each script shows one idea. The app code in `src/` is not changed.

## Setup

Run everything from the roombook root (the folder that holds `src/` and `agent/`).

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r agent/requirements.txt
export GOOGLE_API_KEY=...        # your Gemini key
```

Optional: `export LC_MODEL=gemini-3.8-flash` to try another model.

The demo date is fixed: "today" is Sunday 29/11/2026. You are `student@example.com`.

## The scripts

| File | What it shows | Command |
| --- | --- | --- |
| `01_book.py` | A model, tools and a prompt make a booking assistant | `.venv/bin/python agent/01_book.py` |
| `02_swap_model.py` | Same agent and task, another model: one string | `.venv/bin/python agent/02_swap_model.py` |
| `03_memory.py` | Memory is a thread id: one thread remembers, a new one forgets | `.venv/bin/python agent/03_memory.py` |
| `04_structured.py` | Ask for an object, not prose (`response_format`) | `.venv/bin/python agent/04_structured.py` |
| `05_stream.py` | Streaming: each step prints as it happens | `.venv/bin/python agent/05_stream.py` |
| `06_rag.py` | Retrieval is just another tool: search `policy.md`, then answer | `.venv/bin/python agent/06_rag.py` |
| `07_mcp.py` | MCP: the agent loads its tools from another program (`mcp_server.py`) | `.venv/bin/python agent/07_mcp.py` |
| `10_ask.py` | Human in the loop: it stops and asks before it books | `.venv/bin/python agent/10_ask.py` |
| `11_guard.py` | A guard (middleware): you may cancel only your own bookings | `.venv/bin/python agent/11_guard.py` |
| `12_limit.py` | A built-in limit stops a long search | `.venv/bin/python agent/12_limit.py` |
| `13_builtins.py` | Built-in middleware: the email in your message is redacted | `.venv/bin/python agent/13_builtins.py` |
| `14_trace.py` | LangSmith tracing: no new code, only env vars | `LANGSMITH_TRACING=true LANGSMITH_API_KEY=... .venv/bin/python agent/14_trace.py` |

Helpers: `common.py` (date, users, prompt, `make_model()`), `tools.py` (the six tools), `seed.py` (demo bookings), `policy.md` (the rules for `06_rag.py`).

A real model may take a different path from run to run. That is normal.

## Tests, no key needed

The tests swap the model for a fake one, so they need no key and no network.

```bash
env -u GOOGLE_API_KEY .venv/bin/python -m pytest agent/tests -q
```

`agent/tests/fakes.py` holds the fake model. `test_agent.py` is the short example to read first.

## Where to go next

- LangChain docs, agents: https://docs.langchain.com/oss/python/langchain/agents
- LangGraph, the engine under `create_agent`: https://docs.langchain.com/oss/python/langgraph/overview
