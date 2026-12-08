"""Embeddings: an OpenAI-compatible endpoint (Ollama, vLLM) or a deterministic hash embedder for tests.

Use bge-m3 (multilingual, 1024 dims) for Bangla or mixed documents; nomic-embed-text (768) is English-first.
"""
from __future__ import annotations

import hashlib
import math
import os
import re

from .llm import fake_mode

EMBED_URL = os.getenv("EMBED_URL", "http://localhost:11434/v1")
EMBED_MODEL = os.getenv("EMBED_MODEL", "bge-m3")
FAKE_DIM = 256


def _hash_vec(text: str) -> list[float]:
    v = [0.0] * FAKE_DIM
    for tok in re.findall(r"\w+", text.lower()):
        h = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16)
        v[h % FAKE_DIM] += 1.0
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def embed(texts: list[str]) -> list[list[float]]:
    if fake_mode() or os.getenv("FDE_FAKE_EMBED") == "1":
        return [_hash_vec(t) for t in texts]
    from openai import OpenAI

    client = OpenAI(base_url=EMBED_URL, api_key=os.getenv("EMBED_KEY", "sk-local"))
    out = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in out.data]


def cosine(a: list[float], b: list[float]) -> float:
    num = sum(x * y for x, y in zip(a, b))
    den = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)) or 1.0
    return num / den
