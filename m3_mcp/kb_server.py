"""The knowledge base (Lab E) exposed as an MCP server, so any MCP client can search it."""
from __future__ import annotations

from mcp.server.mcpserver import MCPServer

from m4_rag.retrieve import search

mcp = MCPServer("kb")


@mcp.tool()
def search_kb(query: str, k: int = 4) -> list[dict]:
    """Search approved knowledge sources; every hit carries doc and section for citation."""
    return [{"doc": h["doc"], "section": h["section"], "text": h["body"][:600]} for h in search(query, k)]


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
