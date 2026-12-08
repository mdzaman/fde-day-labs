"""Minimal tracing that writes OpenTelemetry-GenAI-style spans to traces/*.jsonl.

Each run gets a trace_id you can paste as checkpoint evidence. Point Langfuse or
any OTel collector at the same events in production; attribute names follow the
gen_ai.* conventions, which are still Development status, so pin your version.
"""
from __future__ import annotations

import json
import os
import pathlib
import time
import uuid

TRACE_DIR = pathlib.Path(os.getenv("TRACE_DIR", pathlib.Path(__file__).resolve().parent.parent / "traces"))


class Tracer:
    def __init__(self, agent: str, trace_id: str | None = None):
        self.agent = agent
        self.trace_id = trace_id or uuid.uuid4().hex
        TRACE_DIR.mkdir(parents=True, exist_ok=True)
        self.path = TRACE_DIR / f"{self.trace_id}.jsonl"

    def span(self, operation: str, **attrs) -> None:
        rec = {"trace_id": self.trace_id, "ts": time.time(), "gen_ai.agent.name": self.agent,
               "gen_ai.operation.name": operation, **attrs}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")

    def spans(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(l) for l in self.path.read_text(encoding="utf-8").splitlines() if l.strip()]
