"""Shared setup for the demos: the date, the users, the prompt, the model."""
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import api
from db import Store
from jobs import mailer
from payments import pay, retry
from payments.gateway import Gateway

TODAY = "29/11/2026"
NOW = datetime(2026, 11, 29, 9, 0)  # the demo clock: 9:00 on TODAY
WEEKDAY = datetime.strptime(TODAY, "%d/%m/%Y").strftime("%A")
USER = "student@example.com"
OTHER = "other@example.com"
MODEL = "google_genai:gemini-3.5-flash-lite"

SYSTEM_PROMPT = f"""You are the booking assistant of roombook, the campus room service.
Today is {WEEKDAY} {TODAY}. This week runs from 29/11/2026 to 05/12/2026.
You act for the user {USER}.
Write every date as DD/MM/YYYY. Hours are whole hours on the 24h clock.
If the user gives no end time, book 1 hour.
Before create_booking, always check the price with get_price.
Be brief."""


def make_model(name=None):
    """The chat model. Set LC_MODEL to try another one."""
    from langchain.chat_models import init_chat_model

    name = name or os.environ.get("LC_MODEL", MODEL)
    if ":" not in name:
        name = "google_genai:" + name
    # A stuck call is cut after 15 s and tried again, 3 tries in all.
    extra = {}
    if name.split(":", 1)[1].startswith("gemini-4"):
        extra["thinking_level"] = "low"  # Gemini 4 thinks HIGH by default: slow
    return init_chat_model(name, timeout=15, max_retries=3, **extra)


def make_embeddings():
    """The embedding model for the RAG demo."""
    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    return GoogleGenerativeAIEmbeddings(model="gemini-embedding-2")


def reset():
    """Empty roombook: no bookings, a new card gateway, no mail."""
    api.store = Store()
    pay.gateway = Gateway()
    retry.reset_stats()
    mailer.outbox.clear()


def show(messages):
    """Print one short line per message."""
    for m in messages:
        if getattr(m, "tool_calls", None):
            calls = ", ".join(f"{c['name']}({c['args']})" for c in m.tool_calls)
            print(f"{m.type:5} -> {calls}")
        elif m.type == "tool":
            print(f"{m.type:5} {m.name}: {flat(m.text)}")
        else:
            print(f"{m.type:5} {flat(m.text)}")


def flat(text):
    """Text on one line, cut to 100 characters."""
    return " ".join(text.split())[:100]
