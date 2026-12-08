import asyncio
import json

from mcp.client.client import Client

from m3_mcp.adapter import mcp_tools
from m3_mcp.crm_server import mcp


def test_mcp_call_in_memory():
    async def go():
        async with Client(mcp) as c:
            r = await c.call_tool("get_account", {"name": "acme"})
            return json.loads(r.content[0].text)
    assert asyncio.run(go())["arr"] == 1_200_000


def test_adapter_allow_list():
    tools = mcp_tools(mcp, allow={"get_account"})
    assert set(tools) == {"get_account"}
    assert json.loads(tools["get_account"]["fn"](name="MEGHNA"))["segment"] == "Corporate"
