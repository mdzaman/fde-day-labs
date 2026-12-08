"""One LLM client for every lab.

Real mode: any OpenAI-compatible endpoint (the M1 gateway, Ollama or vLLM).
Fake mode (FDE_FAKE_LLM=1): a deterministic stand-in so tests and CI run
without a GPU. The fake follows the same tool-calling contract as a real model.
"""
from __future__ import annotations

import json
import os
import re
import uuid

GW_URL = os.getenv("GW_URL", "http://localhost:4000/v1")
GW_KEY = os.getenv("GW_KEY", "sk-local")


def fake_mode() -> bool:
    return os.getenv("FDE_FAKE_LLM", "0") == "1"


def chat(messages: list[dict], model: str = "worker", tools: list[dict] | None = None) -> dict:
    """Return {"content": str|None, "tool_calls": [{"id", "name", "arguments"}]}."""
    if fake_mode():
        return _fake(messages, model, tools or [])
    from openai import OpenAI

    client = OpenAI(base_url=GW_URL, api_key=GW_KEY)
    kwargs = {"model": model, "messages": messages}
    if tools:
        kwargs["tools"] = tools
    msg = client.chat.completions.create(**kwargs).choices[0].message
    calls = []
    for tc in msg.tool_calls or []:
        try:
            args = json.loads(tc.function.arguments or "{}")
        except json.JSONDecodeError:
            args = {"_raw": tc.function.arguments}
        calls.append({"id": tc.id, "name": tc.function.name, "arguments": args})
    return {"content": msg.content, "tool_calls": calls}


def assistant_message(resp: dict) -> dict:
    """Turn a chat() result into the assistant message to append to the history."""
    m = {"role": "assistant", "content": resp.get("content") or ""}
    if resp.get("tool_calls"):
        m["tool_calls"] = [
            {"id": c["id"], "type": "function",
             "function": {"name": c["name"], "arguments": json.dumps(c["arguments"], ensure_ascii=False)}}
            for c in resp["tool_calls"]
        ]
    return m


# ---------------------------------------------------------------- fake model
def _call(name: str, args: dict) -> dict:
    return {"content": None, "tool_calls": [{"id": "call_" + uuid.uuid4().hex[:8], "name": name, "arguments": args}]}


def _compile(tool_msgs: list[dict], fallback: str) -> str:
    lines = [f"- {m['content'][:300].strip()} [source: {m.get('name', 'tool')}]" for m in tool_msgs if m.get("name") != "write_file"]
    return "Summary\n" + ("\n".join(lines) if lines else f"- {fallback[:200]} [source: brief]")


def _fake(messages: list[dict], model: str, tools: list[dict]) -> dict:
    system = next((m.get("content") or "" for m in messages if m["role"] == "system"), "")
    task = next((m.get("content") or "" for m in reversed(messages) if m["role"] == "user"), "")
    tool_msgs = [m for m in messages if m["role"] == "tool"]
    names = [t["function"]["name"] for t in tools]

    if task.startswith("Summarize decisions"):
        return {"content": "Summary of earlier work: " + re.sub(r"\s+", " ", task)[20:400], "tool_calls": []}
    if model == "reviewer" or "strict reviewer" in system.lower():
        has_src = "[source:" in task
        leak = re.search(r"(?<![\w-])[0-9০-৯]{10,17}(?![\w-])", task)
        if has_src and not leak:
            return {"content": "PASS: every claim cites a source and identifiers are masked.", "tool_calls": []}
        return {"content": "FAIL: " + ("unmasked identifier" if leak else "claims without sources"), "tool_calls": []}

    called = {m.get("name") for m in tool_msgs}
    plan: list[tuple[str, dict]] = []
    fm = re.search(r"[Rr]ead\s+([\w./-]+\.(?:md|txt|json))", task)
    if "read_file" in names and fm:
        plan.append(("read_file", {"path": fm.group(1)}))
    acct = re.search(r"\b([A-Z]{3,})\b", task)
    if "get_account" in names and acct:
        plan.append(("get_account", {"name": acct.group(1)}))
    if "search_kb" in names:
        plan.append(("search_kb", {"query": task[:200]}))
    wm = re.search(r"[Ww]rite\s+([\w./-]+\.md)", task)
    if "write_file" in names and wm:
        plan.append(("write_file", {"path": wm.group(1), "content": None}))
    for name, args in plan:
        if name not in called:
            if name == "write_file":
                args = {"path": args["path"], "content": _compile(tool_msgs, task)}
            return _call(name, args)
    return {"content": _compile(tool_msgs, task), "tool_calls": []}
