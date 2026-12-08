"""CP-1 evidence: both the model endpoint and the gateway answer READY.

Usage: python -m m1_serving.check_endpoints [--model-url URL] [--gw-url URL]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request


def ask(url: str, model: str, key: str = "sk-local") -> tuple[bool, str, float]:
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": "Reply with the single word READY"}]}).encode()
    req = urllib.request.Request(url.rstrip("/") + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    t = time.time()
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            text = json.load(r)["choices"][0]["message"]["content"] or ""
        return "READY" in text.upper(), text.strip()[:60], time.time() - t
    except Exception as e:  # noqa: BLE001 - report any failure as evidence
        return False, f"error: {e}", time.time() - t


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-url", default="http://localhost:11434/v1")
    ap.add_argument("--model", default="gpt-oss:20b")
    ap.add_argument("--gw-url", default=os.getenv("GW_URL", "http://localhost:4000/v1"))
    a = ap.parse_args()
    ok1, t1, s1 = ask(a.model_url, a.model)
    ok2, t2, s2 = ask(a.gw_url, "worker", os.getenv("GW_KEY", "sk-local"))
    print(f"model   {'PASS' if ok1 else 'FAIL'}  {s1:.1f}s  {t1}")
    print(f"gateway {'PASS' if ok2 else 'FAIL'}  {s2:.1f}s  {t2}")
    print(f"CP-1 {'PASS' if ok1 and ok2 else 'FAIL'}")
    return 0 if ok1 and ok2 else 1


if __name__ == "__main__":
    sys.exit(main())
