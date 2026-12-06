"""Small transparent RAG retriever for Indian Railways puzzle grounding."""

from __future__ import annotations

import json
import re
from pathlib import Path


KNOWLEDGE_PATH = Path(__file__).with_name("railway_knowledge.json")


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.casefold()))


def load_knowledge() -> list[dict[str, str]]:
    return json.loads(KNOWLEDGE_PATH.read_text(encoding="utf-8"))


def retrieve(query: str, limit: int = 2) -> list[dict[str, str]]:
    query_tokens = _tokens(query)
    documents = load_knowledge()
    ranked = sorted(
        documents,
        key=lambda doc: len(query_tokens & _tokens(f"{doc['title']} {doc['content']}")),
        reverse=True,
    )
    return ranked[:limit]


def context_text(query: str, limit: int = 2) -> str:
    return "\n".join(f"- {doc['title']}: {doc['content']}" for doc in retrieve(query, limit))
