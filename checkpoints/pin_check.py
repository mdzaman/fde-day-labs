"""Fail on container images that are not pinned by digest (OWASP ASI04, supply chain).

Usage: python -m checkpoints.pin_check docker-compose.yml [--env .env] [--warn]
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

VAR = re.compile(r"\$\{(\w+)(?::-([^}]*)|:\?[^}]*)?\}")


def resolve(ref: str, env: dict) -> str:
    m = VAR.fullmatch(ref)
    if m:
        return env.get(m.group(1)) or (m.group(2) or f"<unset {m.group(1)}>")
    return ref


def classify(ref: str) -> str:
    if ref.startswith("<unset"):
        return "unset"
    if "@sha256:" in ref:
        return "error" if "REPLACE" in ref or "<" in ref else "ok"
    tag = ref.rsplit(":", 1)[1] if ":" in ref.split("/")[-1] else ""
    if not tag or tag in {"latest", "main", "stable"} or tag.startswith("main-"):
        return "error"
    return "warn"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--env", default=".env")
    ap.add_argument("--warn", action="store_true", help="report but do not fail")
    a = ap.parse_args(argv)
    env = {}
    if pathlib.Path(a.env).exists():
        for line in pathlib.Path(a.env).read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    bad = 0
    for f in a.files:
        refs = []
        for line in pathlib.Path(f).read_text().splitlines():
            s = line.strip()
            if s.startswith("image:"):
                v = s[len("image:"):].split(" #")[0].strip().strip("'\"")
                refs.append(v)
        for r in refs:
            res = resolve(r, env)
            c = classify(res)
            bad += c in {"error", "unset"}
            print(f"{c.upper():5} {f}: {res}")
    print("PIN CHECK", "FAIL" if bad else "PASS", f"({bad} image(s) not pinned by digest)")
    return 0 if (a.warn or not bad) else 1


if __name__ == "__main__":
    sys.exit(main())
