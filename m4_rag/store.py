"""Two interchangeable vector stores: in-memory (labs, tests) and pgvector (real estates)."""
from __future__ import annotations

import os

from fdekit.embed import cosine


class MemoryStore:
    def __init__(self):
        self.rows: list[dict] = []

    def add(self, doc, section, body, emb, data_class="Internal"):
        self.rows.append({"doc": doc, "section": section, "body": body, "emb": emb, "data_class": data_class})

    def search(self, qemb, k=5):
        scored = sorted(self.rows, key=lambda r: cosine(qemb, r["emb"]), reverse=True)[:k]
        return [{**{x: r[x] for x in ("doc", "section", "body", "data_class")}, "score": round(cosine(qemb, r["emb"]), 4)} for r in scored]

    def clear(self):
        self.rows.clear()


class PgStore:
    def __init__(self, dsn: str):
        import psycopg  # installed only where Postgres is used

        self.conn = psycopg.connect(dsn, autocommit=True)

    def add(self, doc, section, body, emb, data_class="Internal"):
        self.conn.execute("INSERT INTO chunks(doc,section,body,data_class,embedding) VALUES (%s,%s,%s,%s,%s::vector)",
                          (doc, section, body, data_class, str(emb)))

    def search(self, qemb, k=5):
        rows = self.conn.execute("SELECT doc, section, body, data_class, 1-(embedding <=> %s::vector) FROM chunks "
                                 "ORDER BY embedding <=> %s::vector LIMIT %s", (str(qemb), str(qemb), k)).fetchall()
        return [{"doc": r[0], "section": r[1], "body": r[2], "data_class": r[3], "score": float(r[4])} for r in rows]

    def clear(self):
        self.conn.execute("TRUNCATE chunks")


_STORE = None


def get_store():
    global _STORE
    if _STORE is None:
        dsn = os.getenv("DATABASE_URL")
        _STORE = PgStore(dsn) if dsn else MemoryStore()
    return _STORE
