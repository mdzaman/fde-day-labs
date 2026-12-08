"""Tool helpers: wrap any Python function as an OpenAI-style tool, plus workspace file tools."""
from __future__ import annotations

import pathlib
from typing import Callable

HERE = pathlib.Path(__file__).resolve().parent


def make_tool(fn: Callable, description: str, props: dict, required: list[str] | None = None) -> dict:
    return {"fn": fn, "spec": {"type": "function", "function": {
        "name": fn.__name__, "description": description,
        "parameters": {"type": "object", "properties": props, "required": required if required is not None else list(props)}}}}


def file_tools(root: pathlib.Path) -> dict:
    root = pathlib.Path(root).resolve()
    root.mkdir(parents=True, exist_ok=True)

    def _safe(path: str) -> pathlib.Path:
        p = (root / path).resolve()
        if root not in p.parents and p != root:
            raise PermissionError("path escapes the workspace")  # ASI02: tools stay in their sandbox
        return p

    def read_file(path: str) -> str:
        return _safe(path).read_text(encoding="utf-8")[:20000]

    def write_file(path: str, content: str) -> str:
        p = _safe(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"wrote {len(content)} chars to {path}"

    return {
        "read_file": make_tool(read_file, "Read a text file from the workspace", {"path": {"type": "string"}}),
        "write_file": make_tool(write_file, "Write a text file in the workspace",
                                {"path": {"type": "string"}, "content": {"type": "string"}}),
    }


def call_tool(tools: dict, name: str, args: dict) -> str:
    """Errors become observations the model can react to, never crashes."""
    if name not in tools:
        return f"ERROR: unknown tool {name}"
    try:
        return str(tools[name]["fn"](**args))
    except Exception as e:  # noqa: BLE001
        return f"ERROR: {type(e).__name__}: {e}"
