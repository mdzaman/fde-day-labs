"""Retrieval with citations. Auto-ingests the sample data the first time it is used."""
from __future__ import annotations

from fdekit.embed import embed
from m4_rag.store import MemoryStore, get_store


def search(query: str, k: int = 4) -> list[dict]:
    store = get_store()
    if isinstance(store, MemoryStore) and not store.rows:
        from m4_rag.ingest import ingest_dir

        ingest_dir(store=store)
    return store.search(embed([query])[0], k)


def cite(hit: dict) -> str:
    return f"[source: {hit['doc']} / {hit['section']}]"
