"""Fake models for tests: no key, no network."""
import zlib
from uuid import uuid4

from langchain_core.embeddings import Embeddings
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain.messages import AIMessage


class FakeModel(FakeMessagesListChatModel):
    """Plays a scripted list of messages, one per model call."""

    def bind_tools(self, tools, **kwargs):
        return self


def fake_model(*messages):
    """A fake chat model that answers with these messages, in order."""
    return FakeModel(responses=list(messages))


def call(name, **args):
    """An AI message that asks for one tool call."""
    return AIMessage("", tool_calls=[{"name": name, "args": args, "id": "call_" + uuid4().hex[:8]}])


class FakeEmbeddings(Embeddings):
    """Turns text into word counts. Same words, close vectors."""

    def embed_documents(self, texts):
        return [self.embed_query(t) for t in texts]

    def embed_query(self, text):
        vector = [0.0] * 64
        for word in text.lower().split():
            vector[zlib.crc32(word.encode()) % 64] += 1
        return vector
