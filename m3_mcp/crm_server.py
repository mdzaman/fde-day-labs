"""Lab C: a customer system wrapped as an MCP server (MCP Python SDK 2.x).

SDK 2.x renamed FastMCP to MCPServer. Keep the server read-only until the
risk owner signs off (OWASP ASI02), and never put secrets in MCP configs.
Run: python -m m3_mcp.crm_server   ->  http://localhost:8000/mcp
"""
from __future__ import annotations

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("crm")

ACCOUNTS = {
    "ACME": {"arr": 1_200_000, "tickets_open": 14, "renewal": "2027-03-31", "segment": "SME"},
    "MEGHNA": {"arr": 640_000, "tickets_open": 3, "renewal": "2027-01-15", "segment": "Corporate"},
}


@mcp.tool()
def get_account(name: str) -> dict:
    """Return ARR, open tickets, renewal date and segment for an account (read-only)."""
    return ACCOUNTS.get(name.upper(), {"error": f"account {name} not found"})


@mcp.tool()
def list_accounts() -> list[str]:
    """List account names (read-only)."""
    return sorted(ACCOUNTS)


@mcp.resource("crm://accounts")
def accounts_resource() -> str:
    return ", ".join(sorted(ACCOUNTS))


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
