import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["mcp_server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("MCP Tools found:", [t.name for t in tools.tools])

            res = await session.call_tool(
                "write_code_file",
                {"filename": "test_sample.py", "content": "def test_add():\n    assert 1 + 1 == 2\n"},
            )
            print("Write result:", res.content[0].text)

            test_res = await session.call_tool("run_pytest", {})
            print("Pytest result:\n", test_res.content[0].text)


asyncio.run(main())