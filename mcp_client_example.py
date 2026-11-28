#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Example: an AI-side MCP client calling the PoF-X tools (tested with the official Python SDK "mcp" 2.3.0).
#   pip install mcp ; python3 mcp_client_example.py mcp_config_example.json av_following_demo.pofxpack
# In SDK 2.3 the transport is streamable_http_client (it yields two values) and result fields are snake_case.
import asyncio, json, sys
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

URL = json.load(open(sys.argv[1]))["mcpServers"]["pofx-tools"]["url"]
PACK = open(sys.argv[2]).read()
g = lambda o, *names: next((getattr(o, n) for n in names if hasattr(o, n)), None)

async def main():
    async with streamable_http_client(URL) as (r, w, *_):
        async with ClientSession(r, w) as s:
            init = await s.initialize()
            si = g(init, "server_info", "serverInfo")
            print("server", si.name, si.version, "protocol", g(init, "protocol_version", "protocolVersion"))
            tools = await s.list_tools()
            print("tools", len(tools.tools))
            res = await s.call_tool("check_own_pack", {"pack_text": PACK, "records": [
                {"speed": "30", "gap": "40", "lateral_offset": "0.1"}, {"speed": "38", "gap": "40", "lateral_offset": "0.1"},
                {"speed": "30", "gap": "20", "lateral_offset": "0.1"}, {"speed": "30", "gap": "40", "lateral_offset": "0.7"}]})
            body = json.loads(res.content[0].text) if res.content else {}
            print("is_error", g(res, "is_error", "isError"), "verdicts", [(x.get("verdict"), x.get("binding")) for x in body.get("records", [])])

asyncio.run(main())
