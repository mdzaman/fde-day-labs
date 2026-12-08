"""Ingest Markdown or text documents by section. Scanned Bangla PDFs: run OCR first
(e.g. `tesseract scan.png out -l ben+eng`) and ingest the text output.

Every document is scanned for embedded instructions before it is indexed (OWASP ASI06).
"""
from __future__ import annotations

import pathlib
import re

from fdekit.embed import embed
from m4_rag.store import get_store
from m6_quality.rails import scan_document

DATA = pathlib.Path(__file__).resolve().parent / "data"


def sections(text: str):
    """Split on Markdown headings; long sections become ~1,200-character chunks."""
    parts = re.split(r"(?m)^#{1,3}\s+(.+)$", text)
    if len(parts) == 1:
        parts = ["", "Document", text]
    out = []
    for i in range(1, len(parts), 2):
        head, body = parts[i].strip(), parts[i + 1].strip()
        for j in range(0, max(len(body), 1), 1200):
            chunk = body[j:j + 1400].strip()
            if chunk:
                out.append((head, chunk))
    return out


def ingest_file(path: pathlib.Path, data_class: str = "Internal", store=None) -> dict:
    store = store or get_store()
    text = pathlib.Path(path).read_text(encoding="utf-8")
    ok, reason = scan_document(text)
    if not ok:
        return {"doc": pathlib.Path(path).name, "chunks": 0, "quarantined": reason}
    secs = sections(text)
    embs = embed([f"{h}\n{b}" for h, b in secs])
    for (h, b), e in zip(secs, embs):
        store.add(pathlib.Path(path).name, h, b, e, data_class)
    return {"doc": pathlib.Path(path).name, "chunks": len(secs), "quarantined": None}


def ingest_dir(folder: pathlib.Path = DATA, store=None) -> list[dict]:
    return [ingest_file(p, store=store) for p in sorted(pathlib.Path(folder).glob("*.md"))]


if __name__ == "__main__":
    for r in ingest_dir():
        print(r)
