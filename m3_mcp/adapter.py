"""Turn the tools of an MCP server into harness tools (Lab C -> Lab B).

Uses the SDK's in-memory transport, so labs and tests need no network.
For a remote server, pass its streamable-HTTP URL instead of the server object.
"""
from __future__ import annotations

import asyncio
import json

from mcp.client.client import Client


def _text(result) -> str:
    sc = getattr(result, "structured_content", None) or getattr(result, "structuredContent", None)
    if sc:
        return json.dumps(sc.get("result", sc) if isinstance(sc, dict) else sc, ensure_ascii=False)
    parts = [getattr(c, "text", "") for c in getattr(result, "content", [])]
    return "\n".join(p for p in parts if p)


async def _list(server):
    async with Client(server) as c:
        return (await c.list_tools()).tools


async def _call(server, name, args):
    async with Client(server) as c:
        return _text(await c.call_tool(name, args))


def mcp_tools(server, allow: set[str] | None = None) -> dict:
    """Return {name: {"fn", "spec"}} for each tool the server exposes (optionally allow-listed)."""
    tools = {}
    for t in asyncio.run(_list(server)):
        if allow and t.name not in allow:
            continue
        schema = getattr(t, "input_schema", None) or getattr(t, "inputSchema", None) or {"type": "object", "properties": {}}

        def fn(_name=t.name, **kwargs):
            return asyncio.run(_call(server, _name, kwargs))

        fn.__name__ = t.name
        tools[t.name] = {"fn": fn, "spec": {"type": "function", "function": {
            "name": t.name, "description": t.description or "", "parameters": schema}}}
    return tools
