"""Persistent agent memory with a write allow-list (OWASP ASI06: memory poisoning).

Uses Mem0 when installed and MEM0=1; otherwise a JSON file so labs run anywhere.
"""
from __future__ import annotations

import json
import os
import pathlib

ALLOWED_WRITERS = {"human_feedback", "approved_report"}
PATH = pathlib.Path(os.getenv("MEMORY_PATH", pathlib.Path(__file__).resolve().parent / "memory.json"))


class Memory:
    def __init__(self, path: pathlib.Path = PATH):
        self.path = pathlib.Path(path)
        self._mem0 = None
        if os.getenv("MEM0") == "1":
            from mem0 import Memory as M0  # optional dependency

            self._mem0 = M0()

    def _load(self) -> dict:
        return json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}

    def remember(self, text: str, user: str, source: str) -> None:
        if source not in ALLOWED_WRITERS:
            raise PermissionError(f"memory write blocked: untrusted source '{source}'")
        if self._mem0:
            self._mem0.add(text, user_id=user)
            return
        data = self._load()
        data.setdefault(user, []).append(text)
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    def recall(self, user: str, query: str = "") -> list[str]:
        if self._mem0:
            return [m.get("memory", "") for m in self._mem0.search(query or "preferences", user_id=user).get("results", [])]
        items = self._load().get(user, [])
        q = set(query.lower().split())
        return sorted(items, key=lambda t: -len(q & set(t.lower().split()))) if q else items
