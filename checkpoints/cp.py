"""Checkpoint runner. Prints PASS/FAIL and an evidence string to paste into the course page.

Usage: python -m checkpoints.cp 2      (checkpoints 2-7 run offline with FDE_FAKE_LLM=1)
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def cp2():
    from m2_harness.harness import Harness, evaluate
    from m2_harness.tools import file_tools
    ws = ROOT / "m2_harness" / "workspace"
    h = Harness("cp2", (ROOT / "m2_harness/SYSTEM.md").read_text(encoding="utf-8"), file_tools(ws), state_dir=ws)
    task = "Read customer_brief.md, list 5 automation opportunities, then write opportunities.md"
    r = h.run(task)
    art = (ws / "opportunities.md").read_text(encoding="utf-8") if (ws / "opportunities.md").exists() else ""
    ok, verdict = evaluate(task, art)
    return ok and r["stop"] == "done", f"trace_id={r['trace_id']} turns={r['turns']} evaluator={verdict[:40]}"


def cp3():
    import asyncio
    from mcp.client.client import Client
    from m3_mcp.crm_server import mcp

    async def go():
        async with Client(mcp) as c:
            names = [t.name for t in (await c.list_tools()).tools]
            r = await c.call_tool("get_account", {"name": "ACME"})
            return names, r.content[0].text
    names, text = asyncio.run(go())
    return "1200000" in text and "get_account" in names, f"tools={names} acme_arr={json.loads(text)['arr']}"


def cp4():
    from m4_rag.eval_rag import run
    h, n, _ = run()
    return h >= 8, f"retrieval={h}/{n}"


def cp5():
    from m5_team.team_graph import decide, run_once
    s = run_once("Q4 health report for ACME")
    paused = not s.get("out_md")
    s = decide(s["thread_id"], "reject", "Lead with renewal risk")
    s = decide(s["thread_id"], "approve")
    return paused and bool(s.get("out_md")), f"thread={s['thread_id']} published={pathlib.Path(s['out_md']).name}"


def cp6():
    import subprocess
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "m6_quality/test_evals.py"], cwd=ROOT, capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or ["no output"])[-1]
    return r.returncode == 0, f"evals: {last}"


def cp7():
    from fastapi.testclient import TestClient
    from m7_deploy.api import API_KEY, api
    c = TestClient(api)
    h = {"X-API-Key": API_KEY}
    r = c.post("/reports", json={"brief": "Weekly health report for ACME"}, headers=h).json()
    r = c.post(f"/reports/{r['thread_id']}/decision", json={"decision": "approve"}, headers=h).json()
    got = [c.get(f, headers=h).status_code for f in r["files"]]
    return r["status"] == "published" and all(x == 200 for x in got), f"status={r['status']} files={r['files']}"


CPS = {2: cp2, 3: cp3, 4: cp4, 5: cp5, 6: cp6, 7: cp7}

if __name__ == "__main__":
    n = int(sys.argv[1])
    if n == 1:
        print("CP-1 needs a live model: python -m m1_serving.check_endpoints")
        sys.exit(0)
    ok, ev = CPS[n]()
    print(f"CP-{n} {'PASS' if ok else 'FAIL'} | evidence: {ev}")
    sys.exit(0 if ok else 1)
