"""CP-4 evidence: share of questions whose top-3 hits include the right document and section."""
from __future__ import annotations

import json
import pathlib
import sys

from m4_rag.retrieve import search

HERE = pathlib.Path(__file__).resolve().parent


def run(k: int = 3) -> tuple[int, int, list]:
    cases = [json.loads(l) for l in (HERE / "rag_eval.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    misses, hits = [], 0
    for c in cases:
        res = search(c["q"], k)
        if any(r["doc"] == c["doc"] and r["section"] == c["section"] for r in res):
            hits += 1
        else:
            misses.append(c["q"])
    return hits, len(cases), misses


if __name__ == "__main__":
    h, n, m = run()
    print(f"CP-4 retrieval: {h}/{n} correct citations in top 3 -> {'PASS' if h >= 8 else 'FAIL'}")
    for q in m:
        print("  miss:", q)
    sys.exit(0 if h >= 8 else 1)
